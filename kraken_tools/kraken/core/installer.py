"""
Installation and management engine.

Runs install / remove / update / verify operations for plugins in
background threads, streams output to callbacks, records every action in
the database and reports a structured result.  The engine is Qt-free so it
can be driven by any front end (GUI or CLI).
"""

from __future__ import annotations

import re
import threading
from dataclasses import dataclass, field
from typing import Callable, Optional

from kraken.core.database import DB
from kraken.core.distro import current_package_manager
from kraken.core.logger import get_logger
from kraken.core.pkgmanager import get_manager
from kraken.core.runner import Command, CommandResult, run_command
from kraken.core.security import UnsafeCommandError, elevate_command, sanitize_argv
from kraken.plugins.base import ToolPlugin

log = get_logger("installer")

LogCallback = Callable[[str], None]
StepCallback = Callable[[str], None]
DoneCallback = Callable[["InstallResult"], None]


@dataclass
class InstallResult:
    """Outcome of an install/remove/update job."""

    plugin_id: str
    tool_name: str
    action: str            # install | remove | update | verify
    ok: bool
    message: str = ""
    installed: bool = False
    version: str = ""
    commands_run: int = 0
    db_row_id: int = 0
    detail: str = ""

    def __bool__(self) -> bool:
        return self.ok


class InstallerEngine:
    """Runs tool-management jobs asynchronously."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._running: set[str] = set()

    # ------------------------------------------------------------------ #
    # Public job launchers
    # ------------------------------------------------------------------ #
    def install(
        self,
        plugin: ToolPlugin,
        on_log: Optional[LogCallback] = None,
        on_step: Optional[StepCallback] = None,
        on_done: Optional[DoneCallback] = None,
    ) -> None:
        self._launch(plugin, "install", on_log, on_step, on_done)

    def remove(
        self,
        plugin: ToolPlugin,
        on_log=None, on_step=None, on_done=None,
    ) -> None:
        self._launch(plugin, "remove", on_log, on_step, on_done)

    def update(
        self,
        plugin: ToolPlugin,
        on_log=None, on_step=None, on_done=None,
    ) -> None:
        self._launch(plugin, "update", on_log, on_step, on_done)

    def update_all(
        self,
        on_log=None, on_step=None, on_done=None,
    ) -> None:
        """Refresh and upgrade the system package index."""
        def _job():
            self._emit(on_step, "Refreshing package index…")
            manager = get_manager()
            self._exec(manager.update_cmd(), on_log)
            self._emit(on_step, "Upgrading packages…")
            self._exec(manager.upgrade_cmd(), on_log)
            self._emit(on_step, "Done.")
            if on_done:
                on_done(InstallResult("system", "System packages", "update", True,
                                      "System packages updated."))

        threading.Thread(target=_job, daemon=True).start()

    # ------------------------------------------------------------------ #
    # Internal
    # ------------------------------------------------------------------ #
    def _launch(self, plugin, action, on_log, on_step, on_done) -> None:
        with self._lock:
            if plugin.id in self._running:
                if on_done:
                    on_done(InstallResult(
                        plugin.id, plugin.name, action, False,
                        "A job for this tool is already running."))
                return
            self._running.add(plugin.id)

        def _job():
            try:
                result = self._run(plugin, action, on_log, on_step)
            except UnsafeCommandError as exc:
                result = InstallResult(plugin.id, plugin.name, action, False,
                                       f"Unsafe command blocked: {exc}")
                log.error("Blocked unsafe operation for %s: %s", plugin.id, exc)
            except Exception as exc:  # noqa: BLE001 - surface any failure cleanly
                result = InstallResult(plugin.id, plugin.name, action, False,
                                       f"Unexpected error: {exc}")
                log.exception("Job failed for %s", plugin.id)
            finally:
                with self._lock:
                    self._running.discard(plugin.id)
                if on_done:
                    on_done(result)

        threading.Thread(target=_job, daemon=True).start()

    def _run(self, plugin, action, on_log, on_step) -> InstallResult:
        family = current_package_manager()
        manager = get_manager(family)
        DB.add_activity("INFO", f"{action} {plugin.name}")

        # Update index first for install/update on apt/pacman/zypper.
        if action in ("install", "update"):
            self._emit(on_step, "Refreshing package index…")
            self._exec(manager.update_cmd(), on_log)

        # Build the ordered list of commands for this action.
        commands: list[Command] = []
        if action == "install":
            commands = plugin.install_commands(family)
        elif action == "remove":
            pkgs = plugin.native_packages_for(family)
            if pkgs:
                commands = [manager.remove(pkgs)]
            else:
                # No native packages: best-effort remove of the toolchain dir
                # handled by the plugin itself.  Most non-native plugins are
                # simply skipped here (their installs are user-space).
                pass

        row_id = DB.log_installation(
            plugin.id, plugin.name, action, "; ".join(c.render() for c in commands),
            "running")

        runs = 0
        for cmd in commands:
            runs += 1
            self._emit(on_step, cmd.label or cmd.render())
            if action == "install" and (cmd.elevate or plugin.requires_privilege):
                try:
                    cmd = elevate_command(cmd)
                except UnsafeCommandError as exc:
                    DB.update_installation(row_id, "failed", detail=str(exc))
                    DB.add_activity("ERROR", f"install {plugin.name}: {exc}")
                    return InstallResult(plugin.id, plugin.name, action, False,
                                         str(exc), db_row_id=row_id, detail=str(exc))
            res = self._exec(cmd, on_log)
            if not res.ok:
                msg = f"Step failed ({res.exit_code}): {res.error or res.stderr.strip()[:300]}"
                DB.update_installation(row_id, "failed", exit_code=res.exit_code,
                                       detail=msg)
                DB.add_activity("ERROR", f"{action} {plugin.name}: {msg}")
                return InstallResult(plugin.id, plugin.name, action, False, msg,
                                     commands_run=runs, db_row_id=row_id, detail=msg)

        # Verify.
        installed, version = self.verify(plugin)
        status = "ok" if installed else "ok(unverified)"
        DB.update_installation(row_id, status, exit_code=0,
                               detail=f"verified={installed} version={version}")
        DB.add_activity("INFO", f"{action} {plugin.name} -> installed={installed} "
                                f"version={version}")
        return InstallResult(
            plugin.id, plugin.name, action, True,
            f"{plugin.name} {action}d successfully." if installed
            else f"{plugin.name} {action} finished (could not verify version).",
            installed=installed, version=version,
            commands_run=runs, db_row_id=row_id,
            detail=f"verified={installed} version={version}")

    # ------------------------------------------------------------------ #
    # Verification
    # ------------------------------------------------------------------ #
    def verify(self, plugin: ToolPlugin) -> tuple[bool, str]:
        """Return (is_installed, version_string) for *plugin*."""
        try:
            cmd = plugin.check_command()
            sanitize_argv(cmd.argv)
            res = run_command(cmd)
        except UnsafeCommandError:
            log.warning("Verify command not allowed for %s", plugin.id)
            return False, ""
        if res.exit_code != 0:
            return False, ""
        version = parse_version(res.stdout or res.stderr)
        return True, version

    # ------------------------------------------------------------------ #
    def _exec(self, cmd: Command, on_log) -> CommandResult:
        return run_command(cmd, on_line=on_log)

    @staticmethod
    def _emit(cb: Optional[Callable[[str], None]], text: str) -> None:
        if cb:
            cb(text)


def parse_version(output: str) -> str:
    """Extract the first plausible version string from *output*."""
    if not output:
        return ""
    # Common patterns like "Python 3.11.4", "node v20.0.0", "rustc 1.75.0"
    for pat in (
        r"\bv?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.\-]+)?\b",
        r"\b[0-9]+\.[0-9]+(?:\.[0-9]+)?\b",
    ):
        m = re.search(pat, output)
        if m:
            ver = m.group(0)
            # strip a leading "v" like "v20.11.0"
            if ver.startswith("v") and len(ver) > 1 and ver[1].isdigit():
                ver = ver[1:]
            return ver
    return output.strip().splitlines()[0][:60] if output.strip() else ""

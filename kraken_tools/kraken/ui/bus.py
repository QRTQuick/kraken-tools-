"""
UI event bus / controller.

:class:`AppBus` is a QObject living on the GUI thread.  It exposes Qt
signals that the installer engine (running on worker threads) fires back
through marshalled callbacks, keeping every widget update on the main
thread.  Pages emit requests (install/remove/update) that the bus translates
into engine calls.
"""

from __future__ import annotations

from PySide6.QtCore import QObject, Signal

from kraken.core.installer import InstallerEngine, InstallResult
from kraken.plugins.base import REGISTRY


class AppBus(QObject):
    """Single coordinator between the UI and the installation engine."""

    # engine -> UI
    jobLog = Signal(str, str)             # plugin_id, log line
    jobStep = Signal(str, str)            # plugin_id, step message
    jobFinished = Signal(dict)            # plugin_id -> InstallResult as dict

    # UI -> engine requests
    installRequested = Signal(str)
    removeRequested = Signal(str)
    updateRequested = Signal(str)
    verifyRequested = Signal(str)

    # generic marshalling to the GUI thread
    _invoke = Signal(object)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.engine = InstallerEngine()
        self._invoke.connect(self._run_invoked)

        self.installRequested.connect(self._on_install)
        self.removeRequested.connect(self._on_remove)
        self.updateRequested.connect(self._on_update)
        self.verifyRequested.connect(self._on_verify)

    def run_on_main(self, fn) -> None:
        """Run *fn* on the GUI thread (safe to call from any thread)."""
        try:
            self._invoke.emit(fn)
        except RuntimeError:
            # The bus/window was destroyed (e.g. app closing) while a worker
            # thread still held a pending update.  Safe to ignore.
            pass

    def _run_invoked(self, fn) -> None:
        fn()

    # -- translation of UI requests --------------------------------------- #
    def _plugin(self, plugin_id: str):
        p = REGISTRY.get(plugin_id)
        if p is None:
            self.jobFinished.emit({
                "plugin_id": plugin_id, "tool_name": plugin_id,
                "action": "install", "ok": False,
                "message": f"Unknown plugin: {plugin_id}",
            })
        return p

    def _on_install(self, plugin_id: str):
        p = self._plugin(plugin_id)
        if not p:
            return
        self.engine.install(p, on_log=self._mklog(plugin_id),
                            on_step=self._mkstep(plugin_id),
                            on_done=self._mkdone(plugin_id))

    def _on_remove(self, plugin_id: str):
        p = self._plugin(plugin_id)
        if not p:
            return
        self.engine.remove(p, on_log=self._mklog(plugin_id),
                           on_step=self._mkstep(plugin_id),
                           on_done=self._mkdone(plugin_id))

    def _on_update(self, plugin_id: str):
        p = self._plugin(plugin_id)
        if not p:
            return
        self.engine.update(p, on_log=self._mklog(plugin_id),
                           on_step=self._mkstep(plugin_id),
                           on_done=self._mkdone(plugin_id))

    def _on_verify(self, plugin_id: str):
        p = self._plugin(plugin_id)
        if not p:
            return
        self.jobStep.emit(plugin_id, f"Verifying {p.name}…")
        installed, version = self.engine.verify(p)
        res = InstallResult(plugin_id, p.name, "verify", True,
                            f"verified={installed} version={version}",
                            installed=installed, version=version)
        self.jobFinished.emit(_result_dict(res))

    # -- engine -> UI marshalling (safe to call from any thread) ---------- #
    def _mklog(self, plugin_id):
        return lambda line: self.jobLog.emit(plugin_id, line)

    def _mkstep(self, plugin_id):
        return lambda line: self.jobStep.emit(plugin_id, line)

    def _mkdone(self, plugin_id):
        return lambda result: self.jobFinished.emit(_result_dict(result))

    def run_verify_all(self) -> dict[str, tuple[bool, str]]:
        """Synchronous sweep of every plugin (for the dashboard)."""
        return {p.id: self.engine.verify(p) for p in REGISTRY.all()}


def _result_dict(r: InstallResult) -> dict:
    return {
        "plugin_id": r.plugin_id,
        "tool_name": r.tool_name,
        "action": r.action,
        "ok": r.ok,
        "message": r.message,
        "installed": r.installed,
        "version": r.version,
        "commands_run": r.commands_run,
        "detail": r.detail,
    }

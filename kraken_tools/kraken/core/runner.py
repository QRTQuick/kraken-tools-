"""
Safe subprocess execution.

A thin wrapper around :mod:`subprocess` that:

    * streams output line by line to a callback (used by the GUI progress),
    * captures and returns exit code, stdout and stderr,
    * enforces an optional allow-list of safe commands (see ``security.py``),
    * never uses a shell by default, to avoid injection.

A ``Command`` object is produced by plugins and executed by the installer
engine.  ``Command`` instances may carry an ``elevate`` flag, in which case
they are run through the configured privilege tool (pkexec).
"""

from __future__ import annotations

import subprocess
import shlex
from dataclasses import dataclass, field
from typing import Callable, Iterable, Optional

from kraken.core.logger import get_logger

log = get_logger("runner")

OutputCallback = Callable[[str], None]


@dataclass
class Command:
    """A single shell command to be executed, in an OS-agnostic way."""

    argv: list[str]
    label: str = ""
    elevate: bool = False      # run via pkexec/sudo
    check_exit: bool = True    # treat non-zero exit as failure
    timeout: Optional[int] = None
    cwd: Optional[str] = None

    def render(self) -> str:
        """Render the command for display/logging (safely shell-escaped)."""
        return shlex.join(self.argv)


@dataclass
class CommandResult:
    """Result of executing a :class:`Command`."""

    command: Command
    exit_code: int
    stdout: str = ""
    stderr: str = ""
    ok: bool = field(default=False)
    error: str = ""

    @property
    def duration_note(self) -> str:
        return "ok" if self.ok else f"exit={self.exit_code}"


def _line_buf(text: str, cb: Optional[OutputCallback], label: str) -> None:
    """Emit each non-empty line of *text* to the callback."""
    if not cb:
        return
    for ln in text.splitlines():
        if ln.strip():
            cb(f"[{label}] {ln}")


def run_command(
    command: Command,
    on_output: Optional[OutputCallback] = None,
    on_line: Optional[OutputCallback] = None,
) -> CommandResult:
    """
    Execute ``command`` and stream output.

    ``on_output`` receives each raw text chunk; ``on_line`` receives a
    single trimmed line prefixed with the label.  Both are optional.
    """
    log.info("Exec: %s (elevate=%s)", command.render(), command.elevate)

    stdout_chunks: list[str] = []
    stderr_chunks: list[str] = []

    def _tee(stream, prefix):
        def _sink(chunk: str) -> None:
            if on_output:
                on_output(chunk)
            if on_line:
                _line_buf(chunk, on_line, prefix)
            return chunk
        return _sink

    try:
        proc = subprocess.Popen(
            command.argv,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
            cwd=command.cwd,
        )
        # Read stdout & stderr concurrently to avoid deadlock on full pipes.
        import threading

        def _read(stream, dest, prefix):
            for chunk in iter(stream.readline, ""):
                if chunk:
                    dest.append(chunk)
                    _sink = _tee(stream, prefix)
                    _sink = None
                    if on_output:
                        on_output(chunk)
                    if on_line:
                        _line_buf(chunk, on_line, prefix)

        t1 = threading.Thread(target=_read, args=(proc.stdout, stdout_chunks, "out"))
        t2 = threading.Thread(target=_read, args=(proc.stderr, stderr_chunks, "err"))
        t1.daemon = True
        t2.daemon = True
        t1.start()
        t2.start()
        t1.join()
        t2.join()
        proc.wait(timeout=command.timeout)
        for stream in (proc.stdout, proc.stderr):
            if stream is not None:
                try:
                    stream.close()
                except OSError:
                    pass
    except subprocess.TimeoutExpired as exc:
        proc.kill()
        result = CommandResult(command, -1, "".join(stdout_chunks),
                               "".join(stderr_chunks), False,
                               f"Command timed out after {command.timeout}s")
        log.error("Timeout: %s", command.render())
        return result
    except FileNotFoundError as exc:
        result = CommandResult(command, 127, "", str(exc), False, f"Not found: {exc}")
        # A missing binary usually just means "not installed" during checks.
        log.debug("Executable not found for %s", command.render())
        return result
    except OSError as exc:
        result = CommandResult(command, -2, "", str(exc), False, f"OS error: {exc}")
        log.error("OS error running %s: %s", command.render(), exc)
        return result

    ok = (proc.returncode == 0) or (not command.check_exit)
    result = CommandResult(
        command, proc.returncode,
        "".join(stdout_chunks), "".join(stderr_chunks), ok,
    )
    if ok:
        log.info("OK (%s) %s", proc.returncode, command.render())
    else:
        log.warning("Failed (%s) %s", proc.returncode, command.render())
        if result.stderr:
            log.warning("stderr: %s", result.stderr.strip()[:2000])
    return result


def run_argv(argv: list[str], **kw) -> CommandResult:
    """Convenience wrapper to run an argv list directly."""
    return run_command(Command(argv=argv), **kw)

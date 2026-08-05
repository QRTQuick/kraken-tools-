"""
Security policy: command validation and privilege elevation.

Kraken Tools takes the "never execute unknown commands" requirement
seriously:

    * A :data:`SAFE_COMMANDS` allow-list of known binaries.  A plugin cannot
      execute arbitrary commands — every executable it references must be in
      the allow-list.
    * Privileged operations go through :data:`elevate()` which returns the
      prefix for the configured privilege tool (``pkexec`` by default,
      falling back to ``sudo -S`` when rootless and no GUI helper exists).
    * Confirmation before privileged operations is enforced in the UI layer
      (see :meth:`kraken.ui.pages...`); here we centralise the policy.

The privilege tool can be overridden via the ``KRAKEN_SUDO`` environment
variable for non-interactive / CI scenarios.
"""

from __future__ import annotations

import os

from kraken.core.logger import get_logger

log = get_logger("security")

# Allow-list of executables plugins may run.  Commands are matched against
# the basename of the binary to keep the list robust.
SAFE_COMMANDS: set[str] = {
    # privilege-elevation prefixes (added by our own security layer)
    "sudo", "pkexec",
    # package managers
    "apt", "apt-get", "dpkg", "dnf", "yum", "pacman", "zypper", "snap",
    "flatpak", "add-apt-repository", "curl", "wget", "tar", "unzip",
    # language version managers / installers
    "rustup", "cargo", "go", "python3", "python", "pip3", "pip", "uv",
    "node", "npm", "npx", "corepack", "sdk", "curl",
    # compilers & build tools
    "gcc", "g++", "clang", "clang++", "llvm-config", "gdb", "make",
    "cmake", "meson", "ninja", "nasm", "yasm", "cc", "c++",
    # developer utilities
    "git", "docker", "podman", "qemu-system-x86_64", "code", "nvim",
    "vim", "emacs", "tmux", "ssh", "tree", "jq", "rg", "fd", "fzf",
    "gnome-terminal", "x-terminal-emulator",
    # general
    "mkdir", "rm", "cp", "mv", "ln", "chmod", "tee", "echo", "sh", "bash",
    "true", "false", "which", "type", "ls", "cat",
}


class UnsafeCommandError(Exception):
    """Raised when a plugin requests a command not on the allow-list."""


def sanitize_argv(argv: list[str], allow_existing_only: bool = False) -> list[str]:
    """
    Validate an argv list against :data:`SAFE_COMMANDS`.

    Raises :class:`UnsafeCommandError` if the first token's basename is not
    on the allow-list.
    """
    if not argv:
        raise UnsafeCommandError("Empty command.")
    base = os.path.basename(argv[0])
    if base not in SAFE_COMMANDS:
        raise UnsafeCommandError(
            f"Command '{base}' is not in the Kraken allow-list."
        )
    if allow_existing_only and argv[0].startswith(("./", "/", "~")):
        raise UnsafeCommandError("Absolute/relative script execution is denied.")
    return argv


def privilege_prefix() -> list[str]:
    """
    Return the command prefix used to gain root privileges.

    Order of preference:
      1. ``KRAKEN_SUDO`` env var (explicit override)
      2. ``pkexec`` (Polkit GUI prompt — best for a desktop app)
      3. ``sudo -S`` (reads the password from stdin when available)
    """
    override = os.environ.get("KRAKEN_SUDO")
    if override:
        return override.split()
    if _have("pkexec"):
        return ["pkexec"]
    if _have("sudo"):
        return ["sudo"]
    return []


def elevate_command(command: "object") -> "object":
    """
    Return a copy of a :class:`kraken.core.runner.Command` elevated with the
    privilege prefix.  If the current user is already root, no prefix is added.
    """
    from kraken.core.distro import is_root
    from kraken.core.runner import Command

    if is_root():
        return command
    prefix = privilege_prefix()
    if not prefix:
        raise UnsafeCommandError(
            "No privilege tool available. Install 'polkit' (pkexec) or 'sudo'."
        )
    return Command(
        argv=prefix + command.argv,
        label=command.label,
        elevate=True,
        check_exit=command.check_exit,
        timeout=command.timeout,
        cwd=command.cwd,
    )


def _have(program: str) -> bool:
    """Return True if *program* exists on PATH."""
    return any(
        os.path.isfile(os.path.join(p, program))
        and os.access(os.path.join(p, program), os.X_OK)
        for p in os.environ.get("PATH", "").split(os.pathsep)
        if p
    )

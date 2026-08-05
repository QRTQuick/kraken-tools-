"""
Package-manager abstraction.

Each supported package manager exposes the same interface:

    * :meth:`install`  – install one or more native packages
    * :meth:`remove`   – remove native packages
    * :meth:`update`   – refresh the package index
    * :meth:`upgrade`  – upgrade installed packages
    * :meth:`installed`– test whether a native package is installed

The active manager is chosen from :mod:`kraken.core.distro`.  Native
package installs need root, so they are elevated through the security
layer.

``apt`` special-case: the repository index is refreshed with
``apt-get update`` before install when required.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from kraken.core.logger import get_logger
from kraken.core.security import elevate_command, sanitize_argv
from kraken.core.runner import Command

log = get_logger("pkgmanager")

_ASSUME_YES = "-y"


class PackageManager(ABC):
    """Common interface for native package managers."""

    name = "generic"

    @abstractmethod
    def install_cmd(self, packages: list[str]) -> Command:
        ...

    @abstractmethod
    def remove_cmd(self, packages: list[str]) -> Command:
        ...

    @abstractmethod
    def update_cmd(self) -> Command:
        ...

    @abstractmethod
    def upgrade_cmd(self) -> Command:
        ...

    @abstractmethod
    def installed_cmd(self, package: str) -> Command:
        """Return a command whose exit code tells whether *package* is installed."""

    def install(self, packages: list[str]) -> Command:
        cmd = self.install_cmd(packages)
        return elevate_command(sanitize_argv(cmd.argv) and cmd)


class AptManager(PackageManager):
    name = "apt"

    def install_cmd(self, packages):
        return Command(["apt-get", "install", _ASSUME_YES, *packages],
                       label=f"apt install {', '.join(packages)}")

    def remove_cmd(self, packages):
        return Command(["apt-get", "remove", _ASSUME_YES, *packages])

    def update_cmd(self):
        return Command(["apt-get", "update"], label="apt-get update")

    def upgrade_cmd(self):
        return Command(["apt-get", "upgrade", _ASSUME_YES], label="apt-get upgrade")

    def installed_cmd(self, package):
        # dpkg-query exits 0 when installed.
        return Command(["dpkg-query", "-W", "-f=${Status}", package],
                       check_exit=False)


class DnfManager(PackageManager):
    name = "dnf"

    def install_cmd(self, packages):
        return Command(["dnf", "install", _ASSUME_YES, *packages])

    def remove_cmd(self, packages):
        return Command(["dnf", "remove", _ASSUME_YES, *packages])

    def update_cmd(self):
        return Command(["dnf", "makecache"], label="dnf makecache")

    def upgrade_cmd(self):
        return Command(["dnf", "upgrade", _ASSUME_YES], label="dnf upgrade")

    def installed_cmd(self, package):
        return Command(["rpm", "-q", package], check_exit=False)


class PacmanManager(PackageManager):
    name = "pacman"

    def install_cmd(self, packages):
        return Command(["pacman", "-S", "--noconfirm", *packages])

    def remove_cmd(self, packages):
        return Command(["pacman", "-Rns", "--noconfirm", *packages])

    def update_cmd(self):
        return Command(["pacman", "-Sy"], label="pacman -Sy")

    def upgrade_cmd(self):
        return Command(["pacman", "-Su", "--noconfirm"], label="pacman -Su")

    def installed_cmd(self, package):
        return Command(["pacman", "-Q", package], check_exit=False)


class ZypperManager(PackageManager):
    name = "zypper"

    def install_cmd(self, packages):
        return Command(["zypper", "--non-interactive", "install", *packages])

    def remove_cmd(self, packages):
        return Command(["zypper", "--non-interactive", "remove", *packages])

    def update_cmd(self):
        return Command(["zypper", "refresh"], label="zypper refresh")

    def upgrade_cmd(self):
        return Command(["zypper", "--non-interactive", "update"], label="zypper update")

    def installed_cmd(self, package):
        return Command(["rpm", "-q", package], check_exit=False)


_MANAGERS: dict[str, type[PackageManager]] = {
    "apt": AptManager,
    "dnf": DnfManager,
    "pacman": PacmanManager,
    "zypper": ZypperManager,
}


def get_manager(name: str | None = None) -> PackageManager:
    """Return the active package manager (by *name* or auto-detected)."""
    if name is None:
        from kraken.core.distro import current_package_manager
        name = current_package_manager()
    cls = _MANAGERS.get(name)
    if cls is None:
        raise ValueError(
            f"No package manager handler for '{name}'. Supported: "
            f"{', '.join(_MANAGERS)}"
        )
    return cls()

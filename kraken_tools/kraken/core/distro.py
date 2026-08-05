"""
Linux distribution detection.

Kraken Tools must know which distribution is running so it can pick the
correct package manager and native packages.  Detection reads
``/etc/os-release`` (the modern standard) and falls back to
``lsb_release`` and a few well-known release files.

Only Linux is supported; a clear error is raised elsewhere.
"""

from __future__ import annotations

import os
import platform
import re
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

from kraken.core.logger import get_logger

log = get_logger("distro")

# Map of distribution id -> package manager family.
# "family" drives which command runner is selected.
DISTRO_PM: dict[str, str] = {
    "ubuntu": "apt",
    "debian": "apt",
    "linuxmint": "apt",
    "pop": "apt",          # Pop!_OS reports id "pop"
    "elementary": "apt",
    "kali": "apt",
    "raspbian": "apt",
    "fedora": "dnf",
    "rocky": "dnf",
    "almalinux": "dnf",
    "rhel": "dnf",
    "centos": "dnf",
    "arch": "pacman",
    "manjaro": "pacman",
    "endeavouros": "pacman",
    "opensuse": "zypper",
    "suse": "zypper",
    "opensuse-leap": "zypper",
    "opensuse-tumbleweed": "zypper",
}

# Ubuntu derivatives that do not report id=ubuntu but share apt.
_APT_DERIVATIVES = {"linuxmint", "pop", "elementary", "kali", "raspbian"}


@dataclass
class Distribution:
    """Detected Linux distribution."""

    id: str = "unknown"
    name: str = "Unknown Linux"
    version_id: str = ""
    pretty_name: str = "Unknown Linux"
    id_like: str = ""
    package_manager: str = "unknown"
    is_derivative: bool = field(default=False, repr=False)

    @property
    def display_name(self) -> str:
        return self.pretty_name or self.name

    def __str__(self) -> str:  # pragma: no cover - cosmetic
        return f"{self.pretty_name} ({self.id})"


def _read_os_release() -> dict[str, str]:
    """Parse ``/etc/os-release`` into a dictionary."""
    data: dict[str, str] = {}
    path = Path("/etc/os-release")
    if not path.exists():
        return data
    try:
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            data[key.strip()] = value.strip().strip("\"'")
    except OSError as exc:  # pragma: no cover - defensive
        log.warning("Could not read /etc/os-release: %s", exc)
    return data


def _os_release_values(data: dict[str, str], key: str) -> list[str]:
    """Return all values for ``ID`` and ``ID_LIKE`` as a list."""
    out: list[str] = []
    for k in (key,):
        if data.get(k):
            out.extend(re.split(r"[\s]+", data[k].strip()))
    # Also parse from ID_LIKE when asked for ID and vice versa.
    other = "ID_LIKE" if key == "ID" else "ID"
    if data.get(other):
        out.extend(re.split(r"[\s]+", data[other].strip()))
    return [x.lower() for x in out if x]


@lru_cache(maxsize=1)
def detect_distribution() -> Distribution:
    """Detect and cache the current distribution."""
    # Refuse to run on non-Linux hosts with a clear error.
    if platform.system() != "Linux":
        raise OSError(
            f"Kraken Tools only supports Linux. Current platform: "
            f"{platform.system()}"
        )

    os_rel = _read_os_release()
    dist = Distribution(
        id=os_rel.get("ID", "unknown").lower(),
        name=os_rel.get("NAME", "Unknown Linux"),
        version_id=os_rel.get("VERSION_ID", ""),
        pretty_name=os_rel.get("PRETTY_NAME", os_rel.get("NAME", "Unknown Linux")),
        id_like=os_rel.get("ID_LIKE", "").lower(),
    )

    ids = _os_release_values(os_rel, "ID")

    # Choose package manager: exact id first, then id_like chain.
    for candidate in ids:
        if candidate in DISTRO_PM:
            dist.package_manager = DISTRO_PM[candidate]
            dist.is_derivative = candidate != dist.id and dist.id in _APT_DERIVATIVES
            break
    else:
        # Last resort heuristic: is lsb_release available?
        lsb = _read_lsb_release_id()
        if lsb in DISTRO_PM:
            dist.package_manager = DISTRO_PM[lsb]
        else:
            log.warning("No package manager matched for ids=%s", ids)

    log.info("Detected distribution: %s (pm=%s)", dist, dist.package_manager)
    return dist


def _read_lsb_release_id() -> str:
    """Best-effort read of the lsb_release distributor id."""
    for path in ("/etc/lsb-release", "/etc/distrib-release"):
        try:
            p = Path(path)
            if p.exists():
                for line in p.read_text(encoding="utf-8").splitlines():
                    if line.startswith("DISTRIB_ID="):
                        return line.partition("=")[2].strip().strip("\"'").lower()
        except OSError:
            continue
    return ""


def current_package_manager() -> str:
    """Return the package-manager family for the host distribution."""
    return detect_distribution().package_manager


def is_root() -> bool:
    """Return True when running with root privileges (uid 0)."""
    return hasattr(os, "geteuid") and os.geteuid() == 0

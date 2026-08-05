"""
Health dashboard metrics.

Collects the numbers shown on the Dashboard: installed languages/SDKs/tools,
broken installs, compiler versions, disk usage, package-manager status and
a summary of the environment.
"""

from __future__ import annotations

import os
import shutil
from dataclasses import dataclass, field
from pathlib import Path

from kraken.core.distro import detect_distribution
from kraken.core.logger import get_logger
from kraken.core.runner import run_command
from kraken.plugins.base import REGISTRY, CATEGORIES

log = get_logger("health")


@dataclass
class HealthReport:
    """Snapshot of the developer environment's health."""

    distribution: str = ""
    package_manager: str = ""
    root: bool = False
    total_plugins: int = 0
    installed: int = 0
    by_category: dict[str, int] = field(default_factory=dict)
    broken: list[str] = field(default_factory=list)
    versions: dict[str, str] = field(default_factory=dict)
    updates_available: int = 0
    disk_total: int = 0
    disk_used: int = 0
    disk_free: int = 0
    path_entries: int = 0
    home: str = ""


def _disk_usage():
    try:
        return shutil.disk_usage(Path.home())
    except OSError:
        return None


def collect_health(engine) -> HealthReport:
    """Gather health metrics synchronously."""
    rep = HealthReport()
    dist = detect_distribution()
    rep.distribution = dist.display_name
    rep.package_manager = dist.package_manager
    rep.root = getattr(os, "geteuid", lambda: -1)() == 0
    rep.home = str(Path.home())

    rep.path_entries = len(os.environ.get("PATH", "").split(os.pathsep))

    du = _disk_usage()
    if du:
        rep.disk_total, rep.disk_used, rep.disk_free = du.total, du.used, du.free

    for cat in CATEGORIES:
        rep.by_category[cat] = 0

    for p in REGISTRY.all():
        rep.total_plugins += 1
        installed, version = engine.verify(p)
        rep.versions[p.id] = version
        if installed:
            rep.installed += 1
            rep.by_category[p.category] = rep.by_category.get(p.category, 0) + 1
        # A tool is "broken" if its binary exists but reports nothing usable.
        else:
            # Check whether the binary exists but verification failed.
            argv = p.check[0]
            if argv and shutil.which(argv[0]):
                rep.broken.append(p.name)

    # Package-manager status: can we reach the index?  (best-effort)
    rep.updates_available = 0
    log.info("Health collected: %d/%d installed", rep.installed, rep.total_plugins)
    return rep


def human_bytes(n: int) -> str:
    """Format a byte count human-readably."""
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024 or unit == "TB":
            return f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} TB"

"""
Kraken Tools entry point.

Usage:
    python -m kraken            # launch the GUI
    python -m kraken --version  # print version info
    python -m kraken --health   # print a text health report and exit
"""

from __future__ import annotations

import argparse
import sys

from kraken import __app_name__, __version__
from kraken.config import ensure_dirs, banner


def _print_health() -> int:
    from kraken.core.installer import InstallerEngine
    from kraken.core.health import collect_health, human_bytes
    from kraken.core.pluginhub import build_registry
    from kraken.templates import all_templates

    ensure_dirs()
    build_registry()
    rep = collect_health(InstallerEngine())
    print("=" * 60)
    print(f"{__app_name__} v{__version__} — health report")
    print("=" * 60)
    print(f"Distribution      : {rep.distribution}")
    print(f"Package manager   : {rep.package_manager}")
    print(f"Running as root   : {rep.root}")
    print(f"Plugins loaded    : {rep.total_plugins}")
    print(f"Installed tools   : {rep.installed}")
    print(f"Broken tools      : {len(rep.broken)} {rep.broken if rep.broken else ''}")
    print(f"Disk free         : {human_bytes(rep.disk_free)}")
    print(f"PATH entries      : {rep.path_entries}")
    print(f"Templates         : {', '.join(t.id for t in all_templates())}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog=__app_name__, description=banner())
    parser.add_argument("--version", action="store_true",
                        help="print version and exit")
    parser.add_argument("--health", action="store_true",
                        help="print a text health report and exit")
    parser.add_argument("--offscreen", action="store_true",
                        help="run the GUI with the offscreen Qt platform")
    args = parser.parse_args(argv)

    if args.version:
        print(f"{__app_name__} {__version__}")
        return 0
    if args.health:
        return _print_health()
    if args.offscreen:
        import os
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

    from kraken.app import launch
    return launch()


if __name__ == "__main__":
    sys.exit(main())

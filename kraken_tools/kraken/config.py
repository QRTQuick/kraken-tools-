"""
Application configuration and runtime paths.

Kraken Tools stores everything under a single user data directory so it is
portable and easy to back up.  The default base directory is
``~/.local/share/kraken`` but can be overridden through the environment
variable ``KRAKEN_HOME`` (useful for testing and for portable installs).
"""

from __future__ import annotations

import os
from pathlib import Path

from kraken import __app_name__, __version__


def _default_base() -> Path:
    """Return the base data directory, honouring ``KRAKEN_HOME``."""
    override = os.environ.get("KRAKEN_HOME")
    if override:
        return Path(override).expanduser()
    return Path.home() / ".local" / "share" / "kraken"


BASE_DIR: Path = _default_base()
CONFIG_DIR: Path = BASE_DIR / "config"
DATA_DIR: Path = BASE_DIR / "data"
LOG_DIR: Path = BASE_DIR / "logs"
PLUGIN_DIR: Path = BASE_DIR / "plugins"
CACHE_DIR: Path = BASE_DIR / "cache"
TEMPLATE_DIR: Path = BASE_DIR / "templates"

DB_PATH: Path = DATA_DIR / "kraken.db"
SETTINGS_PATH: Path = CONFIG_DIR / "settings.json"
LOG_PATH: Path = LOG_DIR / "kraken.log"


def ensure_dirs() -> None:
    """Create every directory the application needs, if missing."""
    for d in (CONFIG_DIR, DATA_DIR, LOG_DIR, PLUGIN_DIR, CACHE_DIR, TEMPLATE_DIR):
        d.mkdir(parents=True, exist_ok=True)


def banner() -> str:
    """Return the ASCII banner printed at startup."""
    return (
        f"{__app_name__} v{__version__}\n"
        f"data dir : {BASE_DIR}\n"
        f"log file : {LOG_PATH}"
    )

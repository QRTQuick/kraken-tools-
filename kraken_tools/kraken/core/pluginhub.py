"""
Plugin discovery bootstrap.

Responsible for discovering built-in plugins and any user plugins dropped
into the plugin directory, and for exposing a single shared registry.
"""

from __future__ import annotations

from kraken.config import PLUGIN_DIR, ensure_dirs
from kraken.core.logger import get_logger
from kraken.plugins.base import REGISTRY

log = get_logger("pluginhub")


def build_registry() -> "PluginRegistry":
    """Discover all plugins (built-in + user) and return the registry."""
    ensure_dirs()
    REGISTRY.discover_builtin()
    REGISTRY.discover_user(PLUGIN_DIR)
    log.info("Plugin discovery complete: %d plugins loaded", len(REGISTRY.all()))
    return REGISTRY

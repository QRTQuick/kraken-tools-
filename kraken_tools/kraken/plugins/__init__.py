"""
Kraken plugin packages.

Importing this package does not auto-discover plugins — call
``REGISTRY.discover_builtin()`` once at startup (the app does this in
:mod:`kraken.core.pluginhub`).
"""

from kraken.plugins.base import CATEGORIES, CATEGORY_LABELS, ToolPlugin, register

__all__ = ["CATEGORIES", "CATEGORY_LABELS", "ToolPlugin", "register"]

"""
Plugin base class and registry.

A *plugin* describes a single tool (language, compiler, SDK or developer
utility) that Kraken can install, verify, update and remove.  Every plugin
subclasses :class:`ToolPlugin` and declares:

    * metadata (name, description, category, tags),
    * a list of native system packages (keyed by package-manager family),
    * optional custom install/verify logic,
    * a ``check`` command used to detect/verify the installation.

The core application never hard-codes a language or tool — adding support
for a new tool is as simple as dropping a new plugin module into the
``plugins`` directory (or the user plugin dir).
"""

from __future__ import annotations

import importlib
import pkgutil

from kraken.core.logger import get_logger
from kraken.core.runner import Command
from kraken.core.security import sanitize_argv

log = get_logger("plugins")

# Category order used by the UI.
CATEGORIES = ["language", "compiler", "sdk", "tool"]

CATEGORY_LABELS = {
    "language": "Languages",
    "compiler": "Compilers & Build Tools",
    "sdk": "SDKs",
    "tool": "Developer Tools",
}


class ToolPlugin:
    """
    Base class describing one installable tool.

    Subclasses override the class attributes (declared on the class, not on
    the instance).  ``packages`` maps a package-manager family (``apt``,
    ``dnf``, ``pacman``, ``zypper``) to a list of native package names.

    Instances are lightweight and stateless (plugins are treated as
    read-only descriptions), so mutable attributes are shared class state —
    this is intentional and safe as long as plugins do not mutate them.
    """

    # --- metadata (override in subclasses) ---
    id: str = "tool"
    name: str = "Tool"
    description: str = ""
    category: str = "tool"
    homepage: str = ""
    tags: list[str] = []
    icon_name: str = "puzzle"
    # Native packages keyed by package-manager family.
    packages: dict[str, list[str]] = {}
    # Optional custom commands to run after native install.
    post_install: list[Command] = []
    # Command used to verify/check: (argv, version_flag).
    check: tuple[list[str], str] = (["true"], "")
    # Whether installs for this plugin need root (native installs do).
    requires_privilege: bool = True

    # --- helpers ----------------------------------------------------------
    def native_packages_for(self, family: str) -> list[str]:
        """Return native packages for *family* (or a generic fallback)."""
        return self.packages.get(family, self.packages.get("generic", []))

    def install_commands(self, family: str) -> list[Command]:
        """Return the full ordered list of install commands for *family*."""
        from kraken.core.pkgmanager import get_manager

        cmds: list[Command] = []
        pkgs = self.native_packages_for(family)
        if pkgs:
            manager = get_manager(family)
            cmds.append(manager.install(pkgs))
        cmds.extend(self.post_install)
        return cmds

    def check_command(self) -> Command:
        """Return the verify command (with version flag)."""
        argv, flag = self.check
        return Command(argv + [flag], check_exit=False)

    def display_category(self) -> str:
        return CATEGORY_LABELS.get(self.category, self.category.title())


# --------------------------------------------------------------------------
# Registry
# --------------------------------------------------------------------------

class PluginRegistry:
    """Discovers and indexes all plugins."""

    def __init__(self) -> None:
        self._plugins: dict[str, ToolPlugin] = {}
        self._instances: dict[str, ToolPlugin] = {}

    # -- registration ------------------------------------------------------
    def register(self, plugin: ToolPlugin) -> None:
        self._plugins[plugin.id] = plugin

    # -- discovery ---------------------------------------------------------
    def discover_builtin(self) -> None:
        """Import every plugin module inside ``kraken.plugins``."""
        import kraken.plugins as pkg

        for mod in pkgutil.iter_modules(pkg.__path__):
            if mod.name in ("base",):
                continue
            try:
                importlib.import_module(f"kraken.plugins.{mod.name}")
            except Exception as exc:  # noqa: BLE001 - one bad plugin must not kill the app
                log.error("Failed to load plugin module '%s': %s", mod.name, exc)

    def discover_user(self, plugin_dir: Path | None) -> None:
        """Import plugin modules from a user plugin directory."""
        if plugin_dir is None or not plugin_dir.is_dir():
            return
        import sys

        sys.path.insert(0, str(plugin_dir))
        for mod in pkgutil.iter_modules([str(plugin_dir)]):
            try:
                importlib.import_module(mod.name)
            except Exception as exc:  # noqa: BLE001
                log.error("Failed to load user plugin '%s': %s", mod.name, exc)

    # -- queries -----------------------------------------------------------
    def all(self) -> list[ToolPlugin]:
        return sorted(self._plugins.values(), key=lambda p: p.name.lower())

    def by_category(self, category: str) -> list[ToolPlugin]:
        return sorted(
            (p for p in self._plugins.values() if p.category == category),
            key=lambda p: p.name.lower(),
        )

    def get(self, plugin_id: str) -> ToolPlugin | None:
        return self._plugins.get(plugin_id)

    def search(self, query: str) -> list[ToolPlugin]:
        """Case-insensitive fuzzy-ish search over name, id, tags, description."""
        q = query.strip().lower()
        if not q:
            return self.all()
        scored = []
        for p in self._plugins.values():
            hay = f"{p.name} {p.id} {' '.join(p.tags)} {p.description}".lower()
            score = 0
            if q in p.name.lower():
                score += 10
            if q in p.id.lower():
                score += 8
            if q in hay:
                score += 5
            # subsequence match for fuzzy feel
            if _is_subsequence(q, p.id.lower()):
                score += 3
            if score:
                scored.append((score, p))
        scored.sort(key=lambda x: (-x[0], x[1].name.lower()))
        return [p for _, p in scored]


# The global registry.  Plugins register against this at import time.
REGISTRY = PluginRegistry()


def register(plugin: ToolPlugin) -> ToolPlugin:
    """Register *plugin* in the global registry and return it."""
    REGISTRY.register(plugin)
    log.debug("Registered plugin: %s (%s)", plugin.id, plugin.category)
    return plugin


def _is_subsequence(sub: str, s: str) -> bool:
    it = iter(s)
    return all(ch in it for ch in sub)

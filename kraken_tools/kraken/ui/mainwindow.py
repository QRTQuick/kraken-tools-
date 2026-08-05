"""
Main window shell: neon sidebar + stacked pages + global search.
"""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QButtonGroup,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from kraken.core.logger import get_logger
from kraken.ui import icons
from kraken.ui.bus import AppBus
from kraken.ui.pages.about import AboutPage
from kraken.ui.pages.catalog import CatalogPage
from kraken.ui.pages.dashboard import DashboardPage
from kraken.ui.pages.installed import InstalledPage
from kraken.ui.pages.logs import LogsPage
from kraken.ui.pages.plugins import PluginsPage
from kraken.ui.pages.search import SearchPage
from kraken.ui.pages.settings import SettingsPage
from kraken.ui.pages.templates import TemplatesPage
from kraken.ui.pages.updates import UpdatesPage
from kraken.ui.widgets import Toast

log = get_logger("ui.mainwindow")

#: (label, glyph, kind) where kind is a page builder key.
NAV = [
    ("Dashboard", "cube", "dashboard"),
    ("Languages", "code", "catalog-language"),
    ("Compilers", "cpu", "catalog-compiler"),
    ("SDKs", "layers", "catalog-sdk"),
    ("Developer Tools", "wrench", "catalog-tool"),
    ("Templates", "folder", "templates"),
    ("Installed", "check", "installed"),
    ("Updates", "refresh", "updates"),
    ("Settings", "gear", "settings"),
    ("Plugins", "package", "plugins"),
    ("Logs", "book", "logs"),
    ("About", "heart", "about"),
]


class MainWindow(QWidget):
    """The application's root window."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Kraken Tools")
        self.setMinimumSize(1180, 760)
        self.resize(1320, 860)
        self.setObjectName("Root")

        self.bus = AppBus(self)
        self._pages: dict[str, QWidget] = {}

        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        root.addWidget(self._build_sidebar())
        self._stack = QStackedWidget()
        self._stack.setObjectName("Root")
        root.addWidget(self._stack, 1)

        self._build_pages()
        self._show_page("dashboard")

        # Global job notifications.
        self.bus.jobFinished.connect(self._on_job_finished)

    # -- sidebar ----------------------------------------------------------- #
    def _build_sidebar(self) -> QWidget:
        side = QWidget()
        side.setObjectName("Sidebar")
        side.setFixedWidth(240)
        lay = QVBoxLayout(side)
        lay.setContentsMargins(14, 20, 14, 16)
        lay.setSpacing(6)

        # Branding
        brand = QHBoxLayout()
        logo = QLabel()
        logo.setPixmap(icons.octopus_pixmap(44))
        logo.setFixedSize(48, 48)
        brand.addWidget(logo)
        col = QVBoxLayout()
        col.setSpacing(0)
        t = QLabel("KRAKEN TOOLS")
        t.setObjectName("SidebarTitle")
        tg = QLabel("DEV ENV MANAGER")
        tg.setObjectName("SidebarTag")
        col.addWidget(t)
        col.addWidget(tg)
        brand.addLayout(col, 1)
        lay.addLayout(brand)
        lay.addSpacing(16)

        # Global search
        self._search = QLineEdit()
        self._search.setPlaceholderText("Search…")
        self._search.setClearButtonEnabled(True)
        self._search.setStyleSheet(
            "background:rgba(255,255,255,0.04);border:1px solid #1f2a38;"
            "border-radius:8px;padding:8px 10px;color:#d7e3f4;")
        self._search.textChanged.connect(self._on_search)
        lay.addWidget(self._search)
        lay.addSpacing(12)

        # Nav buttons
        self._nav_group = QButtonGroup(self)
        self._nav_group.setExclusive(True)
        for label, glyph, key in NAV:
            btn = QPushButton(f"  {label}")
            btn.setObjectName("NavButton")
            btn.setIcon(icons.icon(glyph, Qt.magenta if False else "#8fa3bf", 18))
            btn.setCheckable(True)
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda _=False, k=key: self._show_page(k))
            self._nav_group.addButton(btn)
            lay.addWidget(btn)

        lay.addStretch(1)

        # Footer version
        from kraken import __version__
        ver = QLabel(f"v{__version__}")
        ver.setStyleSheet("color:#55627a;font-size:11px;")
        ver.setAlignment(Qt.AlignCenter)
        lay.addWidget(ver)
        return side

    # -- pages ------------------------------------------------------------- #
    def _build_pages(self) -> None:
        pages = {
            "dashboard": DashboardPage(self.bus),
            "catalog-language": CatalogPage(self.bus, "language", "Languages",
                                            "Install programming languages."),
            "catalog-compiler": CatalogPage(self.bus, "compiler",
                                            "Compilers & Build Tools",
                                            "Install compilers and build systems."),
            "catalog-sdk": CatalogPage(self.bus, "sdk", "SDKs",
                                       "Language package managers and SDKs."),
            "catalog-tool": CatalogPage(self.bus, "tool", "Developer Tools",
                                        "Utilities every developer needs."),
            "templates": TemplatesPage(self.bus),
            "installed": InstalledPage(self.bus),
            "updates": UpdatesPage(self.bus),
            "settings": SettingsPage(self.bus),
            "plugins": PluginsPage(self.bus),
            "logs": LogsPage(self.bus),
            "about": AboutPage(self.bus),
            "search": SearchPage(self.bus),
        }
        for key, page in pages.items():
            self._pages[key] = page
            self._stack.addWidget(page)

    def _show_page(self, key: str) -> None:
        self._stack.setCurrentWidget(self._pages[key])
        # deselect nav unless it's a catalog/search handled via search box
        page = self._pages[key]
        if hasattr(page, "refresh"):
            page.refresh()

    def _on_search(self, text: str) -> None:
        self._stack.setCurrentWidget(self._pages["search"])
        self._pages["search"].perform(text)

    # -- job notifications ------------------------------------------------- #
    def _on_job_finished(self, result: dict) -> None:
        name = result.get("tool_name", result.get("plugin_id", "Tool"))
        action = result.get("action", "task")
        if result.get("ok"):
            Toast(self, f"✔ {name}: {action} completed.",
                  "#22c55e").show()
        else:
            Toast(self, f"✖ {name}: {result.get('message', 'failed')}.",
                  "#ef4444").show()

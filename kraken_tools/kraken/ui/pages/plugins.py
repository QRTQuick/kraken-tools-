"""
Plugins page: overview of every loaded plugin and the plugin architecture.
"""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QHeaderView,
    QLabel,
    QTableWidget,
    QTableWidgetItem,
    QHBoxLayout,
    QPushButton,
)

from kraken.plugins.base import CATEGORY_LABELS, REGISTRY
from kraken.ui.pages.base import Page
from kraken.ui.widgets import section_label


class PluginsPage(Page):
    title = "Plugins"
    subtitle = "Kraken is fully plugin-based — add a tool by adding a plugin."

    def build_body(self) -> None:
        intro = QLabel(
            "Adding support for a new language or tool only requires a new "
            "plugin module. Drop a plugin into the user plugin directory "
            "and restart Kraken to load it.")
        intro.setObjectName("CardDesc")
        intro.setWordWrap(True)
        self.add_body_widget(intro)

        self.add_body_widget(section_label("LOADED PLUGINS"))
        self._table = QTableWidget(0, 4)
        self._table.setHorizontalHeaderLabels(["Plugin", "Name", "Category", "Homepage"])
        self._table.verticalHeader().setVisible(False)
        self._table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self._table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self._table.setEditTriggers(QTableWidget.NoEditTriggers)
        self._table.setSelectionBehavior(QTableWidget.SelectRows)
        self._table.setShowGrid(False)
        self.body().addWidget(self._table)
        self._populate()

    def _populate(self) -> None:
        plugins = sorted(REGISTRY.all(), key=lambda p: (p.category, p.name))
        self._table.setRowCount(len(plugins))
        for r, p in enumerate(plugins):
            for c, txt in enumerate(
                    (p.id, p.name,
                     CATEGORY_LABELS.get(p.category, p.category.title()),
                     p.homepage)):
                item = QTableWidgetItem(txt)
                self._table.setItem(r, c, item)

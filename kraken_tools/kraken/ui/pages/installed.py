"""
Installed page: table of installed tools with version, status and actions.
"""

from __future__ import annotations

import threading

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QHeaderView,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QHBoxLayout,
)

from kraken.plugins.base import REGISTRY
from kraken.ui.pages.base import Page
from kraken.ui.theme import ERR, OK, status_color


class InstalledPage(Page):
    title = "Installed"
    subtitle = "Everything currently detected in your environment."

    def build_body(self) -> None:
        self._table = QTableWidget(0, 5)
        self._table.setHorizontalHeaderLabels(
            ["Tool", "Category", "Version", "Status", ""])
        self._table.verticalHeader().setVisible(False)
        self._table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self._table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        self._table.setEditTriggers(QTableWidget.NoEditTriggers)
        self._table.setSelectionBehavior(QTableWidget.SelectRows)
        self._table.setShowGrid(False)
        self.body().addWidget(self._table)
        self.refresh()

    def refresh(self) -> None:
        def _work():
            rows = []
            for p in REGISTRY.all():
                installed, version = self.bus.engine.verify(p)
                rows.append((p, installed, version))
            self.bus.run_on_main(lambda r=rows: self._populate(r))

        threading.Thread(target=_work, daemon=True).start()

    def _populate(self, rows) -> None:
        self._table.setRowCount(0)
        for p, installed, version in rows:
            if not installed:
                continue
            r = self._table.rowCount()
            self._table.insertRow(r)

            name = QTableWidgetItem(p.name)
            name.setData(Qt.UserRole, p.id)
            cat = QTableWidgetItem(p.display_category())
            ver = QTableWidgetItem(version or "?")
            st = QTableWidgetItem("Installed")
            st.setForeground(QColor(OK))

            cell = QTableWidgetItem("")
            btn = QPushButton("Manage")
            btn.setCursor(Qt.PointingHandCursor)
            btn.setProperty("plugin_id", p.id)
            btn.clicked.connect(lambda _=False, pid=p.id: self._manage(pid))
            self._table.setCellWidget(r, 4, btn)

            for col, item in ((0, name), (1, cat), (2, ver), (3, st)):
                self._table.setItem(r, col, item)

    def _manage(self, plugin_id: str) -> None:
        # Route to the update action (reinstall/repair).
        self.bus.updateRequested.emit(plugin_id)

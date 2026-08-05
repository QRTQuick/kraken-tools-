"""
Logs page: activity log from the database plus the raw log file path.
"""

from __future__ import annotations

import time

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QHeaderView, QLabel, QTableWidget, QTableWidgetItem

from kraken.config import LOG_PATH
from kraken.core.database import DB
from kraken.ui.pages.base import Page
from kraken.ui.theme import ERR, NEON, OK, WARN
from kraken.ui.widgets import section_label

_QCOLORS = {"INFO": QColor(OK), "WARNING": QColor(WARN), "ERROR": QColor(ERR)}


class LogsPage(Page):
    title = "Logs"
    subtitle = "Every installation and action is recorded here."

    def build_body(self) -> None:
        info = QLabel(f"Full log file: {LOG_PATH}")
        info.setObjectName("CardMeta")
        self.add_body_widget(info)

        self.add_body_widget(section_label("ACTIVITY LOG"))
        self._table = QTableWidget(0, 3)
        self._table.setHorizontalHeaderLabels(["Time", "Level", "Message"])
        self._table.verticalHeader().setVisible(False)
        self._table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self._table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        self._table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self._table.setEditTriggers(QTableWidget.NoEditTriggers)
        self._table.setSelectionBehavior(QTableWidget.SelectRows)
        self._table.setShowGrid(False)
        self.body().addWidget(self._table)
        self.refresh()

    def refresh(self) -> None:
        rows = DB.activity(limit=1000)
        self._table.setRowCount(len(rows))
        for r, row in enumerate(rows):
            ts = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(row["ts"]))
            lvl = QTableWidgetItem(row["level"])
            lvl.setForeground(_QCOLORS.get(row["level"], QColor(NEON)))
            self._table.setItem(r, 0, QTableWidgetItem(ts))
            self._table.setItem(r, 1, lvl)
            self._table.setItem(r, 2, QTableWidgetItem(row["message"]))

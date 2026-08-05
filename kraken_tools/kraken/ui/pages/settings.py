"""
Settings page: privilege tool, behaviour toggles and data management.
"""

from __future__ import annotations

import os

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
)

from kraken.config import BASE_DIR, CACHE_DIR, DATA_DIR, DB_PATH, LOG_PATH
from kraken.core.database import DB
from kraken.ui.pages.base import Page
from kraken.ui.widgets import Toast, section_label


class SettingsPage(Page):
    title = "Settings"
    subtitle = "Configure Kraken Tools behaviour and data."

    def build_body(self) -> None:
        # Privilege tool
        self.add_body_widget(section_label("PRIVILEGES"))
        row = QHBoxLayout()
        row.addWidget(QLabel("Privilege tool (pkexec / sudo):"))
        self._sudo = QLineEdit()
        self._sudo.setPlaceholderText("auto")
        self._sudo.setText(os.environ.get("KRAKEN_SUDO", ""))
        row.addWidget(self._sudo, 1)
        save_sudo = QPushButton("Save")
        save_sudo.setObjectName("Primary")
        save_sudo.setCursor(Qt.PointingHandCursor)
        save_sudo.clicked.connect(self._save_sudo)
        row.addWidget(save_sudo)
        self.add_body_widget(self._wrap(row))
        hint = QLabel(
            "Leave empty for automatic selection (pkexec, then sudo). "
            "Set to e.g. 'sudo' or 'pkexec' to force a specific tool.")
        hint.setObjectName("CardMeta")
        hint.setWordWrap(True)
        self.add_body_widget(hint)

        # Behaviour
        self.add_body_widget(section_label("BEHAVIOUR"))
        self._confirm = QCheckBox("Require confirmation before privileged operations")
        self._confirm.setChecked(bool(DB.get_setting("confirm_privileged", True)))
        self._confirm.toggled.connect(
            lambda v: DB.set_setting("confirm_privileged", bool(v)))
        self.add_body_widget(self._confirm)
        self._auto_scan = QCheckBox("Auto-scan environment on startup")
        self._auto_scan.setChecked(bool(DB.get_setting("auto_scan", True)))
        self._auto_scan.toggled.connect(
            lambda v: DB.set_setting("auto_scan", bool(v)))
        self.add_body_widget(self._auto_scan)

        # Paths
        self.add_body_widget(section_label("PATHS & DATA"))
        info = QLabel(
            f"Data directory : {BASE_DIR}\n"
            f"Database       : {DB_PATH}\n"
            f"Log file       : {LOG_PATH}\n"
            f"Cache          : {CACHE_DIR}\n"
            f"User plugins   : {DATA_DIR.parent / 'plugins'}"
        )
        info.setObjectName("CardMeta")
        info.setWordWrap(True)
        self.add_body_widget(info)

        danger = QHBoxLayout()
        clear_cache = QPushButton("Clear cache")
        clear_cache.setObjectName("Ghost")
        clear_cache.setCursor(Qt.PointingHandCursor)
        clear_cache.clicked.connect(self._clear_cache)
        clear_logs = QPushButton("Clear activity log")
        clear_logs.setObjectName("Danger")
        clear_logs.setCursor(Qt.PointingHandCursor)
        clear_logs.clicked.connect(self._clear_logs)
        danger.addWidget(clear_cache)
        danger.addWidget(clear_logs)
        danger.addStretch(1)
        self.add_body_widget(self._wrap(danger))

    def _wrap(self, layout) -> object:
        from PySide6.QtWidgets import QWidget
        w = QWidget()
        w.setLayout(layout)
        return w

    def _save_sudo(self) -> None:
        os.environ["KRAKEN_SUDO"] = self._sudo.text().strip()
        Toast(self, "Privilege tool updated.").show()

    def _clear_cache(self) -> None:
        import shutil
        if CACHE_DIR.exists():
            shutil.rmtree(CACHE_DIR)
            CACHE_DIR.mkdir(parents=True, exist_ok=True)
        Toast(self, "Cache cleared.").show()

    def _clear_logs(self) -> None:
        DB._conn.execute("DELETE FROM activity_log")
        DB._conn.commit()
        Toast(self, "Activity log cleared.").show()

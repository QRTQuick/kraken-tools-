"""
Updates page: refresh index and upgrade the system, plus repair broken tools.
"""

from __future__ import annotations

import threading

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
)

from kraken.core.logger import get_logger
from kraken.plugins.base import REGISTRY
from kraken.ui.pages.base import Page
from kraken.ui.theme import ERR
from kraken.ui.widgets import Toast, section_label

log = get_logger("ui.updates")


class UpdatesPage(Page):
    title = "Updates & Repairs"
    subtitle = "Refresh the package index, upgrade the system and repair broken tools."

    def build_body(self) -> None:
        row = QHBoxLayout()
        upd = QPushButton("Update & upgrade all packages")
        upd.setObjectName("Primary")
        upd.setCursor(Qt.PointingHandCursor)
        upd.clicked.connect(self._update_all)
        scan = QPushButton("Scan for broken tools")
        scan.setObjectName("Ghost")
        scan.setCursor(Qt.PointingHandCursor)
        scan.clicked.connect(self._scan)
        row.addWidget(upd)
        row.addWidget(scan)
        row.addStretch(1)
        self.add_body_widget(self._wrap(row))

        self.add_body_widget(section_label("BROKEN TOOLS"))
        self._broken = QListWidget()
        self._broken.setSelectionMode(QListWidget.NoSelection)
        self.body().addWidget(self._broken)

        self.add_body_widget(section_label("PACKAGE MANAGER LOG"))
        self._log_box = QLabel("Run an update to see output here.")
        self._log_box.setObjectName("CardMeta")
        self._log_box.setWordWrap(True)
        self.add_body_widget(self._log_box)

        self._scan()

    def _wrap(self, layout) -> object:
        from PySide6.QtWidgets import QWidget
        w = QWidget()
        w.setLayout(layout)
        return w

    def _update_all(self) -> None:
        self._log_box.setText("Updating…")

        def _done(res):
            Toast(self, "Update finished.").show()
            self._scan()

        self.bus.engine.update_all(on_log=self._log_box.setText, on_done=_done)

    def _scan(self) -> None:
        self._broken.clear()

        def _work():
            broken = []
            for p in REGISTRY.all():
                installed, _ = self.bus.engine.verify(p)
                if not installed and p.check[0]:
                    import shutil
                    if shutil.which(p.check[0][0]):
                        broken.append(p)
            self.bus.run_on_main(lambda b=broken: self._show_broken(b))

        threading.Thread(target=_work, daemon=True).start()

    def _show_broken(self, broken) -> None:
        if not broken:
            item = QListWidgetItem("No broken tools detected. ✓")
            item.setForeground(QColor(OK))
            self._broken.addItem(item)
            return
        for p in broken:
            item = QListWidgetItem(f"{p.name} — binary found but not working")
            item.setForeground(QColor(ERR))
            self._broken.addItem(item)
            btn = QPushButton("Repair")
            btn.setCursor(Qt.PointingHandCursor)
            btn.setProperty("plugin_id", p.id)
            btn.clicked.connect(lambda _=False, pid=p.id: self.bus.installRequested.emit(pid))
            self._broken.setItemWidget(item, btn)

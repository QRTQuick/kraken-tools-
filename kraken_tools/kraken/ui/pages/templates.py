"""
Templates page: one-click project scaffolding.
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFileDialog, QGridLayout, QHBoxLayout, QLabel, QPushButton

from kraken.templates import all_templates, search_templates
from kraken.ui import icons
from kraken.ui.pages.base import Page
from kraken.ui.theme import NEON
from kraken.ui.widgets import Toast, placeholder, section_label


class TemplatesPage(Page):
    title = "Project Templates"
    subtitle = "Scaffold a ready-to-build project in one click."

    def build_body(self) -> None:
        self._grid = QGridLayout()
        self._grid.setHorizontalSpacing(14)
        self._grid.setVerticalSpacing(14)
        self.add_body_widget(self._wrap(self._grid))
        self._render()

    def _wrap(self, layout) -> object:
        from PySide6.QtWidgets import QWidget
        w = QWidget()
        w.setLayout(layout)
        return w

    def _render(self) -> None:
        while self._grid.count():
            item = self._grid.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        templates = all_templates()
        if not templates:
            self._grid.addWidget(placeholder("No templates available."), 0, 0)
            return
        for i, t in enumerate(templates):
            self._grid.addWidget(self._template_card(t), i // 3, i % 3)
        self._grid.setColumnStretch(3, 1)

    def _template_card(self, t) -> object:
        from PySide6.QtWidgets import QFrame, QVBoxLayout

        card = QFrame()
        card.setObjectName("Card")
        lay = QVBoxLayout(card)
        lay.setContentsMargins(16, 14, 16, 14)
        lay.setSpacing(8)

        head = QHBoxLayout()
        ico = QLabel()
        ico.setPixmap(icons.icon("folder", NEON, 26).pixmap(26, 26))
        head.addWidget(ico)
        name = QLabel(t.name)
        name.setObjectName("CardTitle")
        head.addWidget(name, 1)
        lang = QLabel(t.language)
        lang.setObjectName("CardMeta")
        head.addWidget(lang)
        lay.addLayout(head)

        desc = QLabel(t.description)
        desc.setObjectName("CardDesc")
        desc.setWordWrap(True)
        lay.addWidget(desc)

        btn = QPushButton("Scaffold project")
        btn.setObjectName("Primary")
        btn.setCursor(Qt.PointingHandCursor)
        btn.clicked.connect(lambda _=False, tid=t.id: self._scaffold(tid))
        lay.addWidget(btn)
        return card

    def _scaffold(self, template_id: str) -> None:
        t = next((x for x in all_templates() if x.id == template_id), None)
        if not t:
            return
        start = str(Path.home() / "Projects")
        folder = QFileDialog.getExistingDirectory(
            self, f"Choose where to create {t.name}", start)
        if not folder:
            return
        target = Path(folder) / t.name.lower().replace(" ", "-").replace(".", "")
        if target.exists():
            target = Path(folder) / f"{t.id}_project"
        created = t.scaffold(target)
        msg = f"Created {len(created)} files in {target}"
        Toast(self, msg, NEON).show()
        self.bus.engine._emit and None
        from kraken.core.database import DB
        DB.add_activity("INFO", f"Scaffolded template {t.id} in {target}")

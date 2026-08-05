"""
Dashboard page: environment health at a glance with quick actions.
"""

from __future__ import annotations

import threading

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton

from kraken.core.health import collect_health, human_bytes
from kraken.plugins.base import CATEGORY_LABELS, REGISTRY
from kraken.ui import icons
from kraken.ui.pages.base import Page
from kraken.ui.theme import BLUE, DIM, ERR, NEON, NEON_SOFT, OK, WARN
from kraken.ui.widgets import StatCard, pill, section_label


class DashboardPage(Page):
    title = "Dashboard"
    subtitle = "Your developer environment at a glance."

    def __init__(self, bus, parent=None):
        super().__init__(bus, parent)
        self._stats_row: list = []

    def build_body(self) -> None:
        # Quick action row
        actions = QHBoxLayout()
        actions.setSpacing(10)
        upd = QPushButton("Update all packages")
        upd.setObjectName("Primary")
        upd.setCursor(Qt.PointingHandCursor)
        upd.clicked.connect(self._update_all)
        verify = QPushButton("Re-scan environment")
        verify.setObjectName("Ghost")
        verify.setCursor(Qt.PointingHandCursor)
        verify.clicked.connect(self.refresh)
        actions.addWidget(upd)
        actions.addWidget(verify)
        actions.addStretch(1)
        self.add_body_widget(self._wrap(actions))

        # Stat grid
        grid_wrap = QHBoxLayout()
        self._stat_layout = grid_wrap
        self.add_body_widget(self._wrap(grid_wrap))

        # Health / distribution row
        self._env = QLabel("")
        self._env.setObjectName("CardMeta")
        self.add_body_widget(self._env)

        # Quick-install languages row
        self.add_body_widget(section_label("QUICK INSTALL — LANGUAGES"))
        self._quick_row = QHBoxLayout()
        self.add_body_widget(self._wrap(self._quick_row))
        self._build_quick_installs()

        self.refresh()

    def _wrap(self, layout) -> object:
        from PySide6.QtWidgets import QWidget
        w = QWidget()
        w.setLayout(layout)
        return w

    def _build_quick_installs(self) -> None:
        for p in REGISTRY.by_category("language")[:8]:
            b = QPushButton(p.name)
            b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda _=False, pid=p.id: self.bus.installRequested.emit(pid))
            self._quick_row.addWidget(b)
        self._quick_row.addStretch(1)

    def _update_all(self) -> None:
        def _done(_res):
            from kraken.ui.widgets import Toast
            Toast(self, "System packages updated.").show()
        self.bus.engine.update_all(on_done=_done)

    def refresh(self) -> None:
        # Show a loading state, then refresh in background.
        self._env.setText("Scanning environment…")

        def _work():
            rep = collect_health(self.bus.engine)
            self.bus.run_on_main(lambda: self._apply_health(rep))

        threading.Thread(target=_work, daemon=True).start()

    def _apply_health(self, rep) -> None:
        # Clear old stat cards.
        while self._stat_layout.count():
            item = self._stat_layout.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()

        inst_lang = rep.by_category.get("language", 0)
        inst_tools = rep.installed - inst_lang
        cards = [
            StatCard(str(inst_lang), "Languages installed", NEON, "code"),
            StatCard(str(rep.installed), "Tools installed", NEON_SOFT, "check"),
            StatCard(str(len(rep.broken)), "Broken tools", ERR if rep.broken else OK, "wrench"),
            StatCard(rep.package_manager.upper(), "Package manager", BLUE, "package"),
            StatCard(human_bytes(rep.disk_free), "Disk free", OK, "server"),
            StatCard(str(rep.path_entries), "PATH entries", WARN, "cpu"),
        ]
        for c in cards:
            self._stat_layout.addWidget(c)

        root = "Yes" if rep.root else "No (elevation via pkexec/sudo)"
        self._env.setText(
            f"Distribution: {rep.distribution}    |    Package manager: "
            f"{rep.package_manager.upper()}    |    Running as root: {root}    |    "
            f"Home: {rep.home}"
        )

    def _on_step(self, pid, text):
        pass

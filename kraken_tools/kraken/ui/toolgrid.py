"""
Tool grid panel: a fuzzy-searchable grid of :class:`ToolCard` widgets used by
the Languages / Compilers / SDKs / Tools pages.

Statuses are resolved by verifying each plugin's check-command in a
background thread so the UI stays responsive.
"""

from __future__ import annotations

import threading

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QGridLayout, QLineEdit, QVBoxLayout, QWidget

from kraken.plugins.base import ToolPlugin
from kraken.ui.widgets import ToolCard, placeholder, section_label


class ToolGrid(QWidget):
    installRequested = Signal(str)
    removeRequested = Signal(str)
    updateRequested = Signal(str)
    verifyRequested = Signal(str)

    def __init__(self, bus, plugins: list[ToolPlugin], columns: int = 3, parent=None):
        super().__init__(parent)
        self.bus = bus
        self._plugins = list(plugins)
        self._columns = columns
        self._cards: dict[str, ToolCard] = {}
        self._status: dict[str, str] = {}
        self._version: dict[str, str] = {}

        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(12)

        # Search box
        search = QLineEdit()
        search.setPlaceholderText("🔍  Instant fuzzy search…")
        search.setClearButtonEnabled(True)
        search.textChanged.connect(self._apply_filter)
        lay.addWidget(search)

        self._count = section_label(f"{len(self._plugins)} tools")
        lay.addWidget(self._count)

        # Cards container
        self._container = QWidget()
        self._grid = QGridLayout(self._container)
        self._grid.setContentsMargins(0, 0, 0, 0)
        self._grid.setHorizontalSpacing(14)
        self._grid.setVerticalSpacing(14)
        lay.addWidget(self._container)

        self._rebuild(self._plugins)
        self._start_verification()

    # -- verification ------------------------------------------------------ #
    def _start_verification(self) -> None:
        def _work():
            for p in self._plugins:
                installed, version = self.bus.engine.verify(p)
                status = "installed" if installed else "unknown"
                self._status[p.id] = status
                self._version[p.id] = version
                card = self._cards.get(p.id)
                if card:
                    self.bus.run_on_main(
                        lambda c=card, s=status, v=version: c.set_status(s, v))
        threading.Thread(target=_work, daemon=True).start()

    def apply_verified_to(self, plugin_id: str, status: str, version: str) -> None:
        card = self._cards.get(plugin_id)
        if card:
            card.set_status(status, version)

    # -- filtering --------------------------------------------------------- #
    def _apply_filter(self, text: str) -> None:
        matches = self.bus_reg_search(text) if hasattr(self, "bus_reg_search") else []
        # Default: use plugin registry search on bus.
        matches = self._search_plugins(text)
        self._rebuild(matches)

    def _search_plugins(self, text: str) -> list[ToolPlugin]:
        if not text.strip():
            return self._plugins
        q = text.strip().lower()
        out = []
        for p in self._plugins:
            hay = f"{p.name} {p.id} {' '.join(p.tags)} {p.description}".lower()
            if q in p.name.lower() or q in p.id.lower() or q in hay:
                out.append(p)
        return out

    def _rebuild(self, plugins: list[ToolPlugin]) -> None:
        # clear grid
        while self._grid.count():
            item = self._grid.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()
        self._cards.clear()
        self._count.setText(f"{len(plugins)} tools")

        if not plugins:
            self._grid.addWidget(placeholder("No matching tools."), 0, 0)
            return

        for i, p in enumerate(plugins):
            card = ToolCard(p, status=self._status.get(p.id, "unknown"),
                            version=self._version.get(p.id, ""))
            card.installRequested.connect(self.installRequested)
            card.removeRequested.connect(self.removeRequested)
            card.updateRequested.connect(self.updateRequested)
            card.verifyRequested.connect(self.verifyRequested)
            self._cards[p.id] = card
            r, c = divmod(i, self._columns)
            self._grid.addWidget(card, r, c)
        # make grid stretch-friendly
        self._grid.setColumnStretch(self._columns, 1)

    # -- external status updates ------------------------------------------ #
    def on_job_step(self, plugin_id: str, text: str) -> None:
        card = self._cards.get(plugin_id)
        if card:
            card.set_status("running")
            card.set_log(text)

    def on_job_log(self, plugin_id: str, line: str) -> None:
        card = self._cards.get(plugin_id)
        if card:
            card.set_log(line)

    def on_job_done(self, result: dict) -> None:
        pid = result["plugin_id"]
        card = self._cards.get(pid)
        if not card:
            return
        card.set_busy(False)
        if result.get("installed"):
            card.set_status("installed", result.get("version", ""))
        elif result.get("ok"):
            card.set_status("unknown")
        else:
            card.set_status("broken")

    def set_busy(self, plugin_id: str, busy: bool) -> None:
        card = self._cards.get(plugin_id)
        if card:
            card.set_busy(busy)
            if busy:
                card.set_status("running")

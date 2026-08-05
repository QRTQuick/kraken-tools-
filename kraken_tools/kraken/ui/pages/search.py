"""
Global search page: instant fuzzy search across languages, tools, templates
and pages.  Accessed from the sidebar search box.
"""

from __future__ import annotations

from PySide6.QtWidgets import QLabel

from kraken.plugins.base import REGISTRY
from kraken.templates import search_templates
from kraken.ui.pages.base import Page
from kraken.ui.toolgrid import ToolGrid
from kraken.ui.widgets import section_label


class SearchPage(Page):
    title = "Search"
    subtitle = "Fuzzy search across tools and templates."

    def __init__(self, bus, parent=None):
        self._current_query = ""
        super().__init__(bus, parent)
        self._tool_grid: ToolGrid | None = None

    def build_body(self) -> None:
        # placeholder; rebuilt on each query
        pass

    def perform(self, query: str) -> None:
        self._current_query = query
        # clear body
        while self.body().count():
            item = self.body().takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        q = query.strip()
        if not q:
            lbl = QLabel("Type in the search box to find tools and templates.")
            lbl.setObjectName("CardMeta")
            self.add_body_widget(lbl)
            return

        tools = REGISTRY.search(q)
        tpls = search_templates(q)

        self._title.setText("Search Results")
        self._subtitle.setText(f'Results for "{q}" — {len(tools)} tools, '
                               f'{len(tpls)} templates')

        if tools:
            self.add_body_widget(section_label("TOOLS"))
            self._tool_grid = ToolGrid(self.bus, tools)
            self.add_body_widget(self._tool_grid)
            self._tool_grid.installRequested.connect(self.bus.installRequested)
            self._tool_grid.removeRequested.connect(self.bus.removeRequested)
            self._tool_grid.updateRequested.connect(self.bus.updateRequested)
            self._tool_grid.verifyRequested.connect(self.bus.verifyRequested)
            self.bus.jobStep.connect(self._tool_grid.on_job_step)
            self.bus.jobLog.connect(self._tool_grid.on_job_log)
            self.bus.jobFinished.connect(self._tool_grid.on_job_done)

        if tpls:
            self.add_body_widget(section_label("TEMPLATES"))
            for t in tpls:
                lbl = QLabel(f"• {t.name}  ({t.language}) — {t.description}")
                lbl.setObjectName("CardDesc")
                lbl.setWordWrap(True)
                self.add_body_widget(lbl)

        if not tools and not tpls:
            lbl = QLabel("No results found.")
            lbl.setObjectName("CardMeta")
            self.add_body_widget(lbl)

    def refresh(self) -> None:
        if self._current_query:
            self.perform(self._current_query)

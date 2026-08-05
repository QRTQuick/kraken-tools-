"""
Generic catalog page for Languages / Compilers & Build Tools / SDKs /
Developer Tools.  Renders a searchable grid of tool cards for one category.
"""

from __future__ import annotations

from kraken.plugins.base import REGISTRY
from kraken.ui.pages.base import Page
from kraken.ui.toolgrid import ToolGrid


class CatalogPage(Page):
    """Shows all plugins of a given category in a searchable grid."""

    def __init__(self, bus, category: str, title: str, subtitle: str, parent=None):
        self.category = category
        self.title = title
        self.subtitle = subtitle
        super().__init__(bus, parent)

    def build_body(self) -> None:
        plugins = REGISTRY.by_category(self.category)
        self.grid = ToolGrid(self.bus, plugins)
        self.body().addWidget(self.grid)

        # forward card requests -> bus
        self.grid.installRequested.connect(self.bus.installRequested)
        self.grid.removeRequested.connect(self.bus.removeRequested)
        self.grid.updateRequested.connect(self.bus.updateRequested)
        self.grid.verifyRequested.connect(self.bus.verifyRequested)

        self.bus.jobStep.connect(self._on_step)
        self.bus.jobLog.connect(self._on_log)
        self.bus.jobFinished.connect(self._on_done)

    def _on_step(self, plugin_id: str, text: str) -> None:
        self.grid.on_job_step(plugin_id, text)
        self.grid.set_busy(plugin_id, True)

    def _on_log(self, plugin_id: str, line: str) -> None:
        self.grid.on_job_log(plugin_id, line)

    def _on_done(self, result: dict) -> None:
        self.grid.on_job_done(result)

    def refresh(self) -> None:
        self.grid._start_verification()

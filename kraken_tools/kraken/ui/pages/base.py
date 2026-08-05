"""
Base page: a scrollable content view with a header.

Every page subclass implements :meth:`build_body` and can implement
:meth:`refresh` (called when the page is shown or when data changes).
"""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QLabel,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from kraken.ui.theme import MUTED


class Page(QFrame):
    """Base class for all Kraken pages."""

    def __init__(self, bus, parent=None):
        super().__init__(parent)
        self.bus = bus
        self.setObjectName("Root")
        self._root = QVBoxLayout(self)
        self._root.setContentsMargins(28, 24, 28, 24)
        self._root.setSpacing(18)

        # Header
        self._title = QLabel(self.title)
        self._title.setObjectName("PageTitle")
        self._subtitle = QLabel(self.subtitle)
        self._subtitle.setObjectName("PageSub")
        self._subtitle.setWordWrap(True)
        self._root.addWidget(self._title)
        self._root.addWidget(self._subtitle)

        # Body scroll area
        self._scroll = QScrollArea()
        self._scroll.setWidgetResizable(True)
        self._scroll.setFrameShape(QFrame.NoFrame)
        self._scroll.setStyleSheet("background:transparent;")
        self._body = QWidget()
        self._body.setObjectName("Root")
        self._body_layout = QVBoxLayout(self._body)
        self._body_layout.setContentsMargins(0, 0, 0, 0)
        self._body_layout.setSpacing(14)
        self._body_layout.addStretch(1)
        self._scroll.setWidget(self._body)
        self._root.addWidget(self._scroll, 1)

        self.build_body()

    #: overridden by subclasses
    title = "Page"
    subtitle = ""

    def build_body(self) -> None:
        """Populate ``self._body_layout``."""

    def body(self) -> QVBoxLayout:
        return self._body_layout

    def refresh(self) -> None:
        """Called whenever the page should reload its data."""

    def add_body_widget(self, widget: QWidget) -> None:
        # Insert before the trailing stretch.
        self._body_layout.insertWidget(self._body_layout.count() - 1, widget)

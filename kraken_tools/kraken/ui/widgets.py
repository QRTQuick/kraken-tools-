"""
Reusable GUI widgets: tool cards, stat cards, toasts, and small helpers.
"""

from __future__ import annotations

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from kraken.plugins.base import ToolPlugin
from kraken.ui import icons
from kraken.ui.theme import DIM, MUTED, NEON, OK, ERR, WARN, status_color


def pill(text: str, color: str) -> QLabel:
    """Return a small rounded status label."""
    lbl = QLabel(text)
    lbl.setObjectName("CardStatus")
    lbl.setStyleSheet(
        f"QLabel {{ color: {color}; background: {color}22; border: 1px solid {color}55;"
        f" border-radius: 10px; padding: 2px 10px; font-weight:700; }}"
    )
    return lbl


# --------------------------------------------------------------------------
# Tool card
# --------------------------------------------------------------------------
class ToolCard(QFrame):
    """Card representing one tool/plugin with action buttons + progress."""

    installRequested = Signal(str)
    removeRequested = Signal(str)
    updateRequested = Signal(str)
    verifyRequested = Signal(str)

    def __init__(self, plugin: ToolPlugin, status: str = "unknown",
                 version: str = "", parent=None):
        super().__init__(parent)
        self.plugin = plugin
        self.setObjectName("Card")
        self.setCursor(Qt.PointingHandCursor)
        self.setMinimumHeight(150)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(16, 14, 16, 14)
        lay.setSpacing(8)

        # top row: icon + title + status pill
        top = QHBoxLayout()
        ico = QLabel()
        ico.setPixmap(icons.icon_for(plugin, 34).pixmap(34, 34))
        ico.setFixedSize(38, 38)
        title_col = QVBoxLayout()
        title_col.setSpacing(1)
        t = QLabel(plugin.name)
        t.setObjectName("CardTitle")
        cat = QLabel(plugin.display_category())
        cat.setObjectName("CardMeta")
        title_col.addWidget(t)
        title_col.addWidget(cat)
        top.addWidget(ico)
        top.addLayout(title_col, 1)
        self._status_pill = pill(self._pill_text(status), status_color(status))
        top.addWidget(self._status_pill, 0, Qt.AlignTop)
        lay.addLayout(top)

        desc = QLabel(plugin.description)
        desc.setObjectName("CardDesc")
        desc.setWordWrap(True)
        lay.addWidget(desc)

        # version + meta
        meta = QLabel()
        meta.setObjectName("CardMeta")
        meta.setText(f"tags: {', '.join(plugin.tags[:4])}")
        lay.addWidget(meta)
        self._version = QLabel()
        self._version.setObjectName("CardMeta")
        lay.addWidget(self._version)

        # progress
        self._bar = QProgressBar()
        self._bar.setRange(0, 0)  # indeterminate while running
        self._bar.setVisible(False)
        self._bar.setFixedHeight(8)
        lay.addWidget(self._bar)

        # buttons
        btns = QHBoxLayout()
        btns.setSpacing(8)
        self._install = QPushButton("Install")
        self._install.setObjectName("Primary")
        self._install.setCursor(Qt.PointingHandCursor)
        self._remove = QPushButton("Remove")
        self._remove.setObjectName("Danger")
        self._remove.setCursor(Qt.PointingHandCursor)
        self._verify = QPushButton("Verify")
        self._verify.setObjectName("Ghost")
        self._verify.setCursor(Qt.PointingHandCursor)

        for b in (self._install, self._remove, self._verify):
            btns.addWidget(b)
        btns.addStretch(1)
        lay.addLayout(btns)

        self._install.clicked.connect(lambda: self.installRequested.emit(plugin.id))
        self._remove.clicked.connect(lambda: self.removeRequested.emit(plugin.id))
        self._verify.clicked.connect(lambda: self.verifyRequested.emit(plugin.id))

        self.set_status(status, version)
        self._busy = False

    # -- public state API -------------------------------------------------- #
    def _pill_text(self, status: str) -> str:
        return {
            "installed": "Installed",
            "running": "Working…",
            "broken": "Broken",
            "updatable": "Update avail.",
        }.get(status, status.title())

    def set_status(self, status: str, version: str = "") -> None:
        if status == "installed":
            self._status_pill.setText("Installed")
            self._status_pill.setStyleSheet(
                f"color:{OK};background:{OK}22;border:1px solid {OK}55;"
                f"border-radius:10px;padding:2px 10px;font-weight:700;")
            self._version.setText(f"v{version}" if version else "installed")
            self._install.setText("Reinstall")
        elif status == "running":
            self._status_pill.setText("Working…")
            self._status_pill.setStyleSheet(
                f"color:{NEON};background:{NEON}22;border:1px solid {NEON}55;"
                f"border-radius:10px;padding:2px 10px;font-weight:700;")
        elif status == "broken":
            self._status_pill.setText("Broken")
            self._status_pill.setStyleSheet(
                f"color:{ERR};background:{ERR}22;border:1px solid {ERR}55;"
                f"border-radius:10px;padding:2px 10px;font-weight:700;")
            self._install.setText("Repair")
        elif status == "updatable":
            self._status_pill.setText("Update avail.")
            self._status_pill.setStyleSheet(
                f"color:{WARN};background:{WARN}22;border:1px solid {WARN}55;"
                f"border-radius:10px;padding:2px 10px;font-weight:700;")
            self._install.setText("Update")
        else:
            self._status_pill.setText("Not installed")
            self._status_pill.setStyleSheet(
                f"color:{MUTED};background:{MUTED}22;border:1px solid {MUTED}55;"
                f"border-radius:10px;padding:2px 10px;font-weight:700;")
            self._version.setText("")
            self._install.setText("Install")

    def set_busy(self, busy: bool) -> None:
        self._busy = busy
        self._bar.setVisible(busy)
        self._install.setEnabled(not busy)
        self._remove.setEnabled(not busy)
        self._verify.setEnabled(not busy)

    def set_log(self, line: str) -> None:
        self._version.setText(line[-80:])


# --------------------------------------------------------------------------
# Stat card (used on the dashboard)
# --------------------------------------------------------------------------
class StatCard(QFrame):
    def __init__(self, value: str, label: str, accent: str = NEON, glyph: str = "cube",
                 parent=None):
        super().__init__(parent)
        self.setObjectName("Card")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(16, 14, 16, 14)
        lay.setSpacing(6)

        row = QHBoxLayout()
        ico = QLabel()
        ico.setPixmap(icons.icon(glyph, accent, 22).pixmap(22, 22))
        ico.setFixedSize(26, 26)
        row.addWidget(ico)
        row.addStretch(1)
        lay.addLayout(row)

        v = QLabel(value)
        v.setObjectName("StatValue")
        v.setStyleSheet(f"color:{accent};")
        lab = QLabel(label)
        lab.setObjectName("StatLabel")
        lab.setWordWrap(True)
        lay.addWidget(v)
        lay.addWidget(lab)
        lay.addStretch(1)


# --------------------------------------------------------------------------
# Toast notification
# --------------------------------------------------------------------------
class Toast(QFrame):
    """Transient notification that auto-hides after a few seconds."""

    def __init__(self, parent: QWidget, message: str, color: str = OK):
        super().__init__(parent)
        self.setObjectName("Toast")
        lay = QHBoxLayout(self)
        lay.setContentsMargins(16, 10, 16, 10)
        lbl = QLabel(message)
        lbl.setObjectName("ToastText")
        lbl.setWordWrap(True)
        bar = QLabel()
        bar.setFixedWidth(4)
        bar.setStyleSheet(f"background:{color};border-radius:2px;")
        lay.addWidget(bar)
        lay.addWidget(lbl, 1)
        self.adjustSize()
        self.setStyleSheet(
            f"QFrame#Toast {{ background: rgba(10,14,20,0.96); "
            f"border:1px solid {color}; border-radius:10px; }}"
        )
        QTimer.singleShot(3500, self.deleteLater)

    def show_toast(self):
        self.raise_()
        self.show()


# --------------------------------------------------------------------------
# Section label helper
# --------------------------------------------------------------------------
def section_label(text: str) -> QLabel:
    lbl = QLabel(text)
    lbl.setStyleSheet(f"font-size:14px;font-weight:800;color:{MUTED};"
                      f"letter-spacing:1px;")
    return lbl


def placeholder(text: str) -> QLabel:
    lbl = QLabel(text)
    lbl.setObjectName("CardMeta")
    lbl.setAlignment(Qt.AlignCenter)
    return lbl

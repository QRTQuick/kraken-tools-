"""
Global stylesheet and colour palette.

Kraken Tools uses a dark "cyberpunk hacker" theme: near-black background,
deep charcoal panels, neon blue and electric cyan accents, glassmorphism
(half-transparent surfaces with soft borders) and rounded corners.

Everything here is applied via one global QSS stylesheet, so colours stay
consistent across every page.
"""

from __future__ import annotations

# --- palette -------------------------------------------------------------
BG = "#0a0e14"           # window background
BG_SOFT = "#0d121a"      # softer background
PANEL = "#10161f"        # card / panel background
PANEL_2 = "#141c28"      # slightly lighter panel
STROKE = "#1f2a38"       # subtle borders
NEON = "#00d9ff"         # electric cyan
NEON_SOFT = "#4dd8ff"
BLUE = "#3b82f6"         # neon blue
BLUE_DARK = "#1e40af"
TEXT = "#d7e3f4"         # primary text
MUTED = "#7a8699"        # secondary text
DIM = "#55627a"
OK = "#22c55e"
WARN = "#f59e0b"
ERR = "#ef4444"
GLASS = "rgba(16,22,31,0.72)"


def _app_stylesheet() -> str:
    """Return the full QSS applied to the application."""
    return f"""
    * {{
        font-family: "Inter", "Segoe UI", "Ubuntu", "DejaVu Sans", sans-serif;
        color: {TEXT};
        outline: none;
    }}
    QWidget#Root {{
        background-color: {BG};
    }}

    /* ---- sidebar ---- */
    QWidget#Sidebar {{
        background-color: {BG_SOFT};
        border-right: 1px solid {STROKE};
    }}
    QLabel#SidebarTitle {{
        color: {NEON};
        font-size: 18px;
        font-weight: 800;
        letter-spacing: 1px;
    }}
    QLabel#SidebarTag {{
        color: {MUTED};
        font-size: 10px;
        letter-spacing: 2px;
    }}
    QPushButton#NavButton {{
        background: transparent;
        border: none;
        border-left: 3px solid transparent;
        border-radius: 8px;
        padding: 10px 14px;
        text-align: left;
        font-size: 14px;
        font-weight: 500;
        color: {MUTED};
    }}
    QPushButton#NavButton:hover {{
        background: {PANEL_2};
        color: {TEXT};
    }}
    QPushButton#NavButton:checked {{
        background: rgba(0,217,255,0.10);
        border-left: 3px solid {NEON};
        color: {NEON};
        font-weight: 700;
    }}

    /* ---- page header ---- */
    QLabel#PageTitle {{
        font-size: 24px;
        font-weight: 800;
        color: {TEXT};
    }}
    QLabel#PageSub {{
        font-size: 13px;
        color: {MUTED};
    }}

    /* ---- cards ---- */
    QFrame#Card {{
        background-color: {GLASS};
        border: 1px solid {STROKE};
        border-radius: 14px;
    }}
    QFrame#Card:hover {{
        border: 1px solid rgba(0,217,255,0.55);
        background-color: rgba(20,28,40,0.85);
    }}
    QFrame#CardSelected {{
        background-color: rgba(0,217,255,0.08);
        border: 1px solid {NEON};
    }}
    QLabel#CardTitle {{
        font-size: 15px;
        font-weight: 700;
        color: {TEXT};
    }}
    QLabel#CardDesc {{
        font-size: 12px;
        color: {MUTED};
    }}
    QLabel#CardMeta {{
        font-size: 11px;
        color: {DIM};
    }}
    QLabel#CardStatus {{
        font-size: 11px;
        font-weight: 600;
    }}
    QLabel#StatValue {{
        font-size: 26px;
        font-weight: 800;
        color: {NEON};
    }}
    QLabel#StatLabel {{
        font-size: 12px;
        color: {MUTED};
    }}

    /* ---- buttons ---- */
    QPushButton {{
        background-color: {PANEL_2};
        border: 1px solid {STROKE};
        border-radius: 8px;
        padding: 8px 16px;
        font-size: 13px;
        font-weight: 600;
        color: {TEXT};
    }}
    QPushButton:hover {{
        border-color: {NEON_SOFT};
        background-color: {PANEL};
    }}
    QPushButton:pressed {{
        background-color: {BLUE_DARK};
    }}
    QPushButton:disabled {{
        color: {DIM};
        border-color: {STROKE};
        background-color: {PANEL};
    }}
    QPushButton#Primary {{
        background-color: {NEON};
        color: #04121a;
        border: 1px solid {NEON};
        font-weight: 700;
    }}
    QPushButton#Primary:hover {{
        background-color: {NEON_SOFT};
    }}
    QPushButton#Danger {{
        background-color: transparent;
        border: 1px solid {ERR};
        color: {ERR};
    }}
    QPushButton#Danger:hover {{
        background-color: rgba(239,68,68,0.12);
    }}
    QPushButton#Ghost {{
        background: transparent;
        border: 1px solid {STROKE};
    }}

    /* ---- inputs ---- */
    QLineEdit, QPlainTextEdit, QTextEdit {{
        background-color: {PANEL};
        border: 1px solid {STROKE};
        border-radius: 8px;
        padding: 8px 12px;
        font-size: 13px;
        color: {TEXT};
        selection-background-color: {BLUE};
    }}
    QLineEdit:focus, QPlainTextEdit:focus, QTextEdit:focus {{
        border: 1px solid {NEON};
    }}
    QComboBox {{
        background-color: {PANEL};
        border: 1px solid {STROKE};
        border-radius: 8px;
        padding: 6px 10px;
        font-size: 13px;
    }}
    QComboBox QAbstractItemView {{
        background-color: {PANEL_2};
        border: 1px solid {STROKE};
        selection-background-color: {BLUE};
        color: {TEXT};
    }}

    /* ---- progress bar ---- */
    QProgressBar {{
        background-color: {PANEL_2};
        border: 1px solid {STROKE};
        border-radius: 6px;
        height: 8px;
        text-align: center;
        font-size: 10px;
        color: transparent;
    }}
    QProgressBar::chunk {{
        background-color: qlineargradient(x1:0,y1:0,x2:1,y2:0,
            stop:0 {BLUE}, stop:1 {NEON});
        border-radius: 6px;
    }}

    /* ---- scrollbars ---- */
    QScrollBar:vertical {{
        background: transparent; width: 10px; margin: 2px;
    }}
    QScrollBar::handle:vertical {{
        background: {STROKE}; border-radius: 5px; min-height: 30px;
    }}
    QScrollBar::handle:vertical:hover {{
        background: {BLUE};
    }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0px;
    }}
    QScrollBar:horizontal {{
        background: transparent; height: 10px; margin: 2px;
    }}
    QScrollBar::handle:horizontal {{
        background: {STROKE}; border-radius: 5px; min-width: 30px;
    }}
    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
        width: 0px;
    }}

    /* ---- tabs ---- */
    QTabWidget::pane {{
        border: 1px solid {STROKE};
        border-radius: 10px;
        background: {GLASS};
    }}
    QTabBar::tab {{
        background: transparent; color: {MUTED};
        padding: 8px 18px; font-size: 13px;
        border-bottom: 2px solid transparent;
    }}
    QTabBar::tab:selected {{
        color: {NEON};
        border-bottom: 2px solid {NEON};
        font-weight: 700;
    }}

    /* ---- tables / lists ---- */
    QTableWidget, QListWidget, QTreeWidget {{
        background-color: {GLASS};
        border: 1px solid {STROKE};
        border-radius: 10px;
        gridline-color: {STROKE};
        font-size: 13px;
    }}
    QHeaderView::section {{
        background-color: {PANEL_2};
        border: none;
        border-bottom: 1px solid {STROKE};
        padding: 8px;
        font-weight: 700;
        color: {MUTED};
    }}
    QTableWidget::item:selected, QListWidget::item:selected {{
        background-color: rgba(0,217,255,0.15);
        color: {NEON};
    }}

    /* ---- toast / dialog ---- */
    QFrame#Toast {{
        background-color: rgba(13,18,26,0.95);
        border: 1px solid {NEON};
        border-radius: 10px;
    }}
    QLabel#ToastText {{ font-size: 13px; color: {TEXT}; }}
    QToolTip {{
        background-color: {PANEL_2};
        color: {TEXT};
        border: 1px solid {NEON};
        padding: 6px;
        border-radius: 6px;
    }}
    """


STYLESHEET = _app_stylesheet()


def status_color(status: str) -> str:
    """Map a status keyword to a colour token."""
    return {
        "ok": OK,
        "installed": OK,
        "running": NEON,
        "warn": WARN,
        "broken": ERR,
        "failed": ERR,
        "updatable": WARN,
    }.get(status.lower(), MUTED)

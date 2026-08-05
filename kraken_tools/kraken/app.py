"""
Application bootstrap: build the QApplication, apply the theme and open the
main window.
"""

from __future__ import annotations

import sys

from PySide6.QtWidgets import QApplication

from kraken.core.logger import get_logger
from kraken.ui.theme import STYLESHEET

log = get_logger("app")


def create_app(argv: list[str] | None = None) -> QApplication:
    """Create and configure the QApplication (with the neon theme)."""
    app = QApplication.instance() or QApplication(argv or sys.argv)
    app.setApplicationName("Kraken Tools")
    app.setOrganizationName("Kraken")
    app.setStyleSheet(STYLESHEET)
    return app


def launch() -> int:
    """Create the app, show the main window and run the event loop."""
    from kraken.config import ensure_dirs, banner
    ensure_dirs()

    from kraken.core.distro import detect_distribution
    from kraken.core.pluginhub import build_registry
    from kraken.core.database import DB
    from kraken.ui.mainwindow import MainWindow

    # Init model layer.
    distro = detect_distribution()
    build_registry()
    DB.add_activity("INFO", f"Started Kraken Tools on {distro.display_name}")

    app = create_app()
    win = MainWindow()
    win.show()
    log.info("Main window shown. %s detected.", distro.package_manager.upper())
    return app.exec()

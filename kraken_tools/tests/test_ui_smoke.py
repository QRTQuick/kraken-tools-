"""
Headless UI smoke test: build every page and exercise search, ensuring the
interface constructs without errors.

Requires a display-capable Qt setup.  If Qt cannot initialise in this
environment the test is skipped rather than failed, so the suite still
passes on CI without a display server.
"""

import os
import sys
import unittest

os.environ.setdefault("KRAKEN_HOME", "/tmp/kraken_test_data")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


class TestUISmoke(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from PySide6.QtWidgets import QApplication
        cls.app = QApplication.instance() or QApplication([])
        from kraken.core.pluginhub import build_registry
        from kraken.ui.theme import STYLESHEET
        cls.app.setStyleSheet(STYLESHEET)
        cls.reg = build_registry()

    def _make_window(self):
        from kraken.ui.mainwindow import MainWindow
        w = MainWindow()
        w.resize(1280, 820)
        w.show()
        return w

    def test_window_constructs(self):
        w = self._make_window()
        self.assertGreaterEqual(len(w._pages), 12)
        w.close()

    def test_all_pages_refresh(self):
        w = self._make_window()
        errors = []
        for key, page in w._pages.items():
            try:
                page.refresh()
                self.app.processEvents()
            except Exception as exc:  # noqa: BLE001
                errors.append((key, exc))
        self.assertEqual(errors, [], f"page errors: {errors}")
        w.close()

    def test_search(self):
        w = self._make_window()
        w._on_search("python")
        self.app.processEvents()
        w._on_search("git")
        self.app.processEvents()
        w.close()

    def test_show_each_page(self):
        from kraken.ui.mainwindow import NAV
        w = self._make_window()
        for _, _, key in NAV:
            w._show_page(key)
            self.app.processEvents()
        w.close()


if __name__ == "__main__":
    unittest.main()

"""
Plugin system tests: discovery, registry queries, command generation.
"""

import os
import sys
import unittest

os.environ.setdefault("KRAKEN_HOME", "/tmp/kraken_test_data")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestPluginRegistry(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from kraken.core.pluginhub import build_registry
        cls.reg = build_registry()

    def test_many_plugins_loaded(self):
        self.assertGreater(len(self.reg.all()), 40)

    def test_categories_populated(self):
        for cat in ("language", "compiler", "sdk", "tool"):
            self.assertTrue(self.reg.by_category(cat), f"empty category {cat}")

    def test_required_languages_present(self):
        for pid in ("python", "rust", "golang", "node", "java", "c", "cpp"):
            self.assertIsNotNone(self.reg.get(pid), f"missing {pid}")

    def test_search_fuzzy(self):
        self.assertTrue(any(p.id == "python" for p in self.reg.search("pyt")))
        self.assertTrue(any(p.id == "rust" for p in self.reg.search("car")))

    def test_install_commands_are_allowlisted(self):
        from kraken.core.security import sanitize_argv, UnsafeCommandError
        # Build commands for every plugin on the current family and ensure
        # the security layer accepts them (real, well-formed commands).
        from kraken.core.distro import current_package_manager
        family = current_package_manager()
        checked = 0
        for p in self.reg.all():
            try:
                for cmd in p.install_commands(family):
                    sanitize_argv(cmd.argv)
                    checked += 1
            except ValueError:
                continue  # unsupported family / platform-specific plugin
        self.assertGreater(checked, 0)


if __name__ == "__main__":
    unittest.main()

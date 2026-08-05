"""
Template tests: registry and real scaffolding.
"""

import os
import sys
import tempfile
import unittest

os.environ.setdefault("KRAKEN_HOME", "/tmp/kraken_test_data")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestTemplates(unittest.TestCase):
    def test_templates_registered(self):
        from kraken.templates import all_templates
        ids = [t.id for t in all_templates()]
        for expected in ("python", "rust", "node", "java", "c", "cpp", "qt", "gtk"):
            self.assertIn(expected, ids)

    def test_search(self):
        from kraken.templates import search_templates
        self.assertTrue(search_templates("python"))
        self.assertFalse(search_templates("zzz-nothing"))

    def test_scaffold_writes_files(self):
        from kraken.templates import all_templates
        with tempfile.TemporaryDirectory() as d:
            for t in all_templates():
                target = os.path.join(d, t.id)
                created = t.scaffold(target)
                self.assertGreater(len(created), 0)
                for path in created:
                    self.assertTrue(os.path.isfile(path))


if __name__ == "__main__":
    unittest.main()

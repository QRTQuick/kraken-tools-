"""
Installer engine tests: command building, verification, version parsing.
"""

import os
import sys
import unittest

os.environ.setdefault("KRAKEN_HOME", "/tmp/kraken_test_data")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestParseVersion(unittest.TestCase):
    def test_python_version(self):
        from kraken.core.installer import parse_version
        self.assertEqual(parse_version("Python 3.11.4\n"), "3.11.4")

    def test_node_version(self):
        from kraken.core.installer import parse_version
        self.assertEqual(parse_version("v20.11.0\n"), "20.11.0")

    def test_empty(self):
        from kraken.core.installer import parse_version
        self.assertEqual(parse_version(""), "")


class TestVerifyEngine(unittest.TestCase):
    def test_verify_existing_command(self):
        # `python3 --version` should be verifiable on this host.
        from kraken.core.installer import InstallerEngine
        from kraken.plugins.python import PythonPlugin
        engine = InstallerEngine()
        installed, version = engine.verify(PythonPlugin())
        self.assertTrue(installed)
        self.assertTrue(version)


class TestCommandSanity(unittest.TestCase):
    def test_rust_uses_rustup_not_repo(self):
        from kraken.plugins.rust import RustPlugin
        cmds = RustPlugin().install_commands("apt")
        rendered = " ".join(c.render() for c in cmds)
        self.assertIn("rustup", rendered)

    def test_go_uses_official_tarball(self):
        from kraken.plugins.golang import GoPlugin
        cmds = GoPlugin().install_commands("apt")
        rendered = " ".join(c.render() for c in cmds)
        self.assertIn("go.dev/dl", rendered)


if __name__ == "__main__":
    unittest.main()

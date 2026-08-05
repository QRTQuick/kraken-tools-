"""
Core model tests: distribution detection, package manager, database,
security policy and health.
"""

import os
import sys
import unittest

os.environ.setdefault("KRAKEN_HOME", "/tmp/kraken_test_data")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestSecurityPolicy(unittest.TestCase):
    def test_allowlist_accepts_safe(self):
        from kraken.core.security import sanitize_argv
        self.assertEqual(sanitize_argv(["apt-get", "install", "-y", "git"]),
                         ["apt-get", "install", "-y", "git"])

    def test_allowlist_blocks_unknown(self):
        from kraken.core.security import sanitize_argv, UnsafeCommandError
        with self.assertRaises(UnsafeCommandError):
            sanitize_argv(["evil_binary", "--rm", "-rf", "/"])

    def test_empty_command_blocked(self):
        from kraken.core.security import sanitize_argv, UnsafeCommandError
        with self.assertRaises(UnsafeCommandError):
            sanitize_argv([])


class TestPackageManager(unittest.TestCase):
    def test_managers_exist(self):
        from kraken.core.pkgmanager import get_manager
        for name in ("apt", "dnf", "pacman", "zypper"):
            m = get_manager(name)
            self.assertEqual(m.name, name)

    def test_apt_install_command(self):
        from kraken.core.pkgmanager import get_manager
        cmd = get_manager("apt").install_cmd(["git"])
        self.assertIn("apt-get", cmd.argv)
        self.assertIn("git", cmd.argv)


class TestDatabase(unittest.TestCase):
    def test_settings_roundtrip(self):
        from kraken.core.database import Database
        import tempfile
        with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
            db = Database(path=os.path.join(tempfile.gettempdir(), "k_test.db"))
            db.set_setting("theme", "dark")
            self.assertEqual(db.get_setting("theme"), "dark")
            self.assertIsNone(db.get_setting("missing"))
            db.close()


class TestHealth(unittest.TestCase):
    def test_human_bytes(self):
        from kraken.core.health import human_bytes
        self.assertIn("GB", human_bytes(5 * 1024 ** 3))


if __name__ == "__main__":
    unittest.main()

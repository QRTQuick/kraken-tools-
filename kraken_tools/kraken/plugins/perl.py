"""Perl language plugin."""

from kraken.plugins.base import ToolPlugin, register


class PerlPlugin(ToolPlugin):
    id = "perl"
    name = "Perl"
    description = "High-level general-purpose scripting language."
    category = "language"
    homepage = "https://www.perl.org"
    tags = ["perl", "scripting", "cpan"]
    icon_name = "perl"
    packages = {
        "apt": ["perl"],
        "dnf": ["perl"],
        "pacman": ["perl"],
        "zypper": ["perl"],
    }
    check = (["perl"], "-v")


register(PerlPlugin())

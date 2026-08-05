"""Ruby language plugin."""

from kraken.plugins.base import ToolPlugin, register


class RubyPlugin(ToolPlugin):
    id = "ruby"
    name = "Ruby"
    description = "Elegant, readable object-oriented scripting language."
    category = "language"
    homepage = "https://www.ruby-lang.org"
    tags = ["ruby", "rails", "scripting", "gem"]
    icon_name = "ruby"
    packages = {
        "apt": ["ruby-full", "ruby-dev"],
        "dnf": ["ruby", "ruby-devel"],
        "pacman": ["ruby"],
        "zypper": ["ruby"],
    }
    check = (["ruby"], "--version")


register(RubyPlugin())

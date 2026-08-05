"""
Example user plugin — demonstrates how to add a brand-new tool to Kraken
without touching the core application.

Copy this file into your user plugin directory and restart Kraken:

    ~/.local/share/kraken/plugins/

The directory is scanned automatically at startup (see
``kraken/core/pluginhub.py``).
"""

from kraken.plugins.base import ToolPlugin, register


class ExampleCliPlugin(ToolPlugin):
    id = "example-cli"
    name = "Example CLI"
    description = "A demonstration tool installed via native packages."
    category = "tool"
    homepage = "https://example.com"
    tags = ["example", "demo", "cli"]
    icon_name = "rocket"

    # Native package names per package-manager family.
    packages = {
        "apt": ["tree"],
        "dnf": ["tree"],
        "pacman": ["tree"],
        "zypper": ["tree"],
    }
    # Command used to detect/verify the install.
    check = (["tree"], "--version")


register(ExampleCliPlugin())

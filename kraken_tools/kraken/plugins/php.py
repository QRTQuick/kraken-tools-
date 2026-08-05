"""PHP language plugin."""

from kraken.plugins.base import ToolPlugin, register


class PHPPlugin(ToolPlugin):
    id = "php"
    name = "PHP"
    description = "Widely-used scripting language for web development."
    category = "language"
    homepage = "https://www.php.net"
    tags = ["php", "web", "scripting", "composer"]
    icon_name = "php"
    packages = {
        "apt": ["php-cli", "php-common"],
        "dnf": ["php-cli"],
        "pacman": ["php"],
        "zypper": ["php8"],
    }
    check = (["php"], "--version")


register(PHPPlugin())

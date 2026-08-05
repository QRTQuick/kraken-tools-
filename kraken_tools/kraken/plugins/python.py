"""Python language plugin."""

from kraken.plugins.base import ToolPlugin, register
from kraken.plugins.steps import ensure_path_command


class PythonPlugin(ToolPlugin):
    id = "python"
    name = "Python"
    description = "High-level, general-purpose programming language with a huge ecosystem."
    category = "language"
    homepage = "https://www.python.org"
    tags = ["python", "interpreter", "pip", "py3"]
    icon_name = "python"
    packages = {
        "apt": ["python3", "python3-pip", "python3-venv", "python3-dev"],
        "dnf": ["python3", "python3-pip", "python3-devel"],
        "pacman": ["python", "python-pip", "python-virtualenv"],
        "zypper": ["python3", "python3-pip", "python3-devel"],
    }
    check = (["python3"], "--version")

    def install_commands(self, family):
        cmds = super().install_commands(family)
        # Keep pip and venv consistent after the distro install.
        cmds.append(ensure_path_command(str(self.home_bin())))
        return cmds

    @staticmethod
    def home_bin():
        import pathlib
        return pathlib.Path.home() / ".local" / "bin"


register(PythonPlugin())

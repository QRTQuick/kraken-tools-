"""Go language plugin (official binary distribution)."""

from kraken.config import CACHE_DIR
from kraken.core.runner import Command
from kraken.plugins.base import ToolPlugin, register
from kraken.plugins.steps import download, ensure_path_command
from kraken.plugins.util import go_arch

_GO_VERSION = "1.23.4"


class GoPlugin(ToolPlugin):
    id = "golang"
    name = "Go"
    description = "Statically-typed, compiled language with excellent concurrency support."
    category = "language"
    homepage = "https://go.dev"
    tags = ["go", "golang", "compiled"]
    icon_name = "go"
    packages = {}
    check = (["go"], "version")

    def install_commands(self, family):
        tarball = CACHE_DIR / f"go{_GO_VERSION}.linux-{go_arch()}.tar.gz"
        url = f"https://go.dev/dl/go{_GO_VERSION}.linux-{go_arch()}.tar.gz"
        return [
            download(url, tarball),
            Command(["rm", "-rf", "/usr/local/go"], label="Clear old Go",
                    elevate=True),
            Command(["tar", "-C", "/usr/local", "-xzf", str(tarball)],
                    label="Extract Go", elevate=True),
            ensure_path_command("/usr/local/go/bin"),
        ]


register(GoPlugin())

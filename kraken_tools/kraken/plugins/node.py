"""Node.js language plugin (official binary distribution)."""

from kraken.config import CACHE_DIR
from kraken.core.runner import Command
from kraken.plugins.base import ToolPlugin, register
from kraken.plugins.steps import download, ensure_path_command
from kraken.plugins.util import go_arch

_NODE_VERSION = "v22.14.0"


class NodePlugin(ToolPlugin):
    id = "node"
    name = "Node.js"
    description = "JavaScript runtime built on Chrome's V8 engine, with npm ecosystem."
    category = "language"
    homepage = "https://nodejs.org"
    tags = ["node", "javascript", "npm", "js"]
    icon_name = "node"
    packages = {}
    check = (["node"], "--version")

    def install_commands(self, family):
        arch = "arm64" if go_arch() == "arm64" else "x64"
        tarball = CACHE_DIR / f"node-{_NODE_VERSION}-linux-{arch}.tar.xz"
        url = (f"https://nodejs.org/dist/{_NODE_VERSION}/"
               f"node-{_NODE_VERSION}-linux-{arch}.tar.xz")
        bin_dir = f"/usr/local/nodejs/bin"
        return [
            download(url, tarball),
            Command(["mkdir", "-p", "/usr/local/nodejs"], label="Prepare /usr/local/nodejs",
                    elevate=True),
            Command(["tar", "-C", "/usr/local/nodejs", "--strip-components=1",
                     "-xJf", str(tarball)],
                    label="Extract Node.js", elevate=True),
            ensure_path_command(bin_dir),
        ]


register(NodePlugin())

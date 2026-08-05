"""Zig language plugin (official binary distribution)."""

from kraken.config import CACHE_DIR
from kraken.core.runner import Command
from kraken.plugins.base import ToolPlugin, register
from kraken.plugins.steps import download, ensure_path_command
from kraken.plugins.util import go_arch

_ZIG_VERSION = "0.13.0"


class ZigPlugin(ToolPlugin):
    id = "zig"
    name = "Zig"
    description = "Modern systems language with an excellent built-in compiler & toolchain."
    category = "language"
    homepage = "https://ziglang.org"
    tags = ["zig", "systems", "compiled"]
    icon_name = "zig"
    packages = {}
    check = (["zig"], "version")

    def install_commands(self, family):
        arch = "aarch64" if go_arch() == "arm64" else "x86_64"
        tarball = CACHE_DIR / f"zig-linux-{arch}-{_ZIG_VERSION}.tar.xz"
        url = f"https://ziglang.org/download/{_ZIG_VERSION}/zig-linux-{arch}-{_ZIG_VERSION}.tar.xz"
        bin_dir = "/usr/local/zig/bin"
        return [
            download(url, tarball),
            Command(["mkdir", "-p", "/usr/local/zig"], label="Prepare /usr/local/zig",
                    elevate=True),
            Command(["tar", "-C", "/usr/local/zig", "--strip-components=1",
                     "-xJf", str(tarball)], label="Extract Zig", elevate=True),
            ensure_path_command(bin_dir),
        ]


register(ZigPlugin())

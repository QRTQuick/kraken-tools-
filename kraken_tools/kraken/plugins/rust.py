"""Rust language plugin (installs via the official rustup toolchain)."""

from pathlib import Path

from kraken.config import CACHE_DIR
from kraken.core.runner import Command
from kraken.plugins.base import ToolPlugin, register
from kraken.plugins.steps import download, ensure_path_command


class RustPlugin(ToolPlugin):
    id = "rust"
    name = "Rust"
    description = "Memory-safe systems programming language with the Cargo build system."
    category = "language"
    homepage = "https://www.rust-lang.org"
    tags = ["rust", "cargo", "rustup", "systems"]
    icon_name = "rust"
    packages = {}  # Rust is installed through rustup, not the distro repo.
    check = (["cargo"], "--version")
    requires_privilege = False

    def install_commands(self, family):
        home = Path.home()
        cargo_bin = home / ".cargo" / "bin"
        rustup_sh = CACHE_DIR / "rustup-init.sh"
        return [
            download("https://sh.rustup.rs", rustup_sh, "Download rustup-init"),
            Command(["bash", str(rustup_sh), "-y", "--no-modify-path"],
                    label="Run rustup-init", elevate=False),
            ensure_path_command(str(cargo_bin)),
        ]


register(RustPlugin())

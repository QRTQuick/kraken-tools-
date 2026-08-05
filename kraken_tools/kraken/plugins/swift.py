"""Swift language plugin (where officially supported).

Swift has official Linux toolchains only for Ubuntu and Fedora, on
x86_64/arm64.  This plugin downloads the matching toolchain from swift.org.
On unsupported distributions it raises a clear, honest error instead of
pretending to succeed.
"""

from __future__ import annotations

from kraken.config import CACHE_DIR
from kraken.core.logger import get_logger
from kraken.core.runner import Command
from kraken.plugins.base import ToolPlugin, register
from kraken.plugins.steps import download, ensure_path_command
from kraken.plugins.util import go_arch

log = get_logger("plugins.swift")

_SWIFT_RELEASE = "swift-5.10-RELEASE"

# distro-id:version  ->  swift.org toolchain directory + archive name.
_SUPPORTED = {
    "ubuntu": {
        "22.04": ("ubuntu2204", f"{_SWIFT_RELEASE}-ubuntu22.04.tar.gz"),
        "24.04": ("ubuntu2404", f"{_SWIFT_RELEASE}-ubuntu24.04.tar.gz"),
    },
    "fedora": {
        "39": ("fedora39", f"{_SWIFT_RELEASE}-fedora39.tar.gz"),
    },
}


class SwiftPlugin(ToolPlugin):
    id = "swift"
    name = "Swift"
    description = "Safe, fast language by Apple with native Linux support (Ubuntu/Fedora)."
    category = "language"
    homepage = "https://www.swift.org"
    tags = ["swift", "apple", "ios"]
    icon_name = "swift"
    packages = {}
    check = (["swift"], "--version")
    requires_privilege = False

    def install_commands(self, family):
        from kraken.core.distro import detect_distribution

        dist = detect_distribution()
        if go_arch() != "amd64":
            raise ValueError("Swift is currently only available for x86_64 on Linux.")

        platform_map = _SUPPORTED.get(dist.id, {})
        if not platform_map or dist.version_id not in platform_map:
            raise ValueError(
                f"Swift is not officially supported on {dist.display_name} "
                f"{dist.version_id}. Supported: Ubuntu 22.04/24.04, Fedora 39."
            )

        subdir, archive = platform_map[dist.version_id]
        url = (f"https://download.swift.org/{_SWIFT_RELEASE}/{subdir}/"
               f"{_SWIFT_RELEASE}/{archive}")
        tarball = CACHE_DIR / archive
        bin_dir = "/usr/local/swift/usr/bin"
        return [
            download(url, tarball),
            Command(["mkdir", "-p", "/usr/local/swift"], label="Prepare /usr/local/swift",
                    elevate=True),
            Command(["tar", "-C", "/usr/local/swift", "--strip-components=1",
                     "-xzf", str(tarball)], label="Extract Swift", elevate=True),
            ensure_path_command(bin_dir),
        ]


register(SwiftPlugin())

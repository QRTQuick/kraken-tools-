"""Kotlin language plugin (official compiler from GitHub releases)."""

from kraken.config import CACHE_DIR
from kraken.core.runner import Command
from kraken.plugins.base import ToolPlugin, register
from kraken.plugins.steps import download, ensure_path_command

_KOTLIN_VERSION = "2.1.0"


class KotlinPlugin(ToolPlugin):
    id = "kotlin"
    name = "Kotlin"
    description = "Modern JVM language, official for Android and multiplatform development."
    category = "language"
    homepage = "https://kotlinlang.org"
    tags = ["kotlin", "jvm", "android"]
    icon_name = "kotlin"
    packages = {}
    check = (["kotlinc"], "-version")

    def install_commands(self, family):
        zipfile = CACHE_DIR / "kotlin-compiler.zip"
        url = (f"https://github.com/JetBrains/kotlin/releases/download/"
               f"v{_KOTLIN_VERSION}/kotlin-compiler-{_KOTLIN_VERSION}.zip")
        bin_dir = "/usr/local/kotlinc/bin"
        return [
            download(url, zipfile),
            Command(["unzip", "-q", str(zipfile), "-d", "/usr/local"],
                    label="Extract Kotlin compiler", elevate=True),
            ensure_path_command(bin_dir),
        ]


register(KotlinPlugin())

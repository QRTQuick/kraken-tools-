"""
SDK / build-tool & language-package-manager plugins: Cargo, npm, pnpm,
Yarn, Maven, Gradle, pip, Poetry, uv and Composer.
"""

from kraken.core.runner import Command
from kraken.plugins.base import ToolPlugin, register


class CargoPlugin(ToolPlugin):
    id = "cargo"
    name = "Cargo"
    description = "Rust's package manager and build system."
    category = "sdk"
    homepage = "https://doc.rust-lang.org/cargo/"
    tags = ["rust", "package-manager", "cargo"]
    icon_name = "cargo"
    packages = {
        "apt": ["cargo"],
        "dnf": ["cargo"],
        "pacman": ["rust"],
        "zypper": ["cargo"],
    }
    check = (["cargo"], "--version")


class NpmPlugin(ToolPlugin):
    id = "npm"
    name = "npm"
    description = "Node.js package manager and registry client."
    category = "sdk"
    homepage = "https://www.npmjs.com"
    tags = ["node", "package-manager", "npm", "js"]
    icon_name = "npm"
    packages = {
        "apt": ["npm"],
        "dnf": ["npm"],
        "pacman": ["npm"],
        "zypper": ["nodejs20"],
    }
    check = (["npm"], "--version")


class PnpmPlugin(ToolPlugin):
    id = "pnpm"
    name = "pnpm"
    description = "Fast, disk-space-efficient Node.js package manager."
    category = "sdk"
    homepage = "https://pnpm.io"
    tags = ["node", "package-manager", "pnpm"]
    icon_name = "pnpm"
    packages = {}
    post_install = [Command(["npm", "install", "-g", "pnpm"], label="Install pnpm (npm -g)")]
    check = (["pnpm"], "--version")


class YarnPlugin(ToolPlugin):
    id = "yarn"
    name = "Yarn"
    description = "Classic JavaScript package manager by Meta."
    category = "sdk"
    homepage = "https://yarnpkg.com"
    tags = ["node", "package-manager", "yarn", "js"]
    icon_name = "yarn"
    packages = {}
    post_install = [Command(["npm", "install", "-g", "yarn"], label="Install Yarn (npm -g)")]
    check = (["yarn"], "--version")


class MavenPlugin(ToolPlugin):
    id = "maven"
    name = "Maven"
    description = "Build automation and dependency management for Java."
    category = "sdk"
    homepage = "https://maven.apache.org"
    tags = ["java", "build", "maven"]
    icon_name = "maven"
    packages = {
        "apt": ["maven"],
        "dnf": ["maven"],
        "pacman": ["maven"],
        "zypper": ["maven"],
    }
    check = (["mvn"], "--version")


class GradlePlugin(ToolPlugin):
    id = "gradle"
    name = "Gradle"
    description = "Modern build automation tool for JVM and native projects."
    category = "sdk"
    homepage = "https://gradle.org"
    tags = ["java", "build", "gradle", "kotlin"]
    icon_name = "gradle"
    packages = {
        "apt": ["gradle"],
        "dnf": ["gradle"],
        "pacman": ["gradle"],
        "zypper": ["gradle"],
    }
    check = (["gradle"], "--version")


class PipPlugin(ToolPlugin):
    id = "pip"
    name = "pip"
    description = "Python's package installer."
    category = "sdk"
    homepage = "https://pip.pypa.io"
    tags = ["python", "package-manager", "pip"]
    icon_name = "pip"
    packages = {
        "apt": ["python3-pip"],
        "dnf": ["python3-pip"],
        "pacman": ["python-pip"],
        "zypper": ["python3-pip"],
    }
    check = (["pip3"], "--version")


class PoetryPlugin(ToolPlugin):
    id = "poetry"
    name = "Poetry"
    description = "Python dependency management and packaging made simple."
    category = "sdk"
    homepage = "https://python-poetry.org"
    tags = ["python", "package-manager", "poetry"]
    icon_name = "poetry"
    packages = {}
    post_install = [Command(["python3", "-m", "pip", "install", "--user", "poetry"],
                            label="Install Poetry (pip --user)")]
    check = (["poetry"], "--version")


class UvPlugin(ToolPlugin):
    id = "uv"
    name = "uv"
    description = "Blazing-fast Python package and project manager."
    category = "sdk"
    homepage = "https://docs.astral.sh/uv/"
    tags = ["python", "package-manager", "uv"]
    icon_name = "uv"
    packages = {}
    post_install = [Command(["python3", "-m", "pip", "install", "--user", "uv"],
                            label="Install uv (pip --user)")]
    check = (["uv"], "--version")


class ComposerPlugin(ToolPlugin):
    id = "composer"
    name = "Composer"
    description = "PHP's dependency manager."
    category = "sdk"
    homepage = "https://getcomposer.org"
    tags = ["php", "package-manager", "composer"]
    icon_name = "composer"
    packages = {
        "apt": ["composer"],
        "dnf": ["composer"],
        "pacman": ["composer"],
        "zypper": ["composer"],
    }
    check = (["composer"], "--version")


for _p in (CargoPlugin, NpmPlugin, PnpmPlugin, YarnPlugin, MavenPlugin,
           GradlePlugin, PipPlugin, PoetryPlugin, UvPlugin, ComposerPlugin):
    register(_p())

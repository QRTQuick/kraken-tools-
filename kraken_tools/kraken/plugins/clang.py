"""C / C++ language plugins (GCC toolchain + Clang alternative)."""

from kraken.plugins.base import ToolPlugin, register


class CPlugin(ToolPlugin):
    id = "c"
    name = "C"
    description = "Low-level compiled language, foundational to most software."
    category = "language"
    homepage = "https://en.cppreference.com/w/c"
    tags = ["c", "gcc", "compiled"]
    icon_name = "c"
    packages = {
        "apt": ["gcc", "libc6-dev", "make"],
        "dnf": ["gcc", "glibc-devel", "make"],
        "pacman": ["gcc", "glibc", "make"],
        "zypper": ["gcc", "make"],
    }
    check = (["gcc"], "--version")


class CppPlugin(ToolPlugin):
    id = "cpp"
    name = "C++"
    description = "General-purpose compiled language with object-oriented features."
    category = "language"
    homepage = "https://en.cppreference.com/w/cpp"
    tags = ["c++", "cpp", "g++", "compiled"]
    icon_name = "cpp"
    packages = {
        "apt": ["g++", "libstdc++-dev", "make"],
        "dnf": ["gcc-c++", "make"],
        "pacman": ["gcc", "make"],
        "zypper": ["gcc-c++", "make"],
    }
    check = (["g++"], "--version")


register(CPlugin())
register(CppPlugin())

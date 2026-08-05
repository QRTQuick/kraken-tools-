"""
Compiler and build-tool plugins: GCC, Clang, LLVM, GDB, Make, CMake, Meson,
Ninja, NASM and YASM.
"""

from kraken.plugins.base import ToolPlugin, register


class GCCPlugin(ToolPlugin):
    id = "gcc"
    name = "GCC"
    description = "GNU Compiler Collection — the standard C/C++ compiler suite."
    category = "compiler"
    homepage = "https://gcc.gnu.org"
    tags = ["compiler", "c", "c++", "gcc"]
    icon_name = "gcc"
    packages = {
        "apt": ["gcc", "g++", "build-essential"],
        "dnf": ["gcc", "gcc-c++", "make"],
        "pacman": ["gcc"],
        "zypper": ["gcc", "gcc-c++", "make"],
    }
    check = (["gcc"], "--version")


class ClangPlugin(ToolPlugin):
    id = "clang"
    name = "Clang"
    description = "Modern LLVM-based C/C++ compiler frontend."
    category = "compiler"
    homepage = "https://clang.llvm.org"
    tags = ["compiler", "llvm", "clang"]
    icon_name = "clang"
    packages = {
        "apt": ["clang", "clang-tools"],
        "dnf": ["clang"],
        "pacman": ["clang"],
        "zypper": ["clang"],
    }
    check = (["clang"], "--version")


class LLVMPlugin(ToolPlugin):
    id = "llvm"
    name = "LLVM"
    description = "Collection of modular compiler and toolchain technologies."
    category = "compiler"
    homepage = "https://llvm.org"
    tags = ["llvm", "compiler", "toolchain"]
    icon_name = "llvm"
    packages = {
        "apt": ["llvm"],
        "dnf": ["llvm"],
        "pacman": ["llvm"],
        "zypper": ["llvm"],
    }
    check = (["llvm-config"], "--version")


class GDBPlugin(ToolPlugin):
    id = "gdb"
    name = "GDB"
    description = "GNU Debugger — the classic command-line debugging tool."
    category = "compiler"
    homepage = "https://www.sourceware.org/gdb/"
    tags = ["debugger", "gdb", "tools"]
    icon_name = "gdb"
    packages = {
        "apt": ["gdb"],
        "dnf": ["gdb"],
        "pacman": ["gdb"],
        "zypper": ["gdb"],
    }
    check = (["gdb"], "--version")


class MakePlugin(ToolPlugin):
    id = "make"
    name = "Make"
    description = "GNU Make — the ubiquitous build automation tool."
    category = "compiler"
    homepage = "https://www.gnu.org/software/make/"
    tags = ["build", "make", "automation"]
    icon_name = "make"
    packages = {
        "apt": ["make"],
        "dnf": ["make"],
        "pacman": ["make"],
        "zypper": ["make"],
    }
    check = (["make"], "--version")


class CMakePlugin(ToolPlugin):
    id = "cmake"
    name = "CMake"
    description = "Cross-platform build system generator."
    category = "compiler"
    homepage = "https://cmake.org"
    tags = ["build", "cmake", "meta"]
    icon_name = "cmake"
    packages = {
        "apt": ["cmake", "ninja-build"],
        "dnf": ["cmake", "ninja-build"],
        "pacman": ["cmake", "ninja"],
        "zypper": ["cmake", "ninja"],
    }
    check = (["cmake"], "--version")


class MesonPlugin(ToolPlugin):
    id = "meson"
    name = "Meson"
    description = "Fast, user-friendly build system written in Python."
    category = "compiler"
    homepage = "https://mesonbuild.com"
    tags = ["build", "meson"]
    icon_name = "meson"
    packages = {
        "apt": ["meson"],
        "dnf": ["meson"],
        "pacman": ["meson"],
        "zypper": ["meson"],
    }
    check = (["meson"], "--version")


class NinjaPlugin(ToolPlugin):
    id = "ninja"
    name = "Ninja"
    description = "Tiny build system focused on speed."
    category = "compiler"
    homepage = "https://ninja-build.org"
    tags = ["build", "ninja"]
    icon_name = "ninja"
    packages = {
        "apt": ["ninja-build"],
        "dnf": ["ninja-build"],
        "pacman": ["ninja"],
        "zypper": ["ninja"],
    }
    check = (["ninja"], "--version")


class NasmPlugin(ToolPlugin):
    id = "nasm"
    name = "NASM"
    description = "Netwide Assembler for x86/x86-64 assembly."
    category = "compiler"
    homepage = "https://www.nasm.us"
    tags = ["asm", "assembly", "nasm"]
    icon_name = "nasm"
    packages = {
        "apt": ["nasm"],
        "dnf": ["nasm"],
        "pacman": ["nasm"],
        "zypper": ["nasm"],
    }
    check = (["nasm"], "-v")


class YasmPlugin(ToolPlugin):
    id = "yasm"
    name = "YASM"
    description = "Rewritten NASM assembler supporting x86 and AMD64."
    category = "compiler"
    homepage = "https://yasm.tortall.net"
    tags = ["asm", "assembly", "yasm"]
    icon_name = "yasm"
    packages = {
        "apt": ["yasm"],
        "dnf": ["yasm"],
        "pacman": ["yasm"],
        "zypper": ["yasm"],
    }
    check = (["yasm"], "--version")


for _p in (GCCPlugin, ClangPlugin, LLVMPlugin, GDBPlugin, MakePlugin,
           CMakePlugin, MesonPlugin, NinjaPlugin, NasmPlugin, YasmPlugin):
    register(_p())

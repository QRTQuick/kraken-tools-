"""Lua language plugin."""

from kraken.plugins.base import ToolPlugin, register


class LuaPlugin(ToolPlugin):
    id = "lua"
    name = "Lua"
    description = "Lightweight, embeddable scripting language popular in games and tooling."
    category = "language"
    homepage = "https://www.lua.org"
    tags = ["lua", "scripting"]
    icon_name = "lua"
    packages = {
        "apt": ["lua5.4"],
        "dnf": ["lua"],
        "pacman": ["lua"],
        "zypper": ["lua54"],
    }
    check = (["lua"], "-v")


register(LuaPlugin())

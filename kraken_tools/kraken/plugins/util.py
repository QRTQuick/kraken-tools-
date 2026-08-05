"""Small utilities shared by plugins."""

from __future__ import annotations

import platform


def go_arch() -> str:
    """Return the Go-style architecture token (amd64/arm64/386)."""
    m = platform.machine().lower()
    if m in ("x86_64", "amd64"):
        return "amd64"
    if m in ("aarch64", "arm64"):
        return "arm64"
    if m in ("i386", "i686", "x86"):
        return "386"
    return m

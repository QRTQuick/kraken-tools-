"""
Icon generation.

Icons are rendered from inline SVG data (so there are no external asset
files to ship) into coloured :class:`QIcon` objects using Qt's SVG renderer.
The included octopus logo is drawn from geometric paths with a neon glow.

``tint`` replaces the default stroke colour; a per-plugin icon can be looked
up with :func:`icon_for`.
"""

from __future__ import annotations

from PySide6.QtCore import Qt, QByteArray
from PySide6.QtGui import QColor, QIcon, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer

from kraken.ui.theme import NEON, TEXT

# --------------------------------------------------------------------------
# The octopus logo.
# --------------------------------------------------------------------------
_OCTOPUS_SVG = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">
  <defs>
    <radialGradient id="g" cx="50%" cy="45%" r="60%">
      <stop offset="0%" stop-color="#7df3ff"/>
      <stop offset="55%" stop-color="#00d9ff"/>
      <stop offset="100%" stop-color="#3b82f6"/>
    </radialGradient>
    <filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
      <feGaussianBlur stdDeviation="2.2" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
  </defs>
  <!-- tentacles -->
  <g fill="none" stroke="url(#g)" stroke-width="4.5" stroke-linecap="round"
     opacity="0.95">
    <path d="M46 58 C40 66 34 70 28 68 C22 66 22 58 26 52"/>
    <path d="M54 58 C60 66 66 70 72 68 C78 66 78 58 74 52"/>
    <path d="M34 56 C26 60 18 62 12 58 C8 55 9 47 15 44"/>
    <path d="M66 56 C74 60 82 62 88 58 C92 55 91 47 85 44"/>
    <path d="M42 62 C36 72 30 78 24 76 C18 74 22 64 30 58"/>
    <path d="M58 62 C64 72 70 78 76 76 C82 74 78 64 70 58"/>
  </g>
  <!-- head -->
  <circle cx="50" cy="44" r="22" fill="url(#g)" filter="url(#glow)"/>
  <!-- eyes -->
  <circle cx="42" cy="42" r="3.2" fill="#04121a"/>
  <circle cx="58" cy="42" r="3.2" fill="#04121a"/>
  <circle cx="43.2" cy="40.8" r="1.1" fill="#7df3ff"/>
  <circle cx="59.2" cy="40.8" r="1.1" fill="#7df3ff"/>
</svg>
"""

# Simple 24x24 geometric glyphs for tools/languages (stroke = current color).
_GLYPHS: dict[str, str] = {
    "terminal": '<path d="M4 6l5 6-5 6M12 18h8"/>',
    "code": '<path d="M9 6l-5 6 5 6M15 6l5 6-5 6"/>',
    "wrench": '<path d="M14.7 6.3a4.5 4.5 0 0 0-5.9 5.9L3 18l3 3 5.8-5.8a4.5 4.5 0 0 0 5.9-5.9l-2.5 2.5-2.8-2.8z"/>',
    "layers": '<path d="M12 3l9 5-9 5-9-5z"/><path d="M3 13l9 5 9-5"/>',
    "cube": '<path d="M12 3l8 4v10l-8 4-8-4V7z"/><path d="M4 7l8 4 8-4M12 11v10"/>',
    "package": '<path d="M12 3l8 4v10l-8 4-8-4V7z"/><path d="M4 7l8 4 8-4"/>',
    "check": '<path d="M5 13l4 4L19 7"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "trash": '<path d="M5 7h14M10 7V5h4v2M7 7l1 13h8l1-13"/>',
    "refresh": '<path d="M20 12a8 8 0 1 1-2.3-5.6M20 4v4h-4"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="M21 21l-4-4"/>',
    "folder": '<path d="M3 7a2 2 0 0 1 2-2h4l2 3h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
    "heart": '<path d="M12 20s-7-4.4-9-9c-1.4-3.3.7-7 4.2-7 2 0 3.3 1 4.8 2.7C13.5 5 14.8 4 16.8 4c3.5 0 5.6 3.7 4.2 7-2 4.6-9 9-9 9z"/>',
    "shield": '<path d="M12 3l7 3v6c0 4-3 7-7 9-4-2-7-5-7-9V6z"/>',
    "book": '<path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2z"/><path d="M4 19a2 2 0 0 0 2 2h13v-16"/>',
    "terminal2": '<path d="M4 7l4 4-4 4M12 15h7"/>',
    "server": '<rect x="4" y="4" width="16" height="6" rx="1"/><rect x="4" y="14" width="16" height="6" rx="1"/><circle cx="7" cy="7" r=".8"/><circle cx="7" cy="17" r=".8"/>',
    "cpu": '<rect x="6" y="6" width="12" height="12" rx="1"/><rect x="10" y="10" width="4" height="4"/><path d="M9 3v3M15 3v3M9 18v3M15 18v3M3 9h3M3 15h3M18 9h3M18 15h3"/>',
    "plug": '<path d="M9 3v6M15 3v6M8 9h8v3a6 6 0 0 1-12 0z"/><path d="M8 21h8"/>',
    "download": '<path d="M12 4v11M8 11l4 4 4-4M5 19h14"/>',
    "gear": '<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M4.2 4.2l2.1 2.1M17.7 17.7l2.1 2.1M2 12h3M19 12h3M4.2 19.8l2.1-2.1M17.7 6.3l2.1-2.1"/>',
    "doc": '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4"/>',
    "bug": '<path d="M8 9l-2 3 2 3M16 9l2 3-2 3M9 5l3-1 3 1"/><path d="M9 12h6M9 15c0 3 1.5 5 3 5s3-2 3-5z"/><path d="M5 8h14M5 16h14"/>',
    "rocket": '<path d="M12 3c3 1.5 5 5 5 9l-2 4-3 2-3-2-2-4c0-4 2-7.5 5-9z"/><path d="M10 14l-5 5M12 12l-2 2"/>',
    "link": '<path d="M10 14a5 5 0 0 0 7 0l2-2a5 5 0 0 0-7-7l-1 1M14 10a5 5 0 0 0-7 0l-2 2a5 5 0 0 0 7 7l1-1"/>',
}

# Fallback for unknown icons.
_DEFAULT_GLYPH = _GLYPHS["terminal"]


def _render_svg(svg: str, size: int) -> QPixmap:
    pm = QPixmap(size, size)
    pm.fill(Qt.transparent)
    renderer = QSvgRenderer(QByteArray(svg.encode("utf-8")))
    painter = QPainter(pm)
    renderer.render(painter)
    painter.end()
    return pm


def octopus_pixmap(size: int = 96) -> QPixmap:
    """Return the neon octopus logo at *size*."""
    return _render_svg(_OCTOPUS_SVG, size)


def octopus_icon(size: int = 96) -> QIcon:
    return QIcon(octopus_pixmap(size))


def glyph_svg(glyph_name: str, color: str = NEON, width: int = 24, height: int = 24) -> str:
    """Wrap a named glyph path into an SVG document with the given colour."""
    path = _GLYPHS.get(glyph_name, _DEFAULT_GLYPH)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" '
        f'width="{width}" height="{height}">'
        f'<g fill="none" stroke="{color}" stroke-width="1.8" '
        f'stroke-linecap="round" stroke-linejoin="round">{path}</g></svg>'
    )


def icon(glyph: str, color: str = NEON, size: int = 20) -> QIcon:
    """Return a coloured glyph icon."""
    return QIcon(_render_svg(glyph_svg(glyph, color), size))


def icon_for(plugin: "object", size: int = 28) -> QIcon:
    """
    Return a suitable icon for a plugin.  Uses the plugin's glyph name,
    tinted by its category colour.
    """
    from kraken.ui.theme import NEON, NEON_SOFT, TEXT, WARN

    cat_colors = {
        "language": NEON,
        "compiler": NEON_SOFT,
        "sdk": WARN,
        "tool": TEXT,
    }
    glyph = getattr(plugin, "icon_name", "terminal")
    color = cat_colors.get(getattr(plugin, "category", "tool"), NEON)
    return icon(glyph, color, size)

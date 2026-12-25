"""Spacing accent marks."""

from __future__ import annotations

from kibernetyk_mono_font_builder.core import GlyphBuilder, GlyphDefinition, dot, init_glyph, polyline
from kibernetyk_mono_font_builder.core.config import GLYPH_CENTER_X, X_HEIGHT

from . import combining


def _spacing_mark(name: str, codepoint: int, mark: GlyphDefinition) -> GlyphDefinition:
    glyph = init_glyph(name, codepoint)
    combining.attach_mark(glyph, mark, GLYPH_CENTER_X, X_HEIGHT)
    return glyph


def build_dieresis(width: float) -> GlyphDefinition:
    dot_width = width * 1.25
    glyph = init_glyph("dieresis", 0x00A8)

    glyph.add(
        dot(
            dot_width,
            (150, 800),
            # (150, 950),   
        )
    )

    glyph.add(
        dot(
            dot_width,
            (450, 800),
            # (450, 950),
        )
    )
    return glyph


def build_macron(width: float) -> GlyphDefinition:
    return _spacing_mark("macron", 0x00AF, combining.build_macroncomb(width))


def build_acute(width: float) -> GlyphDefinition:
    return _spacing_mark("acute", 0x00B4, combining.build_acutecomb(width))


def build_cedilla(width: float) -> GlyphDefinition:
    accent_width = width * 0.9

    glyph = init_glyph("cedilla", 0x00B8)

    glyph.add(
        polyline(
            accent_width,
            [
                (300, 0),
                (300, -50),
                (400, -100),
                (400, -150),
                (350, -200),
                (200, -200),
                (150, -150),
            ],
        )
    )

    return glyph


def build_circumflex(width: float) -> GlyphDefinition:
    return _spacing_mark("circumflex", 0x02C6, combining.build_circumflexcomb(width))


def build_caron(width: float) -> GlyphDefinition:
    return _spacing_mark("caron", 0x02C7, combining.build_caroncomb(width))


def build_breve(width: float) -> GlyphDefinition:
    return _spacing_mark("breve", 0x02D8, combining.build_brevecomb(width))


def build_dotaccent(width: float) -> GlyphDefinition:
    dot_width = width * 1.25
    glyph = init_glyph("dotaccent", 0x02D9)

    glyph.add(
        dot(
            dot_width,
            (300, 800),
            # (150, 950),   
        )
    )
    
    return glyph


def build_ring(width: float) -> GlyphDefinition:
    return _spacing_mark("ring", 0x02DA, combining.build_ringcomb(width))


def build_ogonek(width: float) -> GlyphDefinition:
    accent_width = width * 0.9

    glyph = init_glyph("ogonek", 0x02DB)

    glyph.add(
        polyline(
            accent_width,
            [
                (600, 0),
                (500, -100),
                (500, -150),
                (550, -200),
                (600, -200),
            ],
        )
    )

    return glyph


def build_tilde(width: float) -> GlyphDefinition:
    return _spacing_mark("tilde", 0x02DC, combining.build_tildecomb(width))


def build_hungarumlaut(width: float) -> GlyphDefinition:
    return _spacing_mark("hungarumlaut", 0x02DD, combining.build_hungarumlautcomb(width))


BUILDERS: dict[str, GlyphBuilder] = {
    "\u00A8": build_dieresis,
    "\u00AF": build_macron,
    "\u00B4": build_acute,
    "\u00B8": build_cedilla,
    "\u02C6": build_circumflex,
    "\u02C7": build_caron,
    "\u02D8": build_breve,
    "\u02D9": build_dotaccent,
    "\u02DA": build_ring,
    "\u02DB": build_ogonek,
    "\u02DC": build_tilde,
    "\u02DD": build_hungarumlaut,
}


__all__ = [
    "BUILDERS",
    "build_dieresis",
    "build_macron",
    "build_acute",
    "build_cedilla",
    "build_circumflex",
    "build_caron",
    "build_breve",
    "build_dotaccent",
    "build_ring",
    "build_ogonek",
    "build_tilde",
    "build_hungarumlaut",
]

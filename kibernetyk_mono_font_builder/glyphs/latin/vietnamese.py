"""Vietnamese letters, combining marks and currency sign."""

from unicodedata import normalize

from kibernetyk_mono_font_builder.core import GlyphBuilder, GlyphDefinition, dot, init_glyph, polyline
from kibernetyk_mono_font_builder.core.config import COMMA_ACCENT_SCALE
from kibernetyk_mono_font_builder.glyphs.ascii.letters.lowercase import build_a, build_e, build_o, build_u
from kibernetyk_mono_font_builder.glyphs.ascii.letters.uppercase import build_A, build_E, build_O, build_U
from kibernetyk_mono_font_builder.glyphs.ascii.punctuation import build_underscore
from .letters.lowercase import build_dcroat
from kibernetyk_mono_font_builder.glyphs.common.marks.combining import (
    TOP_ACCENT_Y,
    attach_mark,
    build_acutecomb,
    build_brevecomb,
    build_circumflexcomb,
    build_gravecomb,
    build_tildecomb,
)


def build_Itilde(width: float) -> GlyphDefinition:
    return init_glyph("Itilde", 0x0128)


def build_itilde(width: float) -> GlyphDefinition:
    return init_glyph("itilde", 0x0129)


def build_Utilde(width: float) -> GlyphDefinition:
    return init_glyph("Utilde", 0x0168)


def build_utilde(width: float) -> GlyphDefinition:
    return init_glyph("utilde", 0x0169)


def _add_horn(
    glyph: GlyphDefinition, base: GlyphDefinition, width: float, *, lead: float = 50,
) -> GlyphDefinition:
    glyph.objects.extend(base.objects)
    glyph.add(_horn_stroke(width, *base.anchors["horn"], lead=lead))
    return glyph


def _horn_stroke(width: float, x: float, y: float, *, lead: float = 50):
    points = [(x, y)]
    if lead:
        points.append((x + lead, y))
    points.extend(((x + lead + 100, y + 100), (x + lead + 100, y + 150)))
    return polyline(
        width * 0.9,
        points,
    )


def build_Ohorn(width: float) -> GlyphDefinition:
    return _add_horn(init_glyph("Ohorn", 0x01A0), build_O(width), width)


def build_ohorn(width: float) -> GlyphDefinition:
    return _add_horn(init_glyph("ohorn", 0x01A1), build_o(width), width)


def build_Uhorn(width: float) -> GlyphDefinition:
    return _add_horn(init_glyph("Uhorn", 0x01AF), build_U(width), width, lead=0)


def build_uhorn(width: float) -> GlyphDefinition:
    return _add_horn(init_glyph("uhorn", 0x01B0), build_u(width), width, lead=0)


def _horn_tilde(name: str, codepoint: int, base: GlyphDefinition, width: float) -> GlyphDefinition:
    glyph = init_glyph(name, codepoint)
    glyph.objects.extend(base.objects)
    x, y = base.anchors["top"]
    # Keep the tilde's lower stroke at +200 to clear the horn.
    attach_mark(glyph, build_tildecomb(width), x, y + 200 - TOP_ACCENT_Y)
    return glyph


def build_hookabovecomb(width: float) -> GlyphDefinition:
    accent_width = width * 0.85
    glyph = init_glyph("hookabovecomb", 0x0309, advance_width=0)

    # Match the acute and grave's lower ink edge despite the thinner stroke.
    start_y = TOP_ACCENT_Y - (width * 0.9 - accent_width) / 2
    points = [(0, 0), (100, 100), (100, 150), (50, 200), (-50, 200), (-100, 150)]
    glyph.add(polyline(accent_width, [(x, y + start_y) for x, y in points]))
    glyph.set_mark_anchor("top", (0, 0))

    return glyph


def build_horncomb(width: float) -> GlyphDefinition:
    glyph = init_glyph("horncomb", 0x031B, advance_width=0)
    glyph.add(_horn_stroke(width, 0, 0))
    glyph.set_mark_anchor("horn", (0, 0))
    return glyph


def build_dotbelowcomb(width: float) -> GlyphDefinition:
    dot_width = width * 1.25
    # Align the top of the dot with the head of the comma-below accent.
    comma_top = -200 + width * 1.5 * COMMA_ACCENT_SCALE
    glyph = init_glyph("dotbelowcomb", 0x0323, advance_width=0)
    glyph.add(dot(dot_width, (0, comma_top - dot_width / 2)))
    glyph.set_mark_anchor("bottom", (0, 0))
    return glyph


_STACKED_BASES = {
    "A": build_A, "E": build_E, "O": build_O,
    "a": build_a, "e": build_e, "o": build_o,
}
_STACKED_MARKS = {
    "\u0300": build_gravecomb,
    "\u0301": build_acutecomb,
    "\u0302": build_circumflexcomb,
    "\u0303": build_tildecomb,
    "\u0306": build_brevecomb,
    "\u0309": build_hookabovecomb,
    "\u0323": build_dotbelowcomb,
}
_DOUBLE_TOP_BASE_GAP = 35
_STACK_GAP = 30
_DOUBLE_TOP_SCALE = 0.8


def _build_stacked_vowel(name: str, codepoint: int, width: float) -> GlyphDefinition:
    letter, *accents = normalize("NFD", chr(codepoint))
    base = _STACKED_BASES[letter](width)
    glyph = init_glyph(name, codepoint)
    glyph.objects.extend(base.objects)

    double_top = "\u0323" not in accents
    scale = _DOUBLE_TOP_SCALE if double_top else 1.0
    previous_top = max(point.y for outline in base.render() for point in outline)
    for index, accent in enumerate(accents):
        mark = _STACKED_MARKS[accent](width)
        anchor_x, anchor_y = base.anchors[mark.mark_class]
        if double_top:
            points = [point for outline in mark.render() for point in outline]
            bottom = min(point.y for point in points)
            if accent in ("\u0300", "\u0301", "\u0309"):
                # Center the lower tip of the tone on the accent below.
                xs = [point.x for point in points if point.y == bottom]
            else:
                xs = [point.x for point in points]
            dx = anchor_x - scale * (min(xs) + max(xs)) / 2
            gap = _DOUBLE_TOP_BASE_GAP if index == 0 else _STACK_GAP
            dy = previous_top + gap - scale * bottom
            previous_top = dy + scale * max(point.y for point in points)
        else:
            # A dot below leaves the top accent at its normal single-mark position.
            mark_x, mark_y = mark.mark_anchor
            dx, dy = anchor_x - mark_x, anchor_y - mark_y
        attach_mark(glyph, mark, dx, dy, scale)

    return glyph


def build_Adotbelow(width: float) -> GlyphDefinition:
    return init_glyph("Adotbelow", 0x1EA0)


def build_adotbelow(width: float) -> GlyphDefinition:
    return init_glyph("adotbelow", 0x1EA1)


def build_Ahookabove(width: float) -> GlyphDefinition:
    return init_glyph("Ahookabove", 0x1EA2)


def build_ahookabove(width: float) -> GlyphDefinition:
    return init_glyph("ahookabove", 0x1EA3)


def build_Acircumflexacute(width: float) -> GlyphDefinition:
    return _build_stacked_vowel("Acircumflexacute", 0x1EA4, width)


def build_acircumflexacute(width: float) -> GlyphDefinition:
    return _build_stacked_vowel("acircumflexacute", 0x1EA5, width)


def build_Acircumflexgrave(width: float) -> GlyphDefinition:
    return _build_stacked_vowel("Acircumflexgrave", 0x1EA6, width)


def build_acircumflexgrave(width: float) -> GlyphDefinition:
    return _build_stacked_vowel("acircumflexgrave", 0x1EA7, width)


def build_Acircumflexhookabove(width: float) -> GlyphDefinition:
    return _build_stacked_vowel("Acircumflexhookabove", 0x1EA8, width)


def build_acircumflexhookabove(width: float) -> GlyphDefinition:
    return _build_stacked_vowel("acircumflexhookabove", 0x1EA9, width)


def build_Acircumflextilde(width: float) -> GlyphDefinition:
    return _build_stacked_vowel("Acircumflextilde", 0x1EAA, width)


def build_acircumflextilde(width: float) -> GlyphDefinition:
    return _build_stacked_vowel("acircumflextilde", 0x1EAB, width)


def build_Acircumflexdotbelow(width: float) -> GlyphDefinition:
    return _build_stacked_vowel("Acircumflexdotbelow", 0x1EAC, width)


def build_acircumflexdotbelow(width: float) -> GlyphDefinition:
    return _build_stacked_vowel("acircumflexdotbelow", 0x1EAD, width)


def build_Abreveacute(width: float) -> GlyphDefinition:
    return _build_stacked_vowel("Abreveacute", 0x1EAE, width)


def build_abreveacute(width: float) -> GlyphDefinition:
    return _build_stacked_vowel("abreveacute", 0x1EAF, width)


def build_Abrevegrave(width: float) -> GlyphDefinition:
    return _build_stacked_vowel("Abrevegrave", 0x1EB0, width)


def build_abrevegrave(width: float) -> GlyphDefinition:
    return _build_stacked_vowel("abrevegrave", 0x1EB1, width)


def build_Abrevehookabove(width: float) -> GlyphDefinition:
    return _build_stacked_vowel("Abrevehookabove", 0x1EB2, width)


def build_abrevehookabove(width: float) -> GlyphDefinition:
    return _build_stacked_vowel("abrevehookabove", 0x1EB3, width)


def build_Abrevetilde(width: float) -> GlyphDefinition:
    return _build_stacked_vowel("Abrevetilde", 0x1EB4, width)


def build_abrevetilde(width: float) -> GlyphDefinition:
    return _build_stacked_vowel("abrevetilde", 0x1EB5, width)


def build_Abrevedotbelow(width: float) -> GlyphDefinition:
    return _build_stacked_vowel("Abrevedotbelow", 0x1EB6, width)


def build_abrevedotbelow(width: float) -> GlyphDefinition:
    return _build_stacked_vowel("abrevedotbelow", 0x1EB7, width)


def build_Edotbelow(width: float) -> GlyphDefinition:
    return init_glyph("Edotbelow", 0x1EB8)


def build_edotbelow(width: float) -> GlyphDefinition:
    return init_glyph("edotbelow", 0x1EB9)


def build_Ehookabove(width: float) -> GlyphDefinition:
    return init_glyph("Ehookabove", 0x1EBA)


def build_ehookabove(width: float) -> GlyphDefinition:
    return init_glyph("ehookabove", 0x1EBB)


def build_Etilde(width: float) -> GlyphDefinition:
    return init_glyph("Etilde", 0x1EBC)


def build_etilde(width: float) -> GlyphDefinition:
    return init_glyph("etilde", 0x1EBD)


def build_Ecircumflexacute(width: float) -> GlyphDefinition:
    return _build_stacked_vowel("Ecircumflexacute", 0x1EBE, width)


def build_ecircumflexacute(width: float) -> GlyphDefinition:
    return _build_stacked_vowel("ecircumflexacute", 0x1EBF, width)


def build_Ecircumflexgrave(width: float) -> GlyphDefinition:
    return _build_stacked_vowel("Ecircumflexgrave", 0x1EC0, width)


def build_ecircumflexgrave(width: float) -> GlyphDefinition:
    return _build_stacked_vowel("ecircumflexgrave", 0x1EC1, width)


def build_Ecircumflexhookabove(width: float) -> GlyphDefinition:
    return _build_stacked_vowel("Ecircumflexhookabove", 0x1EC2, width)


def build_ecircumflexhookabove(width: float) -> GlyphDefinition:
    return _build_stacked_vowel("ecircumflexhookabove", 0x1EC3, width)


def build_Ecircumflextilde(width: float) -> GlyphDefinition:
    return _build_stacked_vowel("Ecircumflextilde", 0x1EC4, width)


def build_ecircumflextilde(width: float) -> GlyphDefinition:
    return _build_stacked_vowel("ecircumflextilde", 0x1EC5, width)


def build_Ecircumflexdotbelow(width: float) -> GlyphDefinition:
    return _build_stacked_vowel("Ecircumflexdotbelow", 0x1EC6, width)


def build_ecircumflexdotbelow(width: float) -> GlyphDefinition:
    return _build_stacked_vowel("ecircumflexdotbelow", 0x1EC7, width)


def build_Ihookabove(width: float) -> GlyphDefinition:
    return init_glyph("Ihookabove", 0x1EC8)


def build_ihookabove(width: float) -> GlyphDefinition:
    return init_glyph("ihookabove", 0x1EC9)


def build_Idotbelow(width: float) -> GlyphDefinition:
    return init_glyph("Idotbelow", 0x1ECA)


def build_idotbelow(width: float) -> GlyphDefinition:
    return init_glyph("idotbelow", 0x1ECB)


def build_Odotbelow(width: float) -> GlyphDefinition:
    return init_glyph("Odotbelow", 0x1ECC)


def build_odotbelow(width: float) -> GlyphDefinition:
    return init_glyph("odotbelow", 0x1ECD)


def build_Ohookabove(width: float) -> GlyphDefinition:
    return init_glyph("Ohookabove", 0x1ECE)


def build_ohookabove(width: float) -> GlyphDefinition:
    return init_glyph("ohookabove", 0x1ECF)


def build_Ocircumflexacute(width: float) -> GlyphDefinition:
    return _build_stacked_vowel("Ocircumflexacute", 0x1ED0, width)


def build_ocircumflexacute(width: float) -> GlyphDefinition:
    return _build_stacked_vowel("ocircumflexacute", 0x1ED1, width)


def build_Ocircumflexgrave(width: float) -> GlyphDefinition:
    return _build_stacked_vowel("Ocircumflexgrave", 0x1ED2, width)


def build_ocircumflexgrave(width: float) -> GlyphDefinition:
    return _build_stacked_vowel("ocircumflexgrave", 0x1ED3, width)


def build_Ocircumflexhookabove(width: float) -> GlyphDefinition:
    return _build_stacked_vowel("Ocircumflexhookabove", 0x1ED4, width)


def build_ocircumflexhookabove(width: float) -> GlyphDefinition:
    return _build_stacked_vowel("ocircumflexhookabove", 0x1ED5, width)


def build_Ocircumflextilde(width: float) -> GlyphDefinition:
    return _build_stacked_vowel("Ocircumflextilde", 0x1ED6, width)


def build_ocircumflextilde(width: float) -> GlyphDefinition:
    return _build_stacked_vowel("ocircumflextilde", 0x1ED7, width)


def build_Ocircumflexdotbelow(width: float) -> GlyphDefinition:
    return _build_stacked_vowel("Ocircumflexdotbelow", 0x1ED8, width)


def build_ocircumflexdotbelow(width: float) -> GlyphDefinition:
    return _build_stacked_vowel("ocircumflexdotbelow", 0x1ED9, width)


def build_Ohornacute(width: float) -> GlyphDefinition:
    return init_glyph("Ohornacute", 0x1EDA)


def build_ohornacute(width: float) -> GlyphDefinition:
    return init_glyph("ohornacute", 0x1EDB)


def build_Ohorngrave(width: float) -> GlyphDefinition:
    return init_glyph("Ohorngrave", 0x1EDC)


def build_ohorngrave(width: float) -> GlyphDefinition:
    return init_glyph("ohorngrave", 0x1EDD)


def build_Ohornhookabove(width: float) -> GlyphDefinition:
    return init_glyph("Ohornhookabove", 0x1EDE)


def build_ohornhookabove(width: float) -> GlyphDefinition:
    return init_glyph("ohornhookabove", 0x1EDF)


def build_Ohorntilde(width: float) -> GlyphDefinition:
    return _horn_tilde("Ohorntilde", 0x1EE0, build_Ohorn(width), width)


def build_ohorntilde(width: float) -> GlyphDefinition:
    return _horn_tilde("ohorntilde", 0x1EE1, build_ohorn(width), width)


def build_Ohorndotbelow(width: float) -> GlyphDefinition:
    return init_glyph("Ohorndotbelow", 0x1EE2)


def build_ohorndotbelow(width: float) -> GlyphDefinition:
    return init_glyph("ohorndotbelow", 0x1EE3)


def build_Udotbelow(width: float) -> GlyphDefinition:
    return init_glyph("Udotbelow", 0x1EE4)


def build_udotbelow(width: float) -> GlyphDefinition:
    return init_glyph("udotbelow", 0x1EE5)


def build_Uhookabove(width: float) -> GlyphDefinition:
    return init_glyph("Uhookabove", 0x1EE6)


def build_uhookabove(width: float) -> GlyphDefinition:
    return init_glyph("uhookabove", 0x1EE7)


def build_Uhornacute(width: float) -> GlyphDefinition:
    return init_glyph("Uhornacute", 0x1EE8)


def build_uhornacute(width: float) -> GlyphDefinition:
    return init_glyph("uhornacute", 0x1EE9)


def build_Uhorngrave(width: float) -> GlyphDefinition:
    return init_glyph("Uhorngrave", 0x1EEA)


def build_uhorngrave(width: float) -> GlyphDefinition:
    return init_glyph("uhorngrave", 0x1EEB)


def build_Uhornhookabove(width: float) -> GlyphDefinition:
    return init_glyph("Uhornhookabove", 0x1EEC)


def build_uhornhookabove(width: float) -> GlyphDefinition:
    return init_glyph("uhornhookabove", 0x1EED)


def build_Uhorntilde(width: float) -> GlyphDefinition:
    return _horn_tilde("Uhorntilde", 0x1EEE, build_Uhorn(width), width)


def build_uhorntilde(width: float) -> GlyphDefinition:
    return _horn_tilde("uhorntilde", 0x1EEF, build_uhorn(width), width)


def build_Uhorndotbelow(width: float) -> GlyphDefinition:
    return init_glyph("Uhorndotbelow", 0x1EF0)


def build_uhorndotbelow(width: float) -> GlyphDefinition:
    return init_glyph("uhorndotbelow", 0x1EF1)


def build_Ydotbelow(width: float) -> GlyphDefinition:
    return init_glyph("Ydotbelow", 0x1EF4)


def build_ydotbelow(width: float) -> GlyphDefinition:
    return init_glyph("ydotbelow", 0x1EF5)


def build_Yhookabove(width: float) -> GlyphDefinition:
    return init_glyph("Yhookabove", 0x1EF6)


def build_yhookabove(width: float) -> GlyphDefinition:
    return init_glyph("yhookabove", 0x1EF7)


def build_Ytilde(width: float) -> GlyphDefinition:
    return init_glyph("Ytilde", 0x1EF8)


def build_ytilde(width: float) -> GlyphDefinition:
    return init_glyph("ytilde", 0x1EF9)


def build_dong(width: float) -> GlyphDefinition:
    glyph = init_glyph("dong", 0x20AB)
    glyph.objects.extend(build_dcroat(width).objects)
    glyph.objects.extend(build_underscore(width).objects)
    return glyph


BUILDERS: dict[str, GlyphBuilder] = {
    "\u0128": build_Itilde,
    "\u0129": build_itilde,
    "\u0168": build_Utilde,
    "\u0169": build_utilde,
    "\u01A0": build_Ohorn,
    "\u01A1": build_ohorn,
    "\u01AF": build_Uhorn,
    "\u01B0": build_uhorn,
    "\u0309": build_hookabovecomb,
    "\u031B": build_horncomb,
    "\u0323": build_dotbelowcomb,
    "\u1EA0": build_Adotbelow,
    "\u1EA1": build_adotbelow,
    "\u1EA2": build_Ahookabove,
    "\u1EA3": build_ahookabove,
    "\u1EA4": build_Acircumflexacute,
    "\u1EA5": build_acircumflexacute,
    "\u1EA6": build_Acircumflexgrave,
    "\u1EA7": build_acircumflexgrave,
    "\u1EA8": build_Acircumflexhookabove,
    "\u1EA9": build_acircumflexhookabove,
    "\u1EAA": build_Acircumflextilde,
    "\u1EAB": build_acircumflextilde,
    "\u1EAC": build_Acircumflexdotbelow,
    "\u1EAD": build_acircumflexdotbelow,
    "\u1EAE": build_Abreveacute,
    "\u1EAF": build_abreveacute,
    "\u1EB0": build_Abrevegrave,
    "\u1EB1": build_abrevegrave,
    "\u1EB2": build_Abrevehookabove,
    "\u1EB3": build_abrevehookabove,
    "\u1EB4": build_Abrevetilde,
    "\u1EB5": build_abrevetilde,
    "\u1EB6": build_Abrevedotbelow,
    "\u1EB7": build_abrevedotbelow,
    "\u1EB8": build_Edotbelow,
    "\u1EB9": build_edotbelow,
    "\u1EBA": build_Ehookabove,
    "\u1EBB": build_ehookabove,
    "\u1EBC": build_Etilde,
    "\u1EBD": build_etilde,
    "\u1EBE": build_Ecircumflexacute,
    "\u1EBF": build_ecircumflexacute,
    "\u1EC0": build_Ecircumflexgrave,
    "\u1EC1": build_ecircumflexgrave,
    "\u1EC2": build_Ecircumflexhookabove,
    "\u1EC3": build_ecircumflexhookabove,
    "\u1EC4": build_Ecircumflextilde,
    "\u1EC5": build_ecircumflextilde,
    "\u1EC6": build_Ecircumflexdotbelow,
    "\u1EC7": build_ecircumflexdotbelow,
    "\u1EC8": build_Ihookabove,
    "\u1EC9": build_ihookabove,
    "\u1ECA": build_Idotbelow,
    "\u1ECB": build_idotbelow,
    "\u1ECC": build_Odotbelow,
    "\u1ECD": build_odotbelow,
    "\u1ECE": build_Ohookabove,
    "\u1ECF": build_ohookabove,
    "\u1ED0": build_Ocircumflexacute,
    "\u1ED1": build_ocircumflexacute,
    "\u1ED2": build_Ocircumflexgrave,
    "\u1ED3": build_ocircumflexgrave,
    "\u1ED4": build_Ocircumflexhookabove,
    "\u1ED5": build_ocircumflexhookabove,
    "\u1ED6": build_Ocircumflextilde,
    "\u1ED7": build_ocircumflextilde,
    "\u1ED8": build_Ocircumflexdotbelow,
    "\u1ED9": build_ocircumflexdotbelow,
    "\u1EDA": build_Ohornacute,
    "\u1EDB": build_ohornacute,
    "\u1EDC": build_Ohorngrave,
    "\u1EDD": build_ohorngrave,
    "\u1EDE": build_Ohornhookabove,
    "\u1EDF": build_ohornhookabove,
    "\u1EE0": build_Ohorntilde,
    "\u1EE1": build_ohorntilde,
    "\u1EE2": build_Ohorndotbelow,
    "\u1EE3": build_ohorndotbelow,
    "\u1EE4": build_Udotbelow,
    "\u1EE5": build_udotbelow,
    "\u1EE6": build_Uhookabove,
    "\u1EE7": build_uhookabove,
    "\u1EE8": build_Uhornacute,
    "\u1EE9": build_uhornacute,
    "\u1EEA": build_Uhorngrave,
    "\u1EEB": build_uhorngrave,
    "\u1EEC": build_Uhornhookabove,
    "\u1EED": build_uhornhookabove,
    "\u1EEE": build_Uhorntilde,
    "\u1EEF": build_uhorntilde,
    "\u1EF0": build_Uhorndotbelow,
    "\u1EF1": build_uhorndotbelow,
    "\u1EF4": build_Ydotbelow,
    "\u1EF5": build_ydotbelow,
    "\u1EF6": build_Yhookabove,
    "\u1EF7": build_yhookabove,
    "\u1EF8": build_Ytilde,
    "\u1EF9": build_ytilde,
    "\u20AB": build_dong,
}

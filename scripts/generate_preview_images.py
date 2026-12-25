"""Generate outlined social and README specimens from the current glyph sources.

Run from the repository root: python scripts/generate_preview_images.py
Use --font-source PATH to render an existing seven-weight TTF family instead.
The source build is temporary and never replaces the release fonts.
The social card is PNG; the README specimen is a font-independent SVG.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from kibernetyk_mono_font_builder import build_ttf, render_glyphs
from kibernetyk_mono_font_builder.core.config import RELEASE_VERSION, WEIGHT_WIDTHS

BACKGROUND = "#fcf7eb"
INK = "#000000"
ACCENTS = ("#e2393e", "#f8841e", "#fec029", "#5ab73f", "#0096d5")
CARD_EDGE = "#20160e"
CARD_LABEL = "#07577e"
FACTS_WIDTH = 1080
FACTS_HEIGHT = 50
FACTS_DEPTH = 6
WEIGHTS = {
    "Thin": ("thin", 100),
    "ExtraLight": ("extralight", 200),
    "Light": ("light", 300),
    "Regular": ("regular", 400),
    "Medium": ("medium", 500),
    "SemiBold": ("semibold", 600),
    "Bold": ("bold", 700),
}
README_PREVIEW = ROOT / "assets" / "readme-preview.svg"


@dataclass
class OutlineFont:
    path: Path

    def __post_init__(self) -> None:
        self.font = TTFont(self.path)
        self.glyphs = self.font.getGlyphSet()
        self.cmap = self.font.getBestCmap()
        self.metrics = self.font["hmtx"].metrics
        self.units_per_em = self.font["head"].unitsPerEm

    def glyph_name(self, character: str) -> str:
        try:
            return self.cmap[ord(character)]
        except KeyError:
            raise ValueError(
                f"{self.path.name} is missing U+{ord(character):04X} "
                f"({character!r}). Rebuild the fonts with the current glyph sources."
            ) from None

    def text(
        self, value: str, x: float, baseline: float, size: float,
        *, color: str = INK, tracking: float = 0,
    ) -> str:
        scale = size / self.units_per_em
        paths: list[str] = []
        cursor = x

        for character in value:
            glyph_name = self.glyph_name(character)
            pen = SVGPathPen(self.glyphs)
            self.glyphs[glyph_name].draw(pen)
            commands = pen.getCommands()
            if commands:
                paths.append(
                    f'<path d="{commands}" '
                    f'transform="translate({cursor:.3f} {baseline:.3f}) '
                    f'scale({scale:.6f} {-scale:.6f})" fill="{color}"/>'
                )
            cursor += self.metrics[glyph_name][0] * scale + tracking * size

        return "".join(paths)

    def text_width(self, value: str, size: float) -> float:
        scale = size / self.units_per_em
        return sum(
            self.metrics[self.glyph_name(character)][0] * scale
            for character in value
        )

    def vertical_bounds(self, value: str, size: float) -> tuple[float, float]:
        outlines = self.font["glyf"]
        glyphs = [outlines[self.glyph_name(char)] for char in set(value)]
        drawn = [glyph for glyph in glyphs if glyph.numberOfContours]
        scale = size / self.units_per_em
        return (
            min((glyph.yMin for glyph in drawn), default=0) * scale,
            max((glyph.yMax for glyph in drawn), default=0) * scale,
        )

    def shaped_text(
        self, value: str, x: float, baseline: float, size: float,
        *, tracking: float = 0,
    ) -> str:
        result = subprocess.run(
            ["hb-shape", "--output-format=json", str(self.path), value],
            check=True,
            capture_output=True,
            text=True,
        )
        scale = size / self.units_per_em
        paths: list[str] = []
        cursor = x

        previous_cluster = None
        for item in json.loads(result.stdout):
            cluster = item["cl"]
            if previous_cluster is not None and cluster != previous_cluster:
                cursor += tracking * size
            previous_cluster = cluster
            glyph_name = item["g"]
            pen = SVGPathPen(self.glyphs)
            self.glyphs[glyph_name].draw(pen)
            commands = pen.getCommands()
            if commands:
                glyph_x = cursor + item["dx"] * scale
                glyph_y = baseline - item["dy"] * scale
                paths.append(
                    f'<path d="{commands}" '
                    f'transform="translate({glyph_x:.3f} {glyph_y:.3f}) '
                    f'scale({scale:.6f} {-scale:.6f})" fill="{INK}"/>'
                )
            cursor += item["ax"] * scale

        return "".join(paths)

    def close(self) -> None:
        self.font.close()


def svg_document(width: int, height: int, content: str) -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8"?>'
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" '
        f'height="{height}" viewBox="0 0 {width} {height}">'
        f'<rect width="{width}" height="{height}" fill="{BACKGROUND}"/>'
        f"{content}</svg>"
    )


def color_tape(x: float, y: float, width: float, height: float) -> str:
    segment = width / len(ACCENTS)
    return "".join(
        f'<rect x="{x + index * segment:.2f}" y="{y:.2f}" '
        f'width="{segment + (0.5 if index < len(ACCENTS) - 1 else 0):.2f}" '
        f'height="{height:.2f}" fill="{color}"/>'
        for index, color in enumerate(ACCENTS)
    )


def preview_gutter(width: int) -> int:
    """Match the site's horizontal gutter at the preview's canvas width."""
    return round(max(20, min(width * .04, 72)))


def wordmark(font: OutlineFont, x: float, top: float, width: float) -> str:
    """Lay out the two lines within the desktop hero's content box."""
    size = width * (184 / 1435)  # Font size and content width in the HTML reference.
    tracking = -.055
    _, title_top = font.vertical_bounds("Kibernetyk", size)
    first_baseline = top + title_top
    tape_top = first_baseline + .45 * size
    tape_height = .75 * size
    mono_baseline = tape_top + tape_height
    mono_width = font.text_width("Mono", size) + len("Mono") * tracking * size
    tape_offset = mono_width + .08 * width
    return "".join((
        font.text("Kibernetyk", x, first_baseline, size, tracking=tracking),
        font.text("Mono", x, mono_baseline, size, tracking=tracking),
        color_tape(x + tape_offset, tape_top, width - tape_offset, tape_height),
    ))


def text_block(
    font: OutlineFont,
    lines: tuple[str, ...],
    x: float,
    top: float,
    size: float,
    *,
    color: str = INK,
) -> str:
    """Keep box and block glyphs on contiguous 720-by-1200-unit cells."""
    return "".join(
        font.text(line, x, top + size + index * size * 1.2, size, color=color)
        for index, line in enumerate(lines)
    )


def facts_panel(font: OutlineFont, x: float, top: float, width: float) -> str:
    values = (
        f"v.{RELEASE_VERSION}",
        f"{len(font.font.getGlyphOrder())} Glyphs",
        f"{len(WEIGHTS)} Weights",
    )
    scale = width / FACTS_WIDTH
    height = FACTS_HEIGHT
    right_edge = FACTS_WIDTH - FACTS_DEPTH - 1
    outline = f"M16 1H{right_edge}V{height - 1}H1V16Z"
    parts = [
        '<defs><linearGradient id="card-stock" x1="0" y1="0" x2="1" y2="1">'
        '<stop stop-color="#f4dda2"/><stop offset="1" stop-color="#e9c578"/>'
        '</linearGradient></defs>',
        f'<g transform="translate({x} {top}) scale({scale:.6f})">',
        f'<path d="{outline}" transform="translate({FACTS_DEPTH} {FACTS_DEPTH})" '
        f'fill="{CARD_EDGE}" stroke="{CARD_EDGE}" stroke-width="2"/>',
        f'<path d="{outline}" fill="url(#card-stock)" stroke="{CARD_EDGE}" stroke-width="2"/>',
        f'<circle cx="27.5" cy="{height / 2}" r="8" fill="{CARD_EDGE}"/>',
        f'<circle cx="28.5" cy="{height / 2}" r="5.5" fill="{BACKGROUND}"/>',
    ]
    binding, right_inset = 55, 16
    column_width = (right_edge - binding - right_inset) / len(values)
    for index, value in enumerate(values):
        left = binding + index * column_width
        center = left + column_width / 2
        if index:
            parts.append(
                f'<path d="M{left:.2f} 12V{height - 12}" '
                f'stroke="{CARD_EDGE}" stroke-opacity=".22"/>'
            )
        value_size = 24
        parts.append(font.text(
            value, center - font.text_width(value, value_size) / 2,
            34, value_size,
        ))
    parts.append("</g>")
    return "".join(parts)


def write_svg(svg: str, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(svg, encoding="utf-8")


def write_png(svg: str, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="kibernetyk-preview-") as directory:
        source = Path(directory) / "preview.svg"
        source.write_text(svg, encoding="utf-8")
        subprocess.run(
            ["sips", "-s", "format", "png", str(source), "--out", str(destination)],
            check=True,
        )


def social_preview(regular: OutlineFont, medium: OutlineFont) -> str:
    width = 1200
    gutter = preview_gutter(width)
    content_width = width - 2 * gutter
    parts = [
        wordmark(regular, gutter, 95, content_width),
        facts_panel(medium, gutter, 475, content_width),
    ]
    return svg_document(width, 630, "".join(parts))


def graphics_specimen() -> tuple[str, ...]:
    """Actual font characters, not SVG rules or a second drawing system."""
    diagram = (
        "┌" + "─" * 22 + "┐" + " " * 10 + "╔" + "═" * 22 + "╗" + " " * 10 + "┌" + "─" * 22 + "┐",
        "│" + "INPUT".center(22) + "│" + " " * 10 + "║" + "PROCESSOR".center(22) + "║" + " " * 10 + "│" + "OUTPUT".center(22) + "│",
        "│" + "01001101".center(22) + "├" + "─" * 10 + "╢" + "READY".center(22) + "╟" + "─" * 10 + "┤" + "10110010".center(22) + "│",
        "│" + "packets / stdin".center(22) + "│" + " " * 10 + "║" + "parse + validate".center(22) + "║" + " " * 10 + "│" + "files / stdout".center(22) + "│",
        "└" + "─" * 22 + "┘" + " " * 10 + "╚" + "═" * 22 + "╝" + " " * 10 + "└" + "─" * 22 + "┘",
    )
    widths = (28, 28, 32)
    bands = (
        "┌" + "┬".join("─" * width for width in widths) + "┐",
        "│" + "│".join(
            (f"{density}% " + character * 20).center(width)
            for density, character, width in zip((25, 50, 75), "░▒▓", widths)
        ) + "│",
        "├" + "┴".join("─" * width for width in widths) + "┤",
        "│" + (" HISTORY  " + "▁▂▃▄▅▆▇█▇▆▅▄▃▂▁▂▃▄▅▆▇█▇▆▅▄▃▂▁" * 2).ljust(90) + "│",
        "└" + "─" * 90 + "┘",
    )
    return (*diagram, "", *bands)


def readme_preview(fonts: dict[str, OutlineFont]) -> str:
    regular = fonts["Regular"]
    medium = fonts["Medium"]
    bold = fonts["Bold"]
    width = 1600
    gutter = preview_gutter(width)
    content_width = width - 2 * gutter
    facts_top = 521
    title_size = 58
    section_gap = 68
    title_gap = 42
    parts = [
        wordmark(regular, gutter, gutter, content_width),
        facts_panel(medium, gutter, facts_top, content_width),
    ]

    def section_title(title: str, previous_bottom: float) -> float:
        ink_bottom, ink_top = bold.vertical_bounds(title, title_size)
        baseline = previous_bottom + section_gap + ink_top
        parts.append(bold.text(title, gutter, baseline, title_size))
        return baseline - ink_bottom + title_gap

    facts_bottom = facts_top + (FACTS_HEIGHT + FACTS_DEPTH) * content_width / FACTS_WIDTH
    specimens_top = section_title("Multilingual Coverage", facts_bottom)

    specimens = (
        ("LATIN CORE", (
            "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
            "abcdefghijklmnopqrstuvwxyz",
            "ÆæŒœßØø",
            "a\u0300a\u0301a\u0302a\u0303a\u0304a\u030Ca\u0307"
            "a\u0308a\u030Aa\u030Ba\u0306a\u0327a\u0326a\u0328",
        )),
        ("CYRILLIC CORE", (
            "АБВГҐДЕЄЁЖЗИІЇЙКЛМНОПРСТУЎФХЦЧШЩЪЫЬЭЮЯ",
            "абвгґдеєёжзиіїйклмнопрстуўфхцчшщъыьэюя",
        )),
        ("VIETNAMESE CORE", (
            "ĂÂĐÊÔƠƯẮẰẲẴẶẤẦẨẪẬ",
            "ăâđêôơướờởỡợứừửữự",
        )),
        ("DIGITS & SYMBOLS", (
            "0123456789",
            "!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~",
            "¡¿«»‹›‘’‚“”„–—…•·",
            "¢£¥€₫©®™§¶№°×÷−",
        )),
    )
    label_size, glyph_size = 28, 43
    row_advance, group_gap = 64, 16
    label_ascent = label_size * bold.font["OS/2"].sCapHeight / bold.units_per_em
    baseline = specimens_top + label_ascent
    for label, lines in specimens:
        parts.append(bold.text(label, gutter, baseline, label_size, color=CARD_LABEL))
        baseline += 61
        for line in lines:
            parts.append(regular.shaped_text(line, gutter, baseline, glyph_size, tracking=.18))
            baseline += row_advance
        baseline += group_gap

    last_row = specimens[-1][1][-1]
    last_row_bottom, _ = regular.vertical_bounds(last_row, glyph_size)
    specimen_bottom = baseline - row_advance - group_gap - last_row_bottom
    graphics_top = section_title("Terminal Graphics", specimen_bottom)
    graphics = graphics_specimen()
    graphics_size = content_width / regular.text_width(max(graphics, key=len), 1)
    parts.append(text_block(regular, graphics, gutter, graphics_top, graphics_size))

    graphics_bottom = max(
        graphics_top + graphics_size * (1 + index * 1.2)
        - regular.vertical_bounds(line, graphics_size)[0]
        for index, line in enumerate(graphics) if line
    )
    weights_top = section_title(f"{len(WEIGHTS)} Weights", graphics_bottom)
    pangram = "Cyber wizards pack my box with five dozen electric liquor jugs."
    font_size = 25
    first_baseline = weights_top + font_size * .8
    for index, (name, (_, weight)) in enumerate(WEIGHTS.items()):
        baseline = first_baseline + index * 68
        font = fonts[name]
        parts.append(font.text(f"{name} ({weight})", gutter, baseline, font_size))
        parts.append(font.text(pangram, gutter + 340, baseline, font_size))

    return svg_document(width, round(baseline + 92), "".join(parts))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--font-source", type=Path,
        help="Directory containing an existing seven-weight Kibernetyk Mono TTF family",
    )
    options = parser.parse_args()

    with tempfile.TemporaryDirectory(prefix="kibernetyk-preview-fonts-") as directory:
        font_dir = options.font_source
        if font_dir is None:
            font_dir = Path(directory)
            for name, (weight, _) in WEIGHTS.items():
                glyphs = render_glyphs(WEIGHT_WIDTHS[weight], rounded=False)
                build_ttf(
                    glyphs, font_dir / f"KibernetykMono-{name}.ttf", weight,
                    rounded=False,
                )
        fonts: dict[str, OutlineFont] = {}
        try:
            for name in WEIGHTS:
                fonts[name] = OutlineFont(font_dir / f"KibernetykMono-{name}.ttf")
            # Validate both documents before replacing either preview image.
            social = social_preview(fonts["Regular"], fonts["Medium"])
            readme = readme_preview(fonts)
            write_png(social, ROOT / "docs" / "assets" / "site-preview.png")
            write_svg(readme, README_PREVIEW)
        finally:
            for font in fonts.values():
                font.close()


if __name__ == "__main__":
    main()

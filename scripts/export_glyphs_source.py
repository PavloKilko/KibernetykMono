"""Generate Glyphs and UFO sources with three masters and seven instances."""

from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
import uuid
from collections import defaultdict
from collections.abc import Sequence
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import glyphsLib
import ufoLib2
from fontTools.ttLib import TTFont
from glyphsLib import GSInstance
from ufoLib2 import Font
from ufoLib2.objects.anchor import Anchor

from kibernetyk_mono_font_builder.core.compiler import _layout_feature_text, build_ttf
from kibernetyk_mono_font_builder.core.config import (
    VERSION,
    WEIGHT_CLASSES,
    WEIGHT_STYLE_NAMES,
    WEIGHT_WIDTHS,
)
from kibernetyk_mono_font_builder.core.model import GlyphDefinition
from kibernetyk_mono_font_builder.core.renderer import stroke_contours
from kibernetyk_mono_font_builder.glyphs import GLYPH_REGISTRY


MASTER_WEIGHTS = ("thin", "regular", "bold")
Outlines = dict[str, list[list[tuple[float, float]]]]


def _arguments(arguments: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Export Kibernetyk Mono with Thin, Regular, and Bold masters."
    )
    parser.add_argument(
        "--font-dir",
        type=Path,
        help="reuse freshly built Thin, Regular, and Bold TTFs for metadata and components",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "sources" / "KibernetykMono.glyphs",
        help="destination .glyphs file, with .designspace and .ufo masters alongside it",
    )
    return parser.parse_args(arguments)


def _copy_name(ttf: TTFont, ufo: Font, attribute: str, name_id: int) -> None:
    value = ttf["name"].getDebugName(name_id)
    if value:
        setattr(ufo.info, attribute, value)


def _master_outlines(
    masters: dict[str, list[GlyphDefinition]],
) -> dict[str, Outlines]:
    """Preserve stroke order across weights, before the TTF overlap removal."""
    outlines = {weight: defaultdict(list) for weight in masters}
    for glyphs in zip(*masters.values(), strict=True):
        name = glyphs[0].name
        for objects in zip(*(g.objects for g in glyphs), strict=True):
            for paths in zip(*(stroke_contours(o) for o in objects), strict=True):
                counts = tuple(map(len, paths))
                # Clipping collapses one join in thin comma tails and in the
                # Regular Cyrillic ka descender. Retain its coincident nodes
                # so interpolation follows the same edges in each master.
                if counts == (7, 8, 8) and len(objects[0].points) == 4:
                    paths[0].insert(5, paths[0][4])
                elif counts == (16, 15, 16) and name == "kadescendercyrillic":
                    paths[1].insert(5, paths[1][4])
                elif len(set(counts)) != 1:
                    raise ValueError(f"Incompatible master paths for {name}: {counts}")
                for weight, glyph, path in zip(masters, glyphs, paths, strict=True):
                    dx = glyph.horizontal_offset()
                    # UFO uses the opposite winding from TrueType.
                    outlines[weight][name].append([(p.x + dx, p.y) for p in reversed(path)])
    return outlines


def _export_ufo(
    ttf_path: Path,
    ufo_path: Path,
    weight: str,
    definitions: Sequence[GlyphDefinition],
    outlines: Outlines,
) -> None:
    ttf = TTFont(ttf_path)
    try:
        style_name = WEIGHT_STYLE_NAMES[weight]
        definition_by_name = {
            definition.name: definition for definition in definitions
        }

        ufo = Font()
        ufo.info.familyName = "Kibernetyk Mono"
        ufo.info.styleName = style_name
        ufo.info.versionMajor, ufo.info.versionMinor = map(int, VERSION.split("."))
        ufo.info.unitsPerEm = ttf["head"].unitsPerEm
        ufo.info.ascender = ttf["hhea"].ascent
        ufo.info.descender = ttf["hhea"].descent
        ufo.info.capHeight = ttf["OS/2"].sCapHeight
        ufo.info.xHeight = ttf["OS/2"].sxHeight
        ufo.info.openTypeHheaLineGap = ttf["hhea"].lineGap
        ufo.info.openTypeHheaAscender = ttf["hhea"].ascent
        ufo.info.openTypeHheaDescender = ttf["hhea"].descent
        ufo.info.openTypeOS2WinAscent = ttf["OS/2"].usWinAscent
        ufo.info.openTypeOS2WinDescent = ttf["OS/2"].usWinDescent
        ufo.info.openTypeOS2Selection = [7]
        ufo.info.openTypeOS2Type = []  # Installable embedding (fsType 0).
        ufo.info.openTypeGaspRangeRecords = [
            {
                "rangeMaxPPEM": ppem,
                "rangeGaspBehavior": [bit for bit in range(4) if flags & (1 << bit)],
            }
            for ppem, flags in ttf["gasp"].gaspRange.items()
        ]
        ufo.info.openTypeOS2VendorID = ttf["OS/2"].achVendID
        ufo.info.openTypeOS2CodePageRanges = sorted(ttf["OS/2"].getCodePageRanges())
        ufo.info.openTypeOS2Panose = list(vars(ttf["OS/2"].panose).values())
        ufo.info.openTypeOS2TypoAscender = ttf["OS/2"].sTypoAscender
        ufo.info.openTypeOS2TypoDescender = ttf["OS/2"].sTypoDescender
        ufo.info.openTypeOS2TypoLineGap = ttf["OS/2"].sTypoLineGap
        ufo.info.openTypeOS2WeightClass = WEIGHT_CLASSES[weight]
        ufo.info.openTypeOS2WidthClass = ttf["OS/2"].usWidthClass
        ufo.info.postscriptIsFixedPitch = True

        for attribute, name_id in (
            ("copyright", 0),
            ("openTypeNameVersion", 5),
            ("trademark", 7),
            ("openTypeNameManufacturer", 8),
            ("openTypeNameDesigner", 9),
            ("openTypeNameManufacturerURL", 11),
            ("openTypeNameDesignerURL", 12),
            ("openTypeNameLicense", 13),
            ("openTypeNameLicenseURL", 14),
        ):
            _copy_name(ttf, ufo, attribute, name_id)

        glyph_order = ttf.getGlyphOrder()
        if set(glyph_order) != definition_by_name.keys() or any(
            ttf.getBestCmap().get(g.codepoint) != g.name
            for g in definitions if g.codepoint is not None
        ):
            raise ValueError(f"Stale glyph set in {ttf_path}. Run scripts/build_fonts.py first.")
        ufo.lib["public.glyphOrder"] = glyph_order
        unicode_by_glyph: dict[str, list[int]] = defaultdict(list)
        for codepoint, glyph_name in ttf.getBestCmap().items():
            unicode_by_glyph[glyph_name].append(codepoint)

        glyph_set = ttf.getGlyphSet()
        for glyph_name in glyph_order:
            target_glyph = ufo.newGlyph(glyph_name)
            target_glyph.width = ttf["hmtx"].metrics[glyph_name][0]
            target_glyph.unicodes = unicode_by_glyph[glyph_name]
            pen = target_glyph.getPen()
            if glyph_name not in outlines:
                # Preserve composite letter references and whitespace.
                glyph_set[glyph_name].draw(pen)
            for path in outlines.get(glyph_name, ()):
                pen.moveTo(path[0])
                for point in path[1:]:
                    pen.lineTo(point)
                pen.closePath()

        open_type_categories: dict[str, str] = {}
        for glyph in ufo:
            definition = definition_by_name.get(glyph.name)
            if definition is None:
                continue
            for anchor_name, (x, y) in definition.render_anchors().items():
                glyph.appendAnchor(Anchor(x=x, y=y, name=anchor_name))
            if definition.mark_class and definition.mark_anchor:
                x, y = definition.mark_anchor
                glyph.appendAnchor(
                    Anchor(x=x, y=y, name=f"_{definition.mark_class}")
                )
                open_type_categories[glyph.name] = "mark"

        if open_type_categories:
            ufo.lib["public.openTypeCategories"] = open_type_categories
        # Fontmake generates mark positioning from the interpolated anchors.
        ufo.features.text = _layout_feature_text(definitions, include_mark=False) or ""
        ufo.save(ufo_path, overwrite=True)
    finally:
        ttf.close()


def _add_instances(source_path: Path) -> None:
    source = glyphsLib.load(source_path)
    version_major, version_minor = VERSION.split(".", maxsplit=1)
    source.versionMajor = int(version_major)
    source.versionMinor = int(version_minor)
    source.instances = []

    master_ids: dict[str, str] = {}
    for master in source.masters:
        stable_id = str(
            uuid.uuid5(
                uuid.NAMESPACE_URL,
                f"https://github.com/PavloKilko/KibernetykMono/master/{master.name}",
            )
        ).upper()
        master_ids[master.id] = stable_id
        master.id = stable_id

    for glyph in source.glyphs:
        for layer in glyph.layers:
            layer.layerId = master_ids.get(layer.layerId, layer.layerId)
            layer.associatedMasterId = master_ids.get(
                layer.associatedMasterId,
                layer.associatedMasterId,
            )

    for weight, weight_class in WEIGHT_CLASSES.items():
        style_name = WEIGHT_STYLE_NAMES[weight]
        instance = GSInstance()
        instance.name = style_name
        instance.weight = style_name
        instance.weightValue = weight_class
        postscript_name = f"KibernetykMono-{style_name}"
        instance.customParameters["postscriptFontName"] = postscript_name
        instance.customParameters["uniqueID"] = f"{VERSION};NONE;{postscript_name}"
        instance.customParameters["preferredFamilyName"] = "Kibernetyk Mono"
        instance.customParameters["preferredSubfamilyName"] = style_name
        instance.customParameters["weightClass"] = weight_class
        instance.customParameters["widthClass"] = 5
        if weight == "bold":
            instance.isBold = True
            instance.linkStyle = "Regular"
        source.instances.append(instance)

    source.save(source_path)


def main(arguments: Sequence[str] | None = None) -> int:
    options = _arguments(arguments)
    options.output.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="kibernetyk-sources-") as directory:
        temporary_directory = Path(directory)
        ufo_paths: list[Path] = []
        masters = {w: GLYPH_REGISTRY.build(WEIGHT_WIDTHS[w]) for w in MASTER_WEIGHTS}
        outlines = _master_outlines(masters)
        for weight in MASTER_WEIGHTS:
            style_name = WEIGHT_STYLE_NAMES[weight]
            # A standalone export must work from the Python designs alone.
            ttf_path = (
                options.font_dir or temporary_directory
            ) / f"KibernetykMono-{style_name}.ttf"
            if options.font_dir is None:
                build_ttf(masters[weight], ttf_path, weight, rounded=False)
            elif not ttf_path.is_file():
                raise FileNotFoundError(f"Missing canonical font: {ttf_path}")
            ufo_path = temporary_directory / f"KibernetykMono-{style_name}.ufo"
            _export_ufo(ttf_path, ufo_path, weight, masters[weight], outlines[weight])
            ufo_paths.append(ufo_path)

        subprocess.run(
            [
                sys.executable,
                "-m",
                "glyphsLib",
                "ufo2glyphs",
                "--output-path",
                str(options.output),
                *(str(path) for path in ufo_paths),
            ],
            check=True,
        )

    _add_instances(options.output)
    print(f"Glyphs source: {options.output}")

    # Export the finalized axis, instances, and layout data the same way
    # Fontmake reads the Glyphs file. These UFOs are part of the source tree.
    result = glyphsLib.build_masters(
        options.output,
        master_dir=options.output.parent,
        designspace_path=options.output.with_suffix(".designspace"),
        ufo_module=ufoLib2,
        store_editor_state=False,
        write_skipexportglyphs=True,
        minimal=True,
    )
    print(f"Designspace: {result.designspace_path}")
    for filename in result.ufos:
        print(f"UFO master: {options.output.parent / filename}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

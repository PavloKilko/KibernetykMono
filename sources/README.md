# Font source

The Python sources in `kibernetyk_mono_font_builder/` generate three masters (Thin, Regular, and Bold) and define seven static instances. `KibernetykMono.glyphs` contains the masters and instances in one file. `KibernetykMono.designspace` uses the three `.ufo` directories for the Google Fonts build.

Regenerate the sources from the repository root with the build environment active.

```sh
python scripts/export_glyphs_source.py
```

Build all seven TTFs from the UFO masters.

```sh
fontmake -m sources/KibernetykMono.designspace -o ttf -i \
  --check-compatibility --overlaps-backend pathops --output-dir build/ufo
```

Build all seven TTFs from the Glyphs file.

```sh
./sources/build.sh build/glyphs
```

# Kibernetyk Mono

[Download Kibernetyk Mono](https://github.com/PavloKilko/KibernetykMono/releases/latest) • [Typeface microsite](https://pavlokilko.github.io/KibernetykMono) ↗️

Kibernetyk Mono is a geometric monospace typeface inspired by the pioneering
spirit of the Ukrainian Cybernetics School. Its rigid, pared-back letterforms
recall early mainframe programming interfaces and the ink-stamped texture of fax
transmissions. It is drawn from points and lines for clean code, dense data,
and the infrastructure that holds them together. The family includes seven
weights with Latin, Cyrillic and Vietnamese support.

![Kibernetyk Mono glyphs and seven font weights](./assets/readme-preview.svg)

## Build

### Option №1: use Shell build script.

Build all seven release TTFs from the editable Glyphs source:

```sh
./sources/build.sh
```

The fonts are written to `fonts/ttf/`.

### Option №2: use Python build script.

Create and activate the Conda environment:

```sh
conda env create -f environment.yml
conda activate font-builder
```

To build all seven raw TTFs and a versioned release ZIP run:

```sh
python scripts/build_fonts.py
```

The TTFs are written to `fonts/ttf/`, and the ZIP archive to `dist/`.

For an individual procedural development build, run:

```sh
python -m kibernetyk_mono_font_builder build
```

The font is written to `build/regular/KibernetykMono-Regular.ttf`. To build a
different weight, pass `--weight` with one of `thin`, `extralight`, `light`,
`regular`, `medium`, `semibold`, or `bold`.

## AI tool disclosure

Kibernetyk Mono’s letterforms, glyph designs, and visual design decisions 
were created by The Kibernetyk Mono Project Authors (see [`AUTHORS.txt`](./AUTHORS.txt)).

OpenAI Codex was used as a software-development assistant to implement specifications
provided by The Kibernetyk Mono Project Authors (see [`AUTHORS.txt`](./AUTHORS.txt)), including 
geometric calculations and optical compensation, build tooling, OpenType configuration, 
metadata validation, testing, and repository maintenance.

AI was not used to originate glyph designs, letterforms, or visual concepts. 
All design decisions and resulting changes were directed, reviewed, 
and approved by The Kibernetyk Mono Project Authors (see [`AUTHORS.txt`](./AUTHORS.txt)), 
the project’s sole human author and copyright holder.

## License

Kibernetyk Mono is licensed under the SIL Open Font License, Version 1.1. See [`OFL.txt`](./OFL.txt).

### Distribution & Packaging

You are free to package, distribute, or include this font in package repositories 
(such as Linux package managers, Fontsource/NPM, Homebrew, etc.). 

If you package Kibernetyk Mono, please link to this repository as the upstream source. 
Let us know through an issue or pull request so we can link to your package here.
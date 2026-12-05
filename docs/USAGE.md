# Usage

Run commands from the repository root with the Python bootstrap. Example modules write
into `_temp/`. Choose a complete figure generator from
[Genetics](../illustrations/genetics/README.md) or
[Biotechnology](../illustrations/biotech/README.md). Pass an explicit output path or directory
to preview changes. For example:

```sh
source source_me.sh && python3 -m illustrations.genetics.meiosis_assortment.seed_cross \
  _temp/seed_cross.drawn.svg
source source_me.sh && python3 -m illustrations.biotech.proteomics.western_detection \
  _temp/western_detection.drawn.svg
```

Review the finished SVG and copy it into the project that will use it. Keep SVG titles,
descriptions, and credits with the figure. Install the bundled fonts on rendering
systems for faithful display of live text. [INSTALL.md](INSTALL.md)

## Build the gallery

The [gallery index](../gallery/index.webp) shows the available component illustrations.
To rebuild editable SVGs and rendered WebP previews into a scratch directory, run:

```sh
source source_me.sh && MPLCONFIGDIR="$PWD/_temp/mplconfig" \
  python3 -m svg_tools.examples.build_gallery --output-dir _temp/gallery
```

Omit `--output-dir` when refreshing the project's checked-in [gallery/](../gallery/).
The gallery builder uses `rsvg-convert`. Review the individual previews and index
after a drawing change.

## Normalize a viewport

Use an SVG with a static, absolute viewport and install `rsvg-convert`. The first
command reports proposed changes. Pass `--write` to update the file.

```sh
source source_me.sh && python3 -m svg_tools.normalize_svg _temp/seed_cross.drawn.svg
source source_me.sh && python3 -m svg_tools.normalize_svg --write _temp/seed_cross.drawn.svg
```

The normalizer removes a plain canvas-sized background and fits the viewport around
the painted content. The default padding is 10 SVG units when available. Use
`--padding` to set it explicitly. Text, shapes and internal fills stay editable.
In a recipe using `drawing.write_svg()`, set `crop=True` to normalize before saving.

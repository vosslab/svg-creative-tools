# Usage

## Ask an agent to draw

Open this repository in your coding agent or share the README link. Describe the subject,
where the SVG will be used, and any labels or source material it should preserve.

> Use this repository to draw an unreplicated chromosome next to a replicated chromosome
> for an introductory genetics slide. Label the centromere and the sister chromatids.
> Save an editable SVG and show me a rendered preview.

## Run a recipe yourself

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

Render a preview and inspect it at the size where the figure will appear.

```sh
rsvg-convert --width 1200 --background-color white --output _temp/seed_cross.png \
  _temp/seed_cross.drawn.svg
rsvg-convert --width 1200 --background-color white --output _temp/western_detection.png \
  _temp/western_detection.drawn.svg
```

<!-- screenshots:begin (managed by screenshot-docs) -->
![Dihybrid cross grid showing seed color and shape in a 9 to 3 to 3 to 1 ratio](screenshots/seed_cross.webp)
![Western blot schematic showing antibodies linking a target protein to an enzyme-driven signal](screenshots/western_detection.webp)
<!-- screenshots:end -->

Copy the finished SVG into the project that will use it. Keep SVG titles, descriptions, and
credits with the figure. Install the bundled fonts on rendering systems for faithful display
of live text. [INSTALL.md](INSTALL.md)

## Find sources and outputs

- [svg_tools/](../svg_tools/) contains reusable drawing code.
- [svg_tools/examples/](../svg_tools/examples/) contains runnable component demos.
- [illustrations/](../illustrations/) groups complete figure recipes by course and subject.
  Python modules draw the figures. Nearby templates, source artwork, and data files supply inputs.
- [gallery/](../gallery/) contains checked-in SVG specimens and WebP previews. Use `_temp/`
  for scratch outputs and renders while editing.

Filename suffixes are hints. `.drawn.svg` commonly marks a drawing, `.plot.svg` a plot,
`.image.svg` a figure with embedded imagery, and `.svg.in` a template. Some `.drawn.svg` files
are recipe inputs, such as the [centromere positions template](../illustrations/genetics/karyotypes/templates/centromere_positions.drawn.svg).
Check the recipe to see which files it reads and where it writes.

## Build the gallery

Browse the [themed gallery](../gallery/README.md) for previews, editable SVGs, and recipe links.
The gallery builder's `EXAMPLES` list defines which demos it runs. The builder writes an editable
SVG and a white-background WebP preview for each demo, plus the original contact sheet.
[build_gallery.py](../svg_tools/examples/build_gallery.py)

Build into a scratch directory before refreshing the checked-in gallery.

```sh
source source_me.sh && MPLCONFIGDIR="$PWD/_temp/mplconfig" \
  python3 -m svg_tools.examples.build_gallery --output-dir _temp/gallery
```

Omit `--output-dir` when refreshing the project's checked-in [gallery/](../gallery/).
The gallery builder uses `rsvg-convert`. Review the individual previews after a drawing change.

Four files have separate origins from the gallery build. The earlier specimen is
[chromosome_tool.drawn.svg](../gallery/chromosome_tool.drawn.svg). The separately generated
chromosome 7 specimen is [chromosome_tool_v2.drawn.svg](../gallery/chromosome_tool_v2.drawn.svg).
The historical comparison images are [before_after_gallery.webp](../gallery/before_after_gallery.webp)
and [before_after_details.webp](../gallery/before_after_details.webp). To regenerate the chromosome 7
specimen in scratch, use its own recipe. [chromosome_examples.py](../svg_tools/chromosome_examples.py)

```sh
source source_me.sh && python3 -m svg_tools.chromosome_examples _temp/chromosome_tool_v2.drawn.svg
```

## Normalize a viewport

Use a regular `.drawn.svg` file containing static, self-contained artwork with no
image elements and a finite `viewBox` with positive dimensions. If the root declares both `width`
and `height`, use positive absolute lengths with the same aspect ratio as the
`viewBox`. Install librsvg for `rsvg-convert`.
The first command reports proposed changes. Pass `--write` to update the file.

```sh
source source_me.sh && python3 -m svg_tools.normalize_svg _temp/seed_cross.drawn.svg
source source_me.sh && python3 -m svg_tools.normalize_svg --write _temp/seed_cross.drawn.svg
```

The normalizer removes a plain canvas-sized background and fits the viewport around
the painted content. The default padding is 10 SVG units when available. Use
`--padding` to set it explicitly. Text, shapes and internal fills stay editable.
In a recipe using `drawing.write_svg()`, set `crop=True` to normalize before saving to a
`.drawn.svg` output path.

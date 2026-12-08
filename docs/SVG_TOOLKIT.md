# SVG toolkit capability catalogue

Use `svg_tools` to draw scientific illustrations as static SVGs. Start with the
[gallery](../gallery/README.md) and the [cookbook](SVG_TOOLKIT_COOKBOOK.md) for complete
compositions. Follow [SVG_VISUAL_STYLE.md](SVG_VISUAL_STYLE.md) for original geometry,
line hierarchy, color, and provenance. The author supplies geometry, labels, data and
relationships.

![A flowchart using signal strength to activate or pause a response](../gallery/annotations.webp)

## Choose a starting point

| Task | Use | Runnable example module |
| --- | --- | --- |
| Place, align and group repeated parts | `svg_tools.parts` | `placement` |
| Labels, scripts, wrapping and source text | `text` | `text_labels`, `styled_text` |
| Compose an existing static SVG | `svg_import.import_svg` | `svg_composition` |
| Search for general icons | `icons.search_icons`, `icon` | `icons` |
| Process, decision and relationship arrows | `annotations.box`, `connector` | `annotations` |
| Place objects along a path | `curves.sample_curve` | `curve_samples` |
| Membranes and receptor signaling | `signaling` | `membranes`, `proteins`, `signaling` |
| Cells and organelles | `svg_tools.cells`, `svg_tools.organelles.parts` | `cells`, `organelles`, `illustrations.genetics.tetrads.yeast_mating` |
| Chromosomes, rearrangements and gene tracks | `chromosomes.models`, `chromosomes.renderer`, `gene_tracks` | `svg_tools.chromosomes.examples`, `placement`, `gene_features` |
| Animate authored SVG frames | `animation.write_webp`, `animation.write_preview` | `illustrations.genetics.chromosome_review.c66_robertsonian_fusion` |
| Binding and detection | `binding` | `binding`, `illustrations.biotech.proteomics.western_detection` |
| Seed and flower phenotypes | `phenotypes` | `phenotypes`, `illustrations.genetics.meiosis_assortment.seed_cross` |
| Data plots | `plots` with Matplotlib | `plots`, `illustrations.genetics.genome_composition.genome_composition` |
| Array workflow | icons and annotations | `illustrations.genetics.deletions.array_comparison` |
| Schematic equipment | `drawing.project`, `cuboid`, `cylinder` | [equipment instructions](../svg_tools/README.md#constructing-equipment) |

Run an example from the repository root. Prefix a short module name from the table
with `svg_tools.examples.` and use a fully qualified recipe name as written.

```sh
source source_me.sh && python3 -m svg_tools.examples.placement
```

Component examples write into `_temp/` by default. For larger compositions, see
[Genetics](../illustrations/genetics/README.md) and
[Biotechnology](../illustrations/biotech/README.md).
The [gallery builder](../svg_tools/examples/build_gallery.py) writes SVG artwork and
preview WebPs.

## Name and place recipes

Keep reusable drawing functions in `svg_tools/`, runnable component examples in
`svg_tools/examples/`, and complete figure generators in
`illustrations/<course>/<subject>/`. Name a single recipe
`<subject>_recipe.py` and a related collection `<subject>_recipes.py`. Use `make_<subject>.py`
for a command that generates assets and `render_<subject>.py` for format conversion.
Keep output paths explicit in composition recipes.

For animation recipes, yield `(SVG fragment, duration in milliseconds)` pairs. Pass them to
`animation.write_webp()` with an explicit output path, canvas width, and canvas height. Use
`animation.write_preview()` with the selected frames to review key poses on one sheet.

Use the recipe docstring to explain the figure's purpose, data source, and schematic
choices. Keep structured data in JSON or TSV. Reference separately stored SVG source art
by relative path and preserve its provenance.

## Compose parts

Use `lxml.etree` for XML construction and the shared writer for complete figures.
The writer uses the default SVG namespace and the standard `xlink` prefix.

`SvgPart(fragment, bounds, anchors)` contains SVG markup, conservative painted bounds
`(xmin, ymin, xmax, ymax)`, and named `(x, y)` attachment points in local coordinates.
Inspect `part.bounds` and `part.anchors` before positioning. Anchors can lie outside bounds;
bounds are conservative, and font fallback or imported viewport clipping requires visual review.
Many biological parts are centered on `(0, 0)`, whereas gene tracks and imported viewports use
other origins. Consult their examples and anchors rather than assuming all origins match.

- `transform(part, x=0, y=0, rotation=0, scale=1)` scales, rotates in degrees around the
  local origin, then translates; it returns updated bounds and anchors. Scale must be positive.
- `place_anchor(part, anchor, point, rotation=0)` rotates the part and places its named
  anchor at the requested point. Use it to align contact points on separate parts.
- `align(parts, edge, coordinate)` accepts `left`, `right`, `top`, `bottom`, `center_x` or
  `center_y`; alignment uses painted bounds.
- `distribute(parts, axis, gap)` spaces bounds in input order along `x` or `y`, with a positive
  gap; the first part stays in place.
- `group({'name': part, ...})` combines bounds and namespaces fragment IDs. Anchors become
  `name.anchor`; group names are XML-safe identifiers without dots.
- `drawing.write_svg(path, width, height, title, description, body)` wraps trusted fragment
  markup in a complete SVG. Provide positive dimensions and a canvas that includes the painted
  bounds and a small margin. Create the output directory before calling the writer. It removes plain white viewport rectangles to reveal the surrounding background. XML is checked before writing; this is not a sanitizer.
- `drawing.remove_canvas_background(root)` applies the same cleanup to legacy SVG trees before
  serialization or an authored viewport crop. Local white structures and panels retain their fills.
  Fit crops to actual content; the helper does not infer drawing bounds or rearrange a figure.

For a one-off feature, author a trusted SVG fragment and construct `SvgPart(fragment, bounds,
anchors)` directly. Supply bounds that cover its stroke and text and meaningful anchors; then
use the same transforms and grouping. Choose unique IDs, or use grouping to namespace instances.
This escape hatch keeps unusual source-specific geometry and relationships explicit.

## Text and reconstruction

`text.label(x, y, value, size=..., color=...)` returns measured live text with its baseline
at `(x, y)`. Its `baseline`, `start`, `end` and `center` anchors support positioning.
`text.measure_text` returns relative bounds. `TextRun(text, bold=False, italic=False, color=None,
script=None)` supports `sub` and `super`; `styled_label` makes one line and `wrapped_text`
wraps runs at word boundaries. Supply `width` and optionally `height`; it raises `ValueError`
when text cannot fit, so enlarge the available area or revise placement and review the result.

The `normal` role uses Atkinson Hyperlegible Next; `sequence` uses Mono for aligned sequences.
Measurements use bundled font files. Install the corresponding fonts for the renderer because the SVG declares font families
without embedding the fonts. Missing glyphs receive
fallback allowance, but actual fallback metrics can exceed it. Inspect rendered text at intended
display size. See [INSTALL.md](INSTALL.md) for font setup.

For an existing SVG, `text.extract_text(path)` returns `labels` with text and literal `x`, `y`,
and `id` attributes plus an `unavailable` report. Coordinates are not transformed; raster images
and outlined paths may contain words that cannot be recovered as text. Inspect the source image
and its original context. Record all words, values, categories, order, contacts, directions and
relationships; preserve them when composing the replacement. Compare source and replacement,
then render at the intended display size and inspect legibility, clipping and biological meaning.

## API reference by subject

Import modules by their full paths.

```python
import svg_tools.cells
import svg_tools.parts
import svg_tools.organelles.parts
```

Width, height, length and size are drawing units. Choose colors that convey meaning or identity
consistently across related figures.

- `annotations.box(label, width, height, fill, shape='process', ...)` accepts a string or a
  `list[svg_tools.text.TextRun]` for a styled label, centers a process box or `shape='decision'`
  diamond at the origin, and rejects labels that do not fit. `connector(points,
  kind='activation', ...)` follows authored points; kinds also include `inhibition`, `binding`,
  `indirect`, `bracket`, and `callout`. Label branches separately.
- `annotations.curved_connector(path_d, ...)` draws an arrow along an authored path.
  `annotations.feature_callout` combines a measured label bubble and arrows to caller-supplied targets.
- `curves.sample_curve(path_d, spacing=...)` returns `(x, y, tangent_degrees)` at regular path
  distances; the endpoint appears only when it falls on a spacing interval.
- `curves.distance_at_coordinate(path, coordinate, axis=...)` finds the arc distance at a
  unique `x` or `y` coordinate on a path that progresses along that axis.
- `signaling.membrane(path_d, spacing=..., thickness=..., color=..., gaps=())` samples an open
  centerline. Gaps are inclusive distance intervals; allow head and stroke clearance. Side and
  midpoint anchors remain defined even in a gap. `protein(width=..., height=..., color=...,
  kind='globular', activity=None)` also accepts `kinase` and `active`/`inactive` states. An
  activity state draws a visible label and symbol included in the part's bounds; inspect those
  bounds when placing other labels and avoid adding a duplicate activity label.
  `ligand` and `receptor` take width, height and color. The receptor membrane plane is local
  `y=0`. `phosphate(part, site='modification', site_label=None, radius=10)` attaches to a
  named anchor independently of activity; activity is not inferred from phosphorylation.
- `svg_tools.cells.cell_envelope(kind=..., width=..., height=..., color=..., wall_color=None)` accepts
  `animal`, `bacterial`, `yeast`, `fused_yeast`, and `plant`; plant requires a wall color.
- `svg_tools.organelles.parts` supplies `nucleus` and `nucleolus` for separate placement. Its
  `organelle(kind=..., width=..., height=..., color=...)` accepts `mitochondrion`,
  `chloroplast`, `er`, `rough_er`, `smooth_er`, `golgi`, `lysosome`, `vesicle`,
  `central_vacuole`, `contractile_vacuole`, `digestive_vacuole`, `peroxisome`,
  `nucleolus`, and `flagellum`.
  Use `er` for generic connected cisternae, `rough_er` for stacked sheets with cytosolic
  ribosomes, and `smooth_er` for branching, ribosome-free tubules. Vacuole contents are
  context-dependent. The peroxisome crystalloid depicts the rat-liver example. The flagellum
  shows a eukaryotic membrane-bound axoneme with a typical 9+2 section and basal body. Compose
  lysosome and vesicle contents in the calling recipe. Cardinal boundary anchors exclude stroke.
  [ORGANELLE_REFERENCES.md](ORGANELLE_REFERENCES.md)
- `binding.antibody`, `antigen`, and `enzyme_tag` each take keyword width, height and color.
  Antibody exposes `Fab_left`, `Fab_right`, and `Fc`; antigen and enzyme tag expose cardinal
  contact anchors. Author actual contacts, labels and ordering.
- `phenotypes.seed(size=..., color=..., shape='round')` also accepts `wrinkled`.
  `flower(size=..., color=..., petals=5)` is a generic radial wildflower, not pea anatomy.
  Place and count individual parts explicitly.
- `chromosomes.models` defines `Segment` and `Chromosome` and supplies `delete_segments`,
  `reciprocal_translocation`, and `read_cytobands`. `chromosomes.renderer` supplies
  `render_chromosome_layout`, `chromosome_part`, `chromosome_path_part` for authored curved
  single chromatids, and `centromere_part` for source-known loci.
- `gene_tracks.gene_track_part` adapts exon/intron tracks. `gene_feature_part`,
  `landmark_part`, and `operon_part` compose supplied directions and offsets. The detailed
  [chromosome and gene-track reference](../svg_tools/README.md#chromosome-drawing-tool)
  documents sizes, boundaries, source maps and rearrangement limits.
- `chromosomes.renderer.render_path(..., directional_textures=(DirectionalTexture(start, stop, color),))`
  paints subtle chevrons from `start` toward `stop`. Import `DirectionalTexture` from
  `chromosomes.surface`. Distances are display arc units from
  the start of the path. Set `phase` to carry the pattern across a cropped drawing.
- `svg_import.import_svg(markup, name=..., size=None)` imports supported static SVG markup;
  `size` sets width and bounds are the clipped viewport, not tight paint bounds. Use distinct
  names or `group` for repeated instances. The parser disables entity expansion and external
  resource loading. Raster artists and unsupported SVG features are
  rejected; consult [the importer](../svg_tools/svg_import.py) and example for its scope.
- `icons.search_icons(query)` searches the bundled Font Awesome Free solid icon names;
  `icons.icon(name, size=..., color=...)` loads one SVG, retaining its attribution comment.
  Icons are filled shapes; `size` sets
  their width and preserves the original aspect ratio.
- `plots.plot_style(color='#24578f')` scopes Matplotlib styling; `figure_to_part(figure,
  name=..., size=None)` imports the caller's vector figure without closing it or changing its
  data. Export uses a transparent, content-fitted canvas with a small margin. Supply the values
  and axes yourself; inspect labels and any clipping.

Drawings are deterministic for fixed inputs and runtime dependencies. Review the SVG at
its final display size for legible text, clipping, and accurate relationships. Use
`drawing.write_svg()` to retain standard SVG and XLink namespaces through composition.

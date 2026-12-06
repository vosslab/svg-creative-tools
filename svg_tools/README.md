# SVG drawing helpers

See [SVG_TOOLKIT.md](../docs/SVG_TOOLKIT.md) for the API catalogue,
[SVG_VISUAL_STYLE.md](../docs/SVG_VISUAL_STYLE.md) for drawing conventions, and the
[gallery](../gallery/README.md) for examples.

![An operon with forward and reverse genes and two exon tracks](../gallery/gene_features.webp)

[drawing.py](drawing.py) provides small SVG fragments and a complete SVG writer.

- `text(x, y, value, *, size, color, anchor="middle", font="Arial, sans-serif")` returns a text fragment.
- `line(x1, y1, x2, y2, *, color, width=3, dash="")` returns a round-ended line fragment.
- `write_svg(path, width, height, title, description, body)` wraps trusted markup in a
  complete SVG with a matching `viewBox`, accessible title, and description.

Pass plain strings for labels and metadata. The writer escapes XML syntax and represents
Unicode with numeric character references. It reserves the IDs `title` and `desc` for
document metadata and validates the markup before writing.

## Constructing equipment

Three additional functions support the demonstrated cutaway electrophoresis chamber and pipette:

- `project(x, y, z)` returns `(x + 0.46*y, -0.36*y - z)`. Coordinates are schematic drawing
  units: x points right, y recedes up-right, and z points up. This fixed parallel oblique
  projection keeps depth edges parallel. Translate the enclosing SVG group to position the object.
- `cuboid(name, x, y, z, width, depth, height, *, colors, stroke, stroke_width=2)` builds
  the front, right and top faces from a lower-front-left corner.
- `cylinder(name, x, y, z, radius, height, *, colors, stroke, stroke_width=2, top_radius=None)`
  builds an upright circular part from its bottom center. Give a different `top_radius` for a
  tapered barrel, nozzle or tip. Its circular cap lies in the same projected XY plane as box tops.

Both solid functions return a group with `name` as its ID. Supply a unique ID, a
`(top, front, right)` three-value palette and an outline color. Attributes are XML-escaped.
Sizes must be finite and positive; origins must be finite and stroke widths nonnegative.
The cylinder side is a sampled schematic surface suitable for the demonstrated upright pipette
and terminal proportions. These helpers do not resolve intersections or hide other objects:
the recipe owns draw order, cutaways, transparency, materials and labels.

For example, the same coordinate system places a terminal beside a shallow tray:

```python
body = '<g transform="translate(30 180)">'
body += svg_tools.drawing.cuboid(
	"tray", 0, 0, 0, 200, 100, 12,
	colors=("#EDF8FC", "#C0DCE7", "#7DAABA"), stroke="#213547",
)
body += svg_tools.drawing.cylinder(
	"terminal", 180, 80, 12, 8, 65,
	colors=("#F6F8FA", "#BC382D", "#8B2921"), stroke="#213547",
)
body += '</g>'
svg_tools.drawing.write_svg(
	"_temp/tray.svg", 300, 220, "Tray and terminal",
	"Projected construction example in schematic units, not to scale.", body,
)
```

Use `project()` for local wells, buffer surfaces and electrode lines that must align with the
solids. Choose colors for each figure's meaning; the example palette is not a universal default.
The apparatus recipe and 1200/320-pixel review renders live in the local scratch directory
`_temp/svg_creative_refinements/construction/`. Treat the dimensions as schematic.

## Chromosome drawing tool

For source-addressed loci and centromeres, material operations, and poses from shape points,
start with [CHROMOSOME_ENGINE.md](../docs/CHROMOSOME_ENGINE.md).

The [chromosome models](chromosomes/models.py) represent schematic segments and source-backed
cytobands. The [renderer](chromosomes/renderer.py) draws straight, curved, condensed, and paired
forms. Follow the shared chromosome style in
[SVG_VISUAL_STYLE.md](../docs/SVG_VISUAL_STYLE.md#chromosome-family-authority):
BPQ black body outlines, modestly rounded gray ends, gene labels, and labelable rectangular
centromeres. Production recipes compose shared bodies rather than defining silhouettes. Segment
colors retain source identity throughout a composition.

```python
import pathlib

import svg_tools.drawing
import svg_tools.chromosomes.models
import svg_tools.chromosomes.renderer

pathlib.Path("_temp").mkdir(exist_ok=True)
rod = svg_tools.chromosomes.models.Chromosome((
	svg_tools.chromosomes.models.Segment("", "#00775F"),
))
layout = svg_tools.chromosomes.renderer.render_chromosome_layout(
	"plain", rod, length=300, thickness=50, texture=False,
)
svg_tools.drawing.write_svg("_temp/plain.drawn.svg", layout.width + 20, layout.height + 20,
	"Plain chromosome", "A schematic single chromatid.",
	f'<g transform="translate(10 10)">{layout.svg}</g>')
```

`Segment(label, color, length=64)` takes a six-digit hex fill and positive finite
schematic length. `Chromosome(segments, centromeres=())` keeps region order and accepts
`Centromere(after, active=True, label=None)` sites, including terminal sites. Biological
bands are explicit colored segments; the optional BPQ surface texture is decorative.

For discrete genes, use short labeled segments at their loci, with unlabeled segments
for intervening material. The shared renderer measures and centers upright text inside
each region, selects contrasting ink, and formats allele suffixes such as `rb+` or `a-`.
Source adapters can use `gene_locus_part(name, surface, center, gene)`, where `center` is
arc distance on the known `Surface` and `gene` is a `Segment` containing its label, fill
and displayed span. Gene blocks leave a cap-length of body color beside each telomere.
Pass the same `cut_ends=True` used for an internal fragment when labeling that fragment.
The full convention is
[CHROMOSOME_GENE_LABELS.md](../docs/CHROMOSOME_GENE_LABELS.md).

For a locus supplied in source drawing coordinates,
`svg_tools.chromosomes.surface.nearest_distance(path, point)` measures its arc distance on the
known chromosome centerline. Associate the locus with its chromosome explicitly;
choosing the nearest chromosome in a crossing can attach it to the wrong chromatid.

`svg_tools.chromosomes.surface.smooth_centerline(path)` supplies the same tangent-continuous centerline
used automatically by chromosome bodies and `Surface.path`. Recipes that derive band lengths,
centromeres, or gene positions from geometry use this final path for those calculations.
Already tangent-continuous paths retain their exact geometry. Keep enough space around bends
for the selected thickness; smoothing a join cannot repair an overly tight authored turn.

The shared surface follows BPQ's paint order: base colors, irregular texture, translucent
sheen, inset light/shadow, outline, and labels. Reference dimensions scale from a 30-unit
chromatid height. Straight surfaces use SVG gradients; curved surfaces sample the same
alpha function along local normals. In each clipped body span, matching texture marks share
a compound path for each color and opacity. No BPQ package is needed at runtime.

`thickness` always means one chromatid's width. Straight sisters occupy 2.2 times that
width, with a common foreground centromere belt extending beyond both outer edges.
`centromere_part(..., across=span)` covers an explicitly authored pair when the scene
owns its centerlines. Along-axis collar width remains proportional to one chromatid.

Use document-unique XML-safe names and short gene labels. Font-size
fitting is approximate: inspect the intended placement, then enlarge the drawing or revise
label placement when necessary. `chromosome_part()` accepts the same options as the layout
API below and returns an `SvgPart` with conservative painted bounds and `start`, `end`,
`center`, `boundary_N` and, when present, `centromere` anchors. Compose it with the standard
part transforms; the recipe owns biological annotations and connector meanings.

Continue the example with a known centromere after segment two:

```python
parent = svg_tools.chromosomes.models.Chromosome(tuple(
	svg_tools.chromosomes.models.Segment(letter, "#8356A8", length)
	for letter, length in zip("ABCDE", (70, 90, 60, 80, 100))
), (svg_tools.chromosomes.models.Centromere(2),))
shorter = svg_tools.chromosomes.models.delete_segments(parent, 3, 4)
deleted = svg_tools.chromosomes.renderer.chromosome_part(
	"deleted", shorter, junctions=(3,),
)
other = svg_tools.chromosomes.models.Chromosome(tuple(
	svg_tools.chromosomes.models.Segment(letter, "#3479A8") for letter in "MNOPQ"
), (svg_tools.chromosomes.models.Centromere(2),))
product_a, product_b = svg_tools.chromosomes.models.reciprocal_translocation(parent, 3, other, 3)
```

`render_chromosome_layout()` and `chromosome_part()` create straight forms. Their centromeres
are pale, dark-outlined rounded rectangles. `sister_chromatid_parts()` takes two independently
specified chromatid models and centerlines. `condensed_chromosome_part()` produces a compact
state without removing material. Segment anchors report local positions for recipe annotations.

Deletion removes a half-open internal range and does not cross a centromere. Reciprocal
translocation exchanges right tails distal to supplied sites. These bounded operations do not
mutate their inputs and are not a general rearrangement simulator.

Render physical before/after models with `length=None`, equal thickness and one common
enclosing scale. Independently stretching products to the same length would conceal a deletion.
An aligned evidence track may retain a labeled reference gap; that gap is not chromosome
material. Explicit length is useful for standalone placement. Recipes own cut arrows, join annotations and biological labels.

### Curved chromatid bodies

Use `svg_tools.chromosomes.renderer.chromosome_path_part(name, chromosome, path_d, *, thickness=28,
closed=False, cut_ends=False, labels=True)` for a single authored curved chromatid. It follows
the centerline with constant-width SVG strokes; thickness is per chromatid. Segment lengths
give relative arc spans along one continuous centerline; source colors and local band boundaries
follow the segments.

```python
curved = svg_tools.chromosomes.renderer.chromosome_path_part(
	"curved", parent, "M 30 90 C 120 10 210 170 300 90", thickness=28,
)
svg_tools.drawing.write_svg("_temp/curved.drawn.svg", 340, 190,
	"Curved chromatid", "One schematic chromatid with source-ordered segments.", curved.fragment)
```

Anchors include `boundary_N`, `segment_N` midpoints and `center`, plus `start`/`end` on open
paths and centromere anchors when present. Keep labels upright and inspect their clearance along
bends. `cut_ends=True` makes flat ends for internal fragments. `closed=True` requires a closed
path and an acentric model; it omits terminal caps and `start`/`end` anchors and cannot combine
with `cut_ends`. Open/closed path geometry must agree with the flag. Recipes own the bends,
spacing, crossing order, pairing and biological claims; the helper does not infer crossover
mechanisms or turn separate homologs into sisters. Use the straight layout API for parallel sisters and source cytoband maps.

Write completed artifacts with `svg_tools.drawing.write_svg()` so the normal SVG and XLink
namespaces survive XML composition.

### Named cytobands

Load the bundled 44-row UCSC hg38 chromosome 7 map from the repository root:

```python
model, records = svg_tools.chromosomes.models.read_cytobands(
	pathlib.Path("svg_tools/chromosomes/data/chr7_hg38_cytobands.tsv"),
)
banded = svg_tools.chromosomes.renderer.render_chromosome_layout(
	"chr7", model, length=700, thickness=100, orientation="vertical",
	texture=False, labels=False,
)
selected = next(record for record in records if record.segment.label == "q31.2")
anchors = tuple(anchor for anchor in banded.segments if anchor.segment is selected.segment)
source_label = f"{selected.chromosome}: {selected.segment.label}"
```

The centromere is a large pale rectangle placed at the source-known boundary; it is schematic
and does not establish genomic length. Keep dense map labels outside and inspect clearance at
the actual placement size.

`texture=False` suppresses decorative BPQ stripes; the source stain fills and body
depth remain. Texture does not represent cytogenetic staining, heterochromatin,
chromosome ancestry, or gene identity. Those meanings belong to explicit colored regions.
`labels=False`
suppresses dense internal band names. Use selected anchors for external labels such as
`CFTR: 7q31.2`. Match records to anchors by Segment identity (`is`), including after deletion
or exchange; original source addresses and coordinates stay with their segments. Keep the
records alongside rearranged products. Prefix groups `q`, `q3`, `q31` and `q31.2` are recipe
annotations over these same records; preserve separate runs after rearrangement.

`Cytoband(chromosome, start, end, stain, segment)` stores original 0-based half-open coordinates;
its address is `segment.label`. The adapter accepts one full contiguous five-column UCSC map
starting at zero, with p then q arms and adjacent p/q `acen` rows. It rejects unsupported maps.
Supported stains are white `gneg`, progressively darker `gpos25/50/75/100`, lavender `acen`,
pale-blue `gvar` and teal `stalk`; the last fill does not add satellite anatomy. There is no
runtime download. Source URL, retrieval date and checksum are recorded in
[chr7_hg38_cytobands.provenance.json](chromosomes/data/chr7_hg38_cytobands.provenance.json).
The bundled intervals are approximate cytoband positions, not precise CFTR
molecular coordinates. The schematic `17q41.3` teaching exercise is not a real chromosome 17 map.

### Gene tracks and specimen

For DNA exons and introns, use the separate [gene_tracks.py](gene_tracks.py):

```python
import svg_tools.gene_tracks
import svg_tools.chromosomes.models

exons = (
	svg_tools.chromosomes.models.Segment("1", "#3479A8", 80),
	svg_tools.chromosomes.models.Segment("2", "#3479A8", 60),
	svg_tools.chromosomes.models.Segment("3", "#3479A8", 90),
)
genomic, genomic_width, exon_starts = svg_tools.gene_tracks.gene_track_svg(
	"genomic", exons, (50, 70),
)
joined, joined_width, exon_starts = svg_tools.gene_tracks.gene_track_svg("joined", exons, (0, 0))
```

`gene_track_svg(name, exons, intron_lengths, *, width=None, height=50)` requires exactly one
finite nonnegative intron length between each pair of exons. Positive introns are thin lines;
zero introns make adjacent blocks. It ignores bands and draws no chromosome caps, centromeres
or sisters. Its boundaries are exon starts plus the final exon end, unlike chromosome
inter-region boundaries. The recipe supplies molecule names and any RNA/cDNA colors; the
helper does not infer a biological process. Wrap fragments with margins as in the first example.

The [chromosome 7 specimen](../gallery/chromosome_tool_v2.drawn.svg) shows a
single chromatid, a rounded-X sister form, and a q31 close-up based on the same
44 UCSC hg38 source bands. The flat q31 ends mark the boundaries of an internal crop.
Its rounded-X centromere reflects the renderer at the time of the demonstration.
For current drawings use the rectangular centromere forms documented above.
The [earlier specimen](../gallery/chromosome_tool.drawn.svg) records the first approach
to the sister form and rearrangement examples.

The `make_banded_chromosomes_1_3(path)` recipe uses the three hg38 source TSVs
`chromosomes/data/chr1_hg38_cytobands.tsv`, `chromosomes/data/chr2_hg38_cytobands.tsv`, and
`chromosomes/data/chr3_hg38_cytobands.tsv`; portable source and retrieval details are in
[chromosomes/data/chr1_2_3_hg38_cytobands.provenance.json](chromosomes/data/chr1_2_3_hg38_cytobands.provenance.json).
Regenerate to a scratch path from the repository root:

```sh
source source_me.sh && python3 - <<'PYTHON'
import pathlib

import svg_tools.chromosomes.examples

svg_tools.chromosomes.examples.make_banded_chromosomes_1_3(
	pathlib.Path("_temp/banded_chromosomes_1_3.drawn.svg"),
)
PYTHON
```

The 187 true intervals share one genomic scale; 46 band labels, 16 region numbers, six arm
labels and three group labels are teaching selections. Caps and centromeres are schematic;
genomic spans do not establish exact physical arm ratios.

## Recipes and boundaries

The helper adapts the useful Biology Problems visual style in SVG: continuous outlined rods,
subtle terminal treatment, rectangular centromeres, segment colors, bands, and explicit joins.
Recipes own pairing, exchange, layering, telomere relationships, and all biological claims.

The durable recipe is [chromosome examples](chromosomes/examples.py). From the
repository root, use the repository bootstrap:

```bash
source source_me.sh && python3 -m svg_tools.chromosomes.examples _temp/chromosome_tool_v2.drawn.svg
```

The default destination is `gallery/chromosome_tool_v2.drawn.svg`. Pass an explicit
path to generate a scratch copy. All chromosome geometry comes from the shared helper.

## Example

Save this as `_temp/draw_example.py` and run it from the repository root with
`source source_me.sh && python3 _temp/draw_example.py`:

```python
import pathlib

import svg_tools.drawing

body = '<g id="signal">'
body += svg_tools.drawing.line(30, 65, 270, 65, color="#345B91", dash="7 6")
body += svg_tools.drawing.text(150, 40, "\u03b1 factor", size=24, color="#A43F77")
body += '</g>'
svg_tools.drawing.write_svg(
	pathlib.Path("_temp/signal.drawn.svg"), 300, 100,
	"Mating signal", "A label and line example, not a complete biological diagram.", body,
)
```

Preview with `rsvg-convert` from the repository root, keeping its output in `_temp/`:

```bash
rsvg-convert -w 900 _temp/signal.drawn.svg -o _temp/signal.png
```

Review the figure at its intended display size. See [SVG_VISUAL_STYLE.md](../docs/SVG_VISUAL_STYLE.md)
for labels and provenance, and [USAGE.md](../docs/USAGE.md) for viewport normalization.

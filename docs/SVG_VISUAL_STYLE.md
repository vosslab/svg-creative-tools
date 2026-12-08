# SVG visual style

Use clear silhouettes, recognizable anatomy, restrained depth, and readable live labels
for locally authored scientific illustrations. Judge the figure at its intended display
size. Make repeatable changes in the authored inputs or Python recipe and regenerate the
SVG. See [SVG_TOOLKIT.md](SVG_TOOLKIT.md) for the API and composition contract.

![Thirteen standalone organelle parts beside an animal cell assembled from reusable parts](../gallery/organelles.webp)

## Visual direction

Servier Medical Art is a **style reference only** for calm semi-flat 2.5D illustration: broad
color masses, soft contour changes, shallow depth, and selective internal structure. Author
all geometry locally from biological requirements. Do not import, trace, adapt, or copy Servier
paths or images. General drawing principles inform the work; external silhouettes do not
become local artwork through recoloring.

Begin with the silhouette, then add the structures that identify the subject. Use overlap and
two or three flat tones to describe volume. The characteristic anatomy should remain clear
when the shading is removed. Organic contours can be slightly asymmetric, but each deviation
should express form. Keep schematic relationships and plots geometrically direct.

### Shape and line hierarchy

For a nominal biological part whose shorter dimension is 100 drawing units:

| Element | Starting weight | Purpose |
| --- | --- | --- |
| Outer contour | 2 units; usually 1.6-2.2 | Establish the silhouette. |
| Internal anatomy | 1 unit; usually 0.8-1.2 | Explain structure without dividing the body into heavy fragments. |
| Fine optional detail | Omit if it disappears at the intended size | Protect the teaching feature from visual noise. |
| Process connector | Match nearby contour weight | Show direction or contact clearly; retain arrow meanings. |

These values are drawing defaults, not quantitative biological measurements or acceptance
thresholds. Scale contour widths from the shorter dimension, capped at 3 drawing units for
large containers, so their outlines do not overpower internal anatomy. Bake anisotropic geometry before applying a
uniform stroke where the existing implementation needs it. Preserve intentional separate
weights for small icons, data axes, sequence tracks, and other established conventions.
Use rounded caps and joins on organic contours. Retain square or crisp boundaries when they
communicate a measurement, gene interval, or diagram structure.

### Color and depth

Use the fixed hues and shade grades in
[COLOR_PALETTE.md](COLOR_PALETTE.md) for authored colors.
Keep the assignments for genes, phenotypes, chromosomes, and samples consistent across related
figures.

Use `#344651` as the shared charcoal contour and default label color where suitable against
the background. Use a base body fill plus one darker same-family plane, optionally adding a
small lighter plane. As an initial visual recipe, use about 12-18% darkening and 15-25%
lightening; adjust from rendered evidence. Native SVG opacity overlays are acceptable and
keep caller colors usable without adding a color parser. Inspect the resulting color on the
actual base fill and background.

Place light toward the upper left and shading toward the lower right. Keep tone shapes
inside the silhouette and use them to explain curvature, a fold, or a near/far surface.
A small highlight is optional. Flat explanatory boxes, gene tracks, and data plots do not
need highlights. Biological state must not depend on a decorative shine, shadow, or hue alone.

Avoid broad cast shadows, glossy spots, gradients that disguise anatomy, and texture added
only to make a blank area busy. Use a transparent SVG canvas so the surrounding background
shows through. White cells, gene regions, callout panels and photographic content retain
their own fills. Inspect fine edges on the intended surface.

### Text and composition

Use Atkinson Hyperlegible Next for labels, and Atkinson Hyperlegible Mono for
aligned sequences. The fonts are installed renderer dependencies, not embedded live fonts.
Use the existing text helpers for measurement, wrapping, gene italics, and scripts. Keep
text horizontal when possible, with a consistent visual hierarchy across related panels.
Preserve labels, values, scientific notation, ordering, and relationship meanings.

Keep the SVG focused on the artwork. Place object labels, axes, and callouts next to the
features they explain. For features that are hard to locate, use measured label bubbles and
short arrows built with the [annotation helpers](SVG_TOOLKIT.md#api-reference-by-subject).
Export each stage in a sequence as its own SVG, using a consistent scale when readers need
to compare sizes. Keep a shared legend as a separate asset when it needs to travel with the
artwork. Put stage order, arrangement, titles, captions, and exercise instructions in the
Djot slide or Markdown page. Keep the SVG's non-rendering `title` and `desc` for accessibility.

For a sequence in GitHub Flavored Markdown, use a table with a header row and put each
WebP, stage name, and caption in the same cell. Two columns keep compact stages together.
Link the preview to its full-size WebP and provide a separate link to the SVG artwork. Give
wide or dense figures their own row. Inspect the result at both desktop and phone widths.
[Genetics artwork examples](../illustrations/genetics/LOCAL_ARTWORK.md)

Fit the SVG viewport closely around its visible content, including labels, stroke widths
and arrowheads, with a small clear margin. Use the assembled parts' painted bounds or an
inspected crop in the owning recipe. Preserve meaningful space inside a diagram, such as
branching lineages. A crop changes the viewport rather than the biological geometry or scale.

## Family-specific recognition

| Family | Feature that must carry identity | Treatment |
| --- | --- | --- |
| Cells and nuclei | Cell envelope, wall where specified, and separately authored nuclear counts | Use a soft silhouette and a modest lower plane. Preserve fused yeast continuity and caller-placed contents. |
| Mitochondria | Smooth outer membrane and continuous folded inner membrane | Leave visible junctions between crista lumens and the intermembrane space, with open matrix between folds. |
| Chloroplasts | Double envelope, grana, and stroma lamellae | Join selected thylakoid layers to the lamellae and leave open stroma around the network. |
| Rough ER | Nested cisternae with cytosolic ribosomes | Build broad, irregular sheets with visible lumen openings at selected margins. Separate levels with clear cytosolic gaps and place dots only on exposed cytosolic faces. |
| Golgi apparatus | Stack of separate cisternae and nearby vesicles | Keep gaps between the curved cisternae, widen selected rims, and detach vesicle profiles from the stack. |
| Lysosomes and vesicles | One membrane around caller-defined contents | Use sparse irregular lumen marks to suggest lysosomal digestion. Leave generic transport cargo unspecified. |
| Nucleoli | Compact, membrane-free bodies | Use a fill-defined edge within the nucleus. Place each body explicitly. |
| Membranes | Two leaflets, heads outward, tails inward, deliberate gaps | Keep the bilayer readable along bends; do not obscure insertion or receptor contacts. |
| Proteins and ligands | Distinct silhouettes and binding/contact sites | Use smooth locally authored lobes and contained planes; preserve active/inactive labels and phosphorylation independence. |
| Antibodies and binding | Two Fab arms, Fc stem, correct contact topology | Round the body without moving contact anchors; show binding through contact, not mere proximity. |
| Chromosomes | Arms, centromere, homolog identity, and supplied bands | Preserve lengths, loci, bands, and segment identities; restrained tone supports the cylinder. |
| Gene tracks | Exon/intron, strand direction, and supplied offsets | Keep intervals and arrowheads crisp and flat; never make a drawing length look measured unless it is. |
| Phenotypes | Visible round/wrinkled contrast and preserved color classes | Use shape and folds before tone; generic radial flowers remain generic wildflowers. |
| Diagrams and icons | Reading order, connector semantics, and object identity | Keep boxes quiet, icons optically consistent, and labels dominant over decoration. |
| Plots | Exact values, labels, axes, units, uncertainty, and series identity | Use clean flat marks, restrained grids, and coordinated typography; no pictorial depth. |

These are drawing conventions for the existing schematic toolkit. They do not authorize new
anatomical claims, content inference, automatic organelle counts, or changed biological states.
Check the source facts whenever a visual alteration could change meaning.
See [ORGANELLE_REFERENCES.md](ORGANELLE_REFERENCES.md) for the gallery's drawing choices
and anatomical sources.

## Chromosome family authority

Use this visual convention for schematic chromosome illustrations.
Use the shared [chromosome renderer](../svg_tools/chromosomes/renderer.py) body tools for production rods,
replicated sisters, and curved chromatids. Recipes supply models, positions, labels and
relationships; they must not define their own chromosome silhouettes. Use straight layout
helpers for rods and `render_sisters()` for gently curved sister pairs. Set `straight=True`
when a measurement or a cohesin diagram calls for parallel sisters. Use the authored-path
renderers for specific bends, loops, and crossings.
Apply the Biology Problems surface polish to condensed chromosome bodies. Uncondensed chromatin, including
stringy DNA in early prophase, uses simple constant-width paths that preserve its source
geometry. Choose the surface treatment from the represented condensation state.

The inversion exercise is an exemplar for chromosome rearrangements. Saturated homologs share
the same base color and sheen. The detached interval makes the turn visible, and subtle surface
ridges and marker order both show the reversal. Equal-width marker bands keep the same locus
colors across all three views. [Inversion exercise](../illustrations/genetics/LOCAL_ARTWORK.md#trace-a-crossover)

- Use a lighter shade for the inverted interval in BPQ-style figures. Carry the shade with
  the source material through end-for-end views and crossover products.
- Draw single chromatids as mostly straight, modestly rounded rods. Replicated chromosomes
  have independently constructed, joined sisters; separate homologs remain separate objects.
  An X is not a generic replacement for every chromosome.
- Reproduce BPQ's layer order: base colors, decorative texture, sheen, inset highlights and
  shadows, outlines, then text. Scale its 30-unit reference dimensions with chromatid width.
  Body outlines are black; centromere borders are `#40474E`. Gray telomeres share the body's
  outer contour and have no separate inner outline, sheen, or texture.
- Show exposed cuts and rejoined breakpoints with a white zigzag outlined in black. If a
  fusion lies under a centromere collar, put the mark beside the collar to keep it readable.
- A centromere is a pale rounded rectangle at the source-known locus, with room for a short
  label. Paint it in front of the bodies, extending beyond both edges perpendicular to the
  chromosome. For sisters, one belt spans both bodies; its along-axis width stays modest.
- Replication preserves each chromatid's length and thickness within a comparison. Prefer
  cubic shoulders with an inflection for arms emerging from a centromere; retain authored
  loops and crossings where they communicate the biological process.
- A curved chromatid follows its authored centerline with one configurable, constant thickness.
  The shared renderer supplies continuous tangent direction at joins (G1, or C1 under
  arc-length parameterization), preserving authored join coordinates and already smooth paths.
  Prefer gradual curvature changes where practical. The recipe controls bends and crossing
  order and supplies enough room: bend radii exceed half the chromatid thickness. Genuine
  reversals and closed paths with sharp seams need authored curves. Fusion arms meet at one
  shared centromere anchor. Rectangular centromeres and terminal shapes keep their own edges.
- Carry semantic colors, loci, source band fills and segment identity through rearrangements.
  Band boundaries follow the local direction of a curved chromatid. Use the fixed palette to
  distinguish homologs and parental origins and repeat those colors in the products. Preserve
  actual source bands and measured intervals when simplifying decorative texture.
- Follow [CHROMOSOME_GENE_LABELS.md](CHROMOSOME_GENE_LABELS.md) for the shared gene-label
  convention and pipeline. Model genes as labeled colored intervals on their known chromatids;
  use the shared renderer for upright, measured, contrasting text. Preserve source spacing
  and distinguish gene regions from ancestry, heterochromatin and cytogenetic staining.
  Whole-chromosome identifiers and genotype summaries stay outside.
- On curved chromatids, use integrated allele regions, restrained banding, and explicit
  crossing depth. Distinguish ordinary crossover from exchanges between nonhomologous
  chromosomes in the authored figure.
- Use compact chromosome forms, including Barr bodies, to show condensation without implying
  lost material. A deleted interval is absent chromosome material, not recolored material.
- Keep a common longitudinal scale in physical before/after comparisons: a deletion shortens
  the product and a duplication lengthens it. An aligned evidence track may retain a reference
  gap to expose missing material; label that alignment and do not present the gap as chromosome
  material. Source joins, cut pointers and gaps retain their distinct meanings.
- Preserve the subject being taught: chromosome photographs, measured cytoband maps, molecular
  tracks and sequence evidence keep their own scientific conventions. Apply shared labels and
  supporting line style where appropriate without replacing them with decorative rods. Internal
  map crops have cut ends, not new telomeres. Gene tracks use the separate gene-track helpers.

The [chromosome API guide](../svg_tools/README.md#chromosome-drawing-tool) records
callable APIs and scratch regeneration commands.

## DNA and scale boundary

Schematic pitch, diameter, and distances do not make quantitative claims. Preserve
strand connectivity, orientation, handedness, and the structure illustrated.

## SVG delivery

Keep biological meanings stable while improving shared contracts and updating their callers.
Bounds cover all painted geometry, stroke, and labels. New shade planes must fit the source silhouette;
features outside it need deliberate bounds and attachment-point review. Preserve deterministic
static vector output, unique grouped IDs, live text, and useful accessibility descriptions.
Use established helpers and installed dependencies; add only mechanics required by actual
families. An isolated shading patch does not need a new configurable rendering system.

Verification is both structural and visual. Inspect a representative part at small and large
sizes, then inspect complete compositions at their intended display sizes. Compare against
the saved baseline for silhouette, internal structure, tone, line hierarchy, label legibility,
clipping, and stable semantic colors. Judge figures together as a family. A passing XML parser
or screenshot hash is not aesthetic acceptance.

## Provenance

Record the source, retrieval version or date, license, modifications, and attribution
for source data and reused artwork. Keep credit near the output or in a companion
provenance record. The toolkit's own biological silhouettes use original geometry.
Servier Medical Art informs the semi-flat style. Its
[image-use guidance](https://smart.servier.com/using-smart-images-what-you-can-do/) and
[citation guidance](https://smart.servier.com/how-to-cite-servier-medical-art/) explain
the terms for its own artwork. Historical copies in Bioicons carry individual source
records. [Bioicons README](https://github.com/duerrsimon/bioicons/blob/main/README.md)

The following background passages informed drawing decisions. The local paths identify
reference material under the corresponding skill's `references/` directory and are
included for provenance.

| Skill and local source | Passage | Applied decision |
| --- | --- | --- |
| `svg-creator-expert`: `local-only/scientific_illustration/A_Handbook_of_Biological_Illustration-1988.md` | Lines 274-294: observation, clarity, shading convention, perspective | Teach the identifying feature, retain open spaces, use upper-left light and line hierarchy. |
| `svg-creator-expert`: same handbook | Lines 210-228: reduction and copy size | Inspect the rendered figure at its intended display size before accepting detail. |
| `svg-creator-expert`: `local-only/svg_authoring/Mastering_SVG-2018.md` | Lines 635-687: viewBox and viewport | Keep drawing units, viewport scaling, and visible bounds explicit. |
| `css-creative-expert`: `local-only/css-creative/Working_With_Colors_Guide-2016.md` | Lines 330-342: color, atmosphere, shadows | Use value relationships to explain depth while preserving semantic hues. |

# SVG Creative Tools

Python tools for drawing scientific SVGs from authored data and geometry.
The toolkit composes chromosomes, cells, molecular schematics, diagrams, and plots from parts
with painted bounds and named attachment points.

## SVG examples

Browse the [full gallery](gallery/README.md) for SVG artwork and Python recipes, or
skip to [Draw a figure](#draw-a-figure).

| Cells | Organelles |
| --- | --- |
| [![Animal, bacterial, yeast, fused yeast, and plant cell envelopes](gallery/cells.webp)](gallery/cells.webp)<br>Five cell envelopes ([SVG](gallery/cells.drawn.svg)) | [![Thirteen organelles and a cutaway animal cell](gallery/organelles.webp)](gallery/organelles.webp)<br>Organelle anatomy ([SVG](gallery/organelles.drawn.svg)) |

| Gene features | Molecular interactions |
| --- | --- |
| [![An operon with forward and reverse genes and two exon tracks](gallery/gene_features.webp)](gallery/gene_features.webp)<br>Gene direction and exon tracks ([SVG](gallery/gene_features.drawn.svg)) | [![Receptors and signaling proteins in active, inactive, and phosphorylated states](gallery/signaling.webp)](gallery/signaling.webp)<br>Receptor and signaling states ([SVG](gallery/signaling.drawn.svg)) |

| Data plots | Drawing and typography |
| --- | --- |
| [![Line plot, bar chart, error bars, and histogram](gallery/plots.webp)](gallery/plots.webp)<br>Four ways to plot data ([SVG](gallery/plots.plot.svg)) | [![A flowchart using signal strength to activate or pause a response](gallery/annotations.webp)](gallery/annotations.webp)<br>A signal-response flowchart ([SVG](gallery/annotations.drawn.svg)) |

<!-- screenshots:begin (managed by screenshot-docs) -->
<!-- screenshots:end -->

## Browse illustrations

- [Genetics](illustrations/genetics/README.md) includes chromosome figures, crosses, tetrads,
  and gene trees. See [LOCAL_ARTWORK.md](illustrations/genetics/LOCAL_ARTWORK.md) for
  recipes that require existing artwork.
- [Biotechnology](illustrations/biotech/README.md) includes proteomics, signaling,
  regulation, and research evidence.

## Draw a figure

Install the dependencies in [docs/INSTALL.md](docs/INSTALL.md). From the repository root,
generate and preview a composition:

```sh
source source_me.sh && python3 -m svg_tools.examples.placement
rsvg-convert -w 1000 _temp/placement.svg -o _temp/placement.png
```

Copy the finished SVG into the consuming project's asset directory. Keep the recipe and
its inputs here so you can regenerate the artwork. For figures with live text, install
the fonts documented below on any system that renders them.

- [docs/SVG_TOOLKIT.md](docs/SVG_TOOLKIT.md) lists the APIs by subject.
- [docs/SVG_TOOLKIT_COOKBOOK.md](docs/SVG_TOOLKIT_COOKBOOK.md) shows complete recipes.
- [docs/CHROMOSOME_ENGINE.md](docs/CHROMOSOME_ENGINE.md) covers source-addressed chromosomes.
- [docs/SVG_VISUAL_STYLE.md](docs/SVG_VISUAL_STYLE.md) covers drawing and provenance.
- [docs/USAGE.md](docs/USAGE.md) covers the gallery, recipe outputs, and SVG normalization.
- [docs/SVG_TOOL_ROADMAP.md](docs/SVG_TOOL_ROADMAP.md) records reuse leads and open work.

## License and attribution

Source code is licensed under [LGPL-3.0](LICENSE.LGPL-3.0).

Bundled [Atkinson Hyperlegible Next](assets/fonts/licenses/Atkinson-Hyperlegible-Next-OFL-1.1.txt)
and [Atkinson Hyperlegible Mono](assets/fonts/licenses/Atkinson-Hyperlegible-Mono-OFL-1.1.txt)
fonts carry their own SIL Open Font License notices. The bundled Font Awesome Free 7.3.1
solid SVG icons carry CC BY 4.0 attribution, which is retained in the generated markup.
See the [upstream icon license notice](assets/fontawesome_free/LICENSE.txt).

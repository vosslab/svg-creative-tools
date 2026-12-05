# SVG Creative Tools

Python tools for drawing editable scientific SVGs from authored data and geometry. Compose
chromosomes, cells, molecular schematics, diagrams, and plots from parts with painted bounds
and named attachment points.

![Gallery of SVG examples including cells, chromosomes, labels, and plots](gallery/index.webp)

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
fonts carry their own SIL Open Font License notices. Font Awesome Free icon attribution is
retained in the generated markup. License terms are included in the npm package at
`node_modules/@fortawesome/fontawesome-free/LICENSE.txt`. Preserve the
notices and any artwork or data provenance when sharing an output.

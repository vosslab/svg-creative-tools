## 2026-12-06

### Fixes and Maintenance

- Add `genetics_paracentric_inversion_loop.webp` as a matching filename for the paracentric preview.
- Give terminal A and D marker cards clearance from the ends and centromeres in the inversion
  figures. Follow the orientation of each span with chevrons in the standalone products.
- Reverse the chevrons on the inverted loop so they point the same way at paired loci, and
  carry the pattern continuously through the foreground crossing.

## 2026-12-05

### Additions and New Features

- Import the SVG drawing toolkit, gallery, and standalone scientific illustration recipes
  from djot-slide-builder. Generate editable artwork locally and copy finished assets to
  projects that use them.
- Organize individual renderers by subject in the Genetics and Biotechnology collections
  under `illustrations/`.
- Document drawing, chromosome models, viewport normalization, gallery regeneration,
  fonts, and provenance.
- Install Python dependencies in a repository-local virtual environment on macOS and
  keep that environment active when loading the shell bootstrap.
- Document the headless librsvg preview workflow in the agent instructions.
- Bundle Font Awesome Free 7.3.1 solid icons for offline use from Python and remove the Node.js setup step.
- Expand the organelle gallery with smooth ER, three context-specific vacuole examples, a
  rat-liver peroxisome, a separately shown nucleolus, and a eukaryotic flagellum. Document the
  additional part kinds, textbook locators, direct image sources, and schematic limits.

### Behavior or Interface Changes

- Give the plot gallery four distinct colors and show 500 simulated values in a 12-bin
  histogram with a continuous stepped fill.
- Pair the landing-page previews in two columns, with the cell and organelle galleries side by side.

- Orient the rough ER around the left side of the nucleus in the organelle gallery and
  shorten its connection to the outer nuclear membrane.

- Group the chromosome renderer, models, topology, surface geometry, locus labels, examples,
  and cytoband inputs under `svg_tools.chromosomes`. Move organelle drawing parts to
  `svg_tools.organelles.parts` and keep whole-cell envelopes in `svg_tools.cells`.
  Use absolute, unaliased imports for the reorganized modules in recipes and examples.
- Link runnable recipes from the Genetics and Biotechnology collection indexes and document their
  outputs, required inputs, and provenance. Identify the local artwork template needed for the full
  karyotype batch.
- Document the roles of reusable drawing code, figure recipes, SVG inputs, checked-in specimens,
  and scratch renders. Explain the requirements for viewport normalization, which previews the
  gallery builder regenerates, and where to find the separate chromosome 7 recipe.
- Migrate 19 genetics artwork and mask inputs to lossless WebP. Update figure recipes and input
  checksums, and show the artwork and masks in a browsable gallery.
- Redraw chromosome replication, mitosis, meiosis, recombination, and inversion figures as
  editable teaching schematics. Use the new artwork in the genetics gallery and the affected
  chromosome review recipes, and preserve replaced artwork layers in the local archive.
- Add a five-stage prophase I figure showing synapsis, crossover, and chiasmata in sequence.
- Split mitosis, meiosis, and prophase I into 15 reusable stage SVGs and a separate legend.
  Put stage order, titles, captions, and linked WebP previews in two-column gallery tables.
  Assemble the chromosome review figures from the same standalone drawings.
- Split paracentric inversion artwork into a pairing SVG and two recombinant product SVGs.
  Show the dicentric chromatid and acentric fragment side by side in the genetics gallery.
- Add a matching pericentric pairing SVG and two recombinant product SVGs. Compare the two
  pairings in the genetics index and show the reciprocal duplication and loss in the gallery.

### Fixes and Maintenance

- Replace the spiral-like rough ER with nested cisternae based on the reviewed reference image,
  and widen the Golgi cisternal rims from reviewed TEM morphology.
- Redraw the organelle gallery around visibly connected anatomical forms. Clarify mitochondrial
  cristae, rough-ER sheet turns and ribosome placement, Golgi rims and nearby vesicles, chloroplast
  lamella joins, and lysosome contents. Show one outer-nuclear-envelope to rough-ER continuation
  in the animal-cell vignette and retain both standalone and composed views.
- Make the chromosome arms and centromeres visible in the placement demo and fit both chromosomes
  within the viewport. Refresh the current gallery previews and index.
- Show rendered seed cross and Western blot examples beside their generation commands in the usage
  guide.
- Explain how to brief a coding agent in the README and give readers a copyable SVG request in the
  usage guide.
- Open the README with a description of the Python toolkit and its editable SVG parts.
- Replace the README contact sheet with large previews grouped by theme. Add a gallery page with
  all 17 previews and links to their editable SVGs and Python recipes.
- Add rendered examples throughout the repository's Markdown, including recipe indexes,
  provenance pages, and toolkit guides.
- Remove redundant SVG checksums from figure recipes and source records. Accept metadata-only
  edits to SVG inputs while keeping XML and layout validation.
- Keep visible figure titles, captions, and exercise instructions in Markdown or Djot.
  Regenerate the editable genetics artwork and its WebP previews around the labeled drawings.
- Give the genetics gallery previews full-width rows for legible labels on narrow screens.
  Put the short meiosis overview ahead of its detailed stage sequence.
- Show the inversion interval turning through 180 degrees in the testcross figure. Use
  reversed chevrons, a tinted interval, and consistent colors for each marker locus.
- Describe SVGs as reusable scientific artwork and document recipe-based changes as the
  default. Explain that LibreOffice editability belongs to the Djot slide workflow.
- Refresh the organelle gallery with continuous mitochondrial cristae and chloroplast
  thylakoid connections, a rough ER part, distinct Golgi rims and vesicles, and recipe-defined
  lysosome contents. Document the anatomical sources and schematic choices.
- Give the inversion exercise saturated chromosome bodies with the shared sheen and a
  directional tread pattern. Space the locus bands so they render at equal widths.
- Add measured label bubbles and feature arrows to the standalone mitosis and meiosis
  stages. Refresh their WebP previews in the genetics gallery.
- Use the inversion exercise as the style guide's exemplar for chromosome rearrangements.
- Redraw the inversion pairing map with closely aligned flanks, a compact nested loop,
  and directional sheen shared with the inversion exercise.
- Share anchor placement, path-coordinate lookup, curved arrows, and feature callouts
  in the toolkit. Render directional chromosome texture inside the shared surface painter.

![Gene features preview from the themed README gallery](../gallery/gene_features.webp)

### Removals and Deprecations

- Remove the generated Graphify page and diagram for an unrelated repository. The Graphify wrapper
  remains available for optional map generation from local graph data.

### Developer Tests and Notes

- Prune rebuild proofs, duplicate validation cases, and assertions on incidental SVG structure
  from the permanent suite. Document which checks belong in the temporary workspace.
- Review repository organization and plan improvements to recipe discovery, gallery
  regeneration, and the placement example.
- Document Python checks that honor the repository's bytecode suppression setting.
- Record pre-production design guidance for changing foundational contracts and fixing root causes.

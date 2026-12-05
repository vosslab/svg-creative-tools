# Reusable SVG drawing-tool roadmap

The original cell, flowchart, and gene-track priorities are implemented. See
[SVG_TOOLKIT.md](SVG_TOOLKIT.md) for current capabilities and
[SVG_TOOLKIT_COOKBOOK.md](SVG_TOOLKIT_COOKBOOK.md) for examples.

![An operon with forward and reverse genes and two exon tracks](../gallery/gene_features.webp)

## Reuse before building

Check existing parts and companion projects when a figure needs a reusable shape or a
data renderer.

| Subject | Existing source |
| --- | --- |
| Chromosomes, gene tracks, cells, signaling, binding, phenotypes, text, icons and plots | [SVG_TOOLKIT.md](SVG_TOOLKIT.md) |
| Pedigrees, gels, crosses, restriction maps, tetrads, trees, sequences and statistics | [Biology Problems](https://github.com/vosslab/biology-problems) |
| Lab equipment artwork | Virtual Lab. Check each asset's provenance and attribution. |

Population tokens and molecular assemblies are candidates when a concrete illustration
requires those parts. Start by looking for a composition of existing primitives.

## Open work

- Consider one focused failure-path check for gallery regeneration. A temporary probe
  verified that a recipe exception propagates and the caller's working directory is
  restored. Keep the regression case focused on that process-state boundary.
- Refresh the historical chromosome 7 specimen against the current chromosome renderer
  when revising the demonstration. Preserve the 44 source intervals and visual distinction
  between rounded chromosome ends and flat internal q31 crop ends.
- For a shared drawing change, verify API behavior, semantic invariants, painted bounds,
  and source provenance. Render the affected gallery examples at representative sizes
  and review labels, clipping, and the feature each figure illustrates.

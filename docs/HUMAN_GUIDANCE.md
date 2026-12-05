# Human guidance

<!-- VENDORED HEADER: START -->
Record the durable guidance Neil Voss states, or approves for preservation here, in his own words:
first person or close paraphrase, one to three lines per bullet. Material he supplies as a source
may inform [DESIGN_DECISIONS.md](DESIGN_DECISIONS.md) once it is settled, and an entry of uncertain
origin belongs there too. Rules: [REPO_STYLE.md](REPO_STYLE.md).
[PROPAGATED HEADER - ENTRIES BELOW ARE YOURS]
<!-- VENDORED HEADER: END -->

- Since this is a visual repo, aim for at least one image on every project-authored Markdown page.
  Include several where they help explain the page.
- Use Git history to track SVG revisions. Routine artwork and SVG metadata edits should work
  without updating a checksum ledger.
- While the toolkit is pre-production, improve schemas, contracts, abstractions, and ownership
  boundaries directly when the design benefits. Update in-repo callers and assets together.
  Add compatibility measures only for a demonstrated need.
- Fix the underlying design when behavior is wrong. Use fallbacks only when they are part of
  the intended behavior. Prefer a durable, adaptable fix and stop when further refinement
  adds little value.

![An operon and exon tracks featured in the themed README gallery](../gallery/gene_features.webp)


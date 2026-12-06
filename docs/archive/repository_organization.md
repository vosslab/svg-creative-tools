# Plan: Clarify SVG sources and outputs

## Goal and evidence

Make it easy for a contributor to find, regenerate, and verify an illustration. The current
layout is suitable. Reusable drawing code lives in `svg_tools/`, component examples in
`svg_tools/examples/`, and complete figure recipes under `illustrations/<course>/<subject>/`.

- The first-run example uses an 80-unit rod and a 62-unit thickness. The current renderer's
  collar and terminal caps obscure its colored arms. The checked-in placement preview shows
  the old design. [placement.py](../../svg_tools/examples/placement.py)
- A scratch rebuild produced 17 SVG/WebP pairs and an index. Two chromosome specimens and two
  before/after images sit outside that build. The chromosome 7 specimen has its own generator.
  [build_gallery.py](../../svg_tools/examples/build_gallery.py),
  [svg_tools/README.md](../../svg_tools/README.md#recipes-and-boundaries)
- Both collection indexes group topics. Most links lead to folders or provenance records,
  so the runnable module, output, and required inputs take further digging. The karyotype
  batch stops after writing four figures in a clean source tree because it needs a local
  preparation template. [illustrations/genetics/README.md](../../illustrations/genetics/README.md),
  [illustrations/biotech/README.md](../../illustrations/biotech/README.md),
  [karyotype_figures.py](../../illustrations/genetics/karyotypes/karyotype_figures.py),
  [LOCAL_ARTWORK.md](../../illustrations/genetics/LOCAL_ARTWORK.md)
- The previously checked-in repository map (`docs/GRAPHIFY.md`) described `repolib/` and
  `templates/`, neither of which exists here. The local Graphify wrapper reports that this
  checkout has no graph data.

## Design philosophy

Apply **Keep it simple (KISS)**. Use the existing usage and collection pages to connect each
published figure to its recipe, inputs, and verification steps. [REPO_STYLE.md](../REPO_STYLE.md)

## Scope

Keep existing module and asset paths. Explain which files are authored recipes, inputs,
intentional checked-in outputs, or scratch renders, including the limits of filename suffixes.
Keep provenance and local artwork instructions next to the recipes that need them. The
placement example should demonstrate alignment with visibly distinct chromosome arms and
centromeres. Fit the whole composition, including strokes, inside the viewport.

## File scope

| File or directory | Intended change | Canonical source for generated output |
| --- | --- | --- |
| `svg_tools/examples/placement.py`, `gallery/` | Adjust the demo's proportions and framing. Review and refresh intentionally current gallery outputs. | `svg_tools/examples/build_gallery.py` calls the component examples. `svg_tools/chromosome_examples.py` (now `svg_tools/chromosomes/examples.py`) owns the separate chromosome 7 recipe. |
| `docs/USAGE.md` | Explain directory roles, SVG file roles, and the scope of the gallery rebuild. Name the historical or separately generated assets. | Gallery builder and collection indexes |
| `illustrations/genetics/README.md`, `illustrations/biotech/README.md` | Link representative runnable recipes by subject with invocation, output shape, and input or provenance requirements. | Each recipe's entry point and source notes |
| `docs/GRAPHIFY.md`, `docs/GRAPHIFY_map.svg` | Retire the unrelated generated map. | `devel/graphify_map_repo.py` publishes a map when this checkout has graph data. |
| `docs/CHANGELOG.md` | Record implemented changes. | |

## Milestones

| M | Title | Summary | Goal |
| --- | --- | --- | --- |
| 1 | Restore the demonstration | Rebuild to scratch. Inspect placement at thumbnail and preview widths on white using `rsvg-convert` and Pillow. Check the viewBox, local references, title, and description. Review meaningful visual differences before refreshing the current gallery. | The first command produces a recognizable pair, and checked-in pixels reflect the current example. |
| 2 | Make recipes discoverable | Update usage and both collection indexes, and retire the unrelated map. Verify Markdown links and run one documented command per collection from a clean source tree. Check that the karyotype listing identifies the local template before the reader runs the batch. | A contributor can find the owning recipe, know what inputs are needed, and choose an output path. |

## Placement demo result

The refreshed preview shows the chromosome arms and centromeres inside the viewport.

![Two teal chromosomes with visible arms and pale centromeres](../../gallery/placement.webp)

*Plan created with `vosslab-skills:medium-plan-drafter`.*

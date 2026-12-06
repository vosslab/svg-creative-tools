# Plan: Redraw the organelle gallery as connected anatomical forms

## Goal and context

Regenerate the organelle gallery so the standalone examples remain reusable and the animal-cell
composition visibly explains their structural relationships. The current gallery reduces the
mitochondrial folds and rough-ER ramp into disconnected-looking marks.

## Design philosophy

Give each organelle one readable structural idea before adding interior detail. Review that idea
in unlabeled native-size and reduced renders.

## Scope

- Keep the public `organelle()` API, caller-provided colors, anchors, and separately usable parts.
- Clarify mitochondrial cristae, chloroplast joins, Golgi rims and nearby vesicles, rough-ER sheets
  and ribosomes, and lysosome contents.
- Add one visible outer-nuclear-envelope to rough-ER continuation in the composed-cell view while
  retaining standalone parts.
- Regenerate the checked-in SVG, WebP, and gallery index, then inspect affected callers.

## File scope

| File or directory | Intended change | Canonical source, for generated output |
| --- | --- | --- |
| `svg_tools/organelles/` | Reusable organelle geometry | Python renderers |
| `svg_tools/examples/organelles.py` | Gallery-only cell composition and lumen details | Python recipe |
| `gallery/organelles.*`, `gallery/index.webp` | Published renderings | Gallery builder |
| `docs/ORGANELLE_REFERENCES.md` | Evidence and schematic decisions | Local textbook conversions and rendering review |

## Milestones

| M | Title | Summary | Goal |
| --- | --- | --- | --- |
| 1 | Establish the comparison | Preserve the current 1200-pixel gallery and a 600-pixel reduction. Prepare unlabeled crops at their actual display sizes and consolidate the individual organelle research into the reference notes. | Every proposed change names a visible reading and the comparison images share scale and background. |
| 2 | Prove the rough ER | Draw broad curved sheets around an open turn. Carry a visible near edge down the ramp into the next level, use overlap to hide the far edge, then add cytosolic ribosome dots. | An evaluator can trace the turn with dots hidden. With dots restored, they sit on sheet surfaces and the gaps remain open. |
| 3 | Prove the Golgi beside the ER | Give cisternae a common bow, thin centers, and gently widened, staggered rims. Place two circular vesicles close to rims with a sliver of space around each. | An unlabeled comparison distinguishes the continuous ER ramp from individually bounded Golgi sacs with nearby vesicles. |
| 4 | Redraw the mitochondrion | Build the matrix boundary as one continuous contour that bends inward into broad, curved cristae of varied depth. Give each fold a visible mouth and leave matrix around its tip. | The inner membrane can be followed into and out of every visible fold at standalone and in-cell sizes. |
| 5 | Clarify the chloroplast | Draw flattened grana joined by stroma lamellae. Open a selected thylakoid contour at each visible join so the connecting sheet continues into the stack. | Stacks and joins read as one thylakoid system with open stroma between that system and the double envelope. |
| 6 | Distinguish lysosome and transport vesicle | Give the lysosome small enzyme marks and a larger irregular degraded fragment with open lumen space. Retain the transport vesicle's simple membrane and clear lumen. | The bodies remain distinct with labels hidden and color removed. The small lysosome keeps visibly varied contents. |
| 7 | Compose the animal cell | Curve the rough ER along the nucleus. At one exposed junction, continue the outer nuclear membrane into the ER membrane and the perinuclear space into the ER lumen. Keep the inner envelope continuous and the nucleolus compact and fill-defined. | A reviewer can point to the open junction and follow the space through it. The standalone ER remains independently usable. |
| 8 | Run independent visual review | Give a fresh `image_evaluator` unlabeled native-size and reduced renders. First collect its observations, then compare them with the anatomical criteria. Route every missed reading to a fresh correction agent and repeat review. | The report identifies rendered evidence for each acceptance judgment and accepts every required reading. |
| 9 | Regenerate and verify | Run the gallery builder in a scratch directory. Refresh the published organelle SVG, WebP, and gallery index. Render the biotech illustration that uses the shared mitochondrion, update reference notes and changelog, then conduct independent integration review. | Pyflakes, pytest, SVG/XML and local-reference checks, painted-bounds checks, and rendered inspection pass. The integration reviewer accepts the published images, captions, and affected caller. |

*Plan created with `vosslab-skills:medium-plan-drafter`.*

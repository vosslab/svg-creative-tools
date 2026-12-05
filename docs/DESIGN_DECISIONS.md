# Design decisions

<!-- VENDORED HEADER: START -->
Record each durable decision about how this code and repository are shaped, once it is settled, with
the reasoning a later reader needs. Guidance Neil Voss states belongs in
[HUMAN_GUIDANCE.md](HUMAN_GUIDANCE.md), dated history in `docs/CHANGELOG.md`, open discussion in
`docs/active_plans/decisions/`. [PROPAGATED HEADER - ENTRIES BELOW ARE YOURS]
<!-- VENDORED HEADER: END -->

Write each decision as a level-three heading with these four fields. `Owner` names the
authoritative code or contract document, rather than a person.

```markdown
### <decision title>

**Decision.** <the durable direction>

**Why.** <the reason it was chosen>

**Consequence.** <the constraint a future change preserves>

**Owner.** <the authoritative code or contract doc>
```

### Compose figures from reusable parts

**Decision.** Keep reusable drawing parts in `svg_tools/` and complete figure recipes in
`illustrations/`.

**Why.** A recipe can place and label the same drawing part for its own teaching purpose.

**Consequence.** The shared seed part supplies the seed shapes. The recipe supplies the grid,
labels, and phenotype ratios.

**Owner.** [SVG_TOOLKIT.md](SVG_TOOLKIT.md#name-and-place-recipes)

![Seed color and shape combinations arranged in a dihybrid cross grid](screenshots/seed_cross.webp)

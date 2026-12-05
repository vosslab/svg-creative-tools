# Genetics artwork

These editable SVGs explain chromosome behavior using the toolkit's own shapes, layout,
and labels. They are teaching schematics. Chromosome lengths, cell shapes, and colors
represent the relationships described in each figure.

[Cell division](#cell-division) | [Replication and recombination](#replication-and-recombination) |
[Inversions](#inversions)

## Cell division

### Mitosis

Follow one replicated set through alignment, sister chromatid separation, and the formation
of two daughter nuclei.

![Mitosis from chromosome condensation through the formation of two daughter nuclei](../../docs/screenshots/genetics_original_mitosis.webp)

[Editable SVG](artwork/mitosis.drawn.svg) | [Python recipe](cell_division/make_chromosome_mitosis_panel.py)

### Meiosis

Homologs separate in meiosis I. Sister chromatids separate in meiosis II. The detailed
panel shows the stages, and the overview follows one homolog pair to make the two
separations easy to compare.

![Meiosis stages from homolog pairing through the formation of four haploid products](../../docs/screenshots/genetics_original_meiosis.webp)

[Editable SVG](artwork/meiosis.drawn.svg) | [Python recipe](cell_division/make_chromosome_meiosis_panel.py)

![One homolog pair followed through the first and second meiotic divisions](../../docs/screenshots/genetics_mixed_meiosis.webp)

[Editable overview SVG](artwork/meiosis_overview.drawn.svg) | [Python recipe](cell_division/mixed/overview/overview_recipe.py)

### The five stages of prophase I

Chromosomes begin condensing in leptotene and start pairing in zygotene. Synapsis is
complete in pachytene, when crossing over occurs. In diplotene the homologs pull apart
and remain connected at chiasmata. In diakinesis the bivalent is highly condensed
and chiasmata persist.

![Five prophase I substages showing condensation, synapsis, crossover, chiasmata, and a condensed bivalent](../../docs/screenshots/genetics_original_prophase_i.webp)

[Editable SVG](artwork/prophase_i.drawn.svg) | [Python recipe](cell_division/make_chromosome_prophase_i.py)

## Replication and recombination

### One chromosome becomes two

DNA replication produces two sister chromatids of one chromosome. Once those sisters
separate, each counts as a chromosome.

![Three states showing one chromatid, joined sister chromatids, and two separated chromosomes](../../docs/screenshots/genetics_original_replication.webp)

[Editable SVG](artwork/replication_and_separation.drawn.svg) | [Python recipe](cell_division/mixed/intro/intro_recipes.py)

### A crossover leaves a chiasma

A crossover exchanges corresponding segments between nonsister chromatids.
The chiasma marks the connection that remains as the homologs begin to separate.

![Four chromatids showing an exchange between nonsisters and the resulting chiasma](../../docs/screenshots/genetics_original_crossovers.webp)

[Editable SVG](artwork/crossovers.drawn.svg) | [Python recipe](cell_division/mixed/crossovers/crossovers_recipe.py)

### Read the four products

Follow the parental segments to distinguish unchanged chromatids from recombinants.

![Chromatid products labeled by their parental and recombinant segment patterns](../../docs/screenshots/genetics_original_recombination.webp)

[Editable SVG](artwork/recombination.drawn.svg) | [Python recipe](cell_division/mixed/recombination/recombination_recipes.py)

## Inversions

### Pairing and crossover outcomes

An inversion loop lets matching regions pair. A single crossover inside a paracentric
inversion can produce a dicentric chromatid and an acentric fragment. With a pericentric
inversion, the two crossover products each have one centromere and carry duplications
and deletions.

![Inversion pairing and the different crossover products when a centromere is outside or inside the inversion](../../docs/screenshots/genetics_original_inversion_loops.webp)

[Editable SVG](artwork/inversion_loops.drawn.svg) | [Python recipe](inversions/inversion_loops.py)

### Trace a crossover

Use the parental marker orders and the rare testcross offspring to infer which exchanges
occurred and how the markers are ordered on the recombinant chromosome.

![Inversion exercise with two parental marker orders and the common and rare classes revealed by a testcross](../../docs/screenshots/genetics_original_inversion_exercise.webp)

[Editable SVG](artwork/inversion_exercise.drawn.svg) | [Python recipe](inversions_and_translocations/rearrangement_figures.py)

## Concept references

Hartl and Cochrane, *Genetics: Analysis of Genes and Genomes*, 9th ed.,
provides the teaching context for division and crossing over (Chapter 4,
Figures 4.3, 4.4, and 4.7 through 4.9) and inversion pairing and outcomes
(Chapter 6, Figures 6.24 through 6.27). The exercise uses a schematic locus order.
The editable figures use newly authored vector geometry and live text.

The earlier artwork layers and review templates are preserved locally under
`LOCAL_ONLY/genetics/legacy_artwork/`.

## Local empirical inputs

Separate recipes still use local reference material. Paths below are relative to the repository
root. The deletion recipe accepts `--polytene` and `--chromosome-5` to supply its own paths.

- Karyotype preparation template `illustrations/genetics/karyotypes/templates/karyotype_preparation.svg`
  (SHA-256 `2ce1beba02dcb6b9c7c6222594cb033aedf975916d85cb1ae409a15fe7c29595`).
- Linkage micrograph source `illustrations/genetics/linkage/b31_micrograph_source.svg`
  (SHA-256 `776283594e4b4c0183b61377232dfc8036a08e28a41ebc81100b0190ab0fc594`).
- Deletion micrograph `LOCAL_ONLY/genetics/deletions/polytene_chromosomes.png`
  (SHA-256 `45874c7a550b58000e9c73f16057989bb87c74dd59b88920ea08518fef7ce467`).
- Deletion chromosome image `LOCAL_ONLY/genetics/deletions/chromosome_5.png`
  (SHA-256 `8ef7947e59e0d180556bffb743e6c95ef2ea646aafed63f35cf264c092f6c946`).

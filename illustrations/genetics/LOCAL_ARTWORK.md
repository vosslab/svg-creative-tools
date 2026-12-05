# Genetics artwork

These editable SVGs show how chromosomes replicate, pair, exchange segments, and separate.
Chromosome lengths and cell shapes are schematic.

[Cell division](#cell-division) | [Replication and recombination](#replication-and-recombination) |
[Inversions](#inversions)

## Cell division

### Mitosis

![Mitosis from chromosome condensation through the formation of two daughter nuclei](../../docs/screenshots/genetics_original_mitosis.webp)

Follow one replicated homolog pair through mitosis. The dashed line marks the metaphase
plate. When sisters separate, each daughter cell receives one teal chromosome and one
orange chromosome.

[Editable SVG](artwork/mitosis.drawn.svg) | [Python recipe](cell_division/make_chromosome_mitosis_panel.py)

### Meiosis

![Meiosis stages from homolog pairing through the formation of four haploid products](../../docs/screenshots/genetics_original_meiosis.webp)

Homologs separate in meiosis I. Each resulting cell is haploid, and its chromosome still
has two sister chromatids. The sisters separate in meiosis II. There is no round of DNA
replication between the divisions.

[Editable SVG](artwork/meiosis.drawn.svg) | [Python recipe](cell_division/make_chromosome_meiosis_panel.py)

### The five stages of prophase I

![Five prophase I substages showing condensation, synapsis, crossover, chiasmata, and a condensed bivalent](../../docs/screenshots/genetics_original_prophase_i.webp)

Both homologs already contain sister chromatids at the start of prophase I. Chromosomes
begin condensing in leptotene, and homologs start pairing in zygotene. Synapsis is complete
in pachytene, when crossing over occurs. In diplotene the homologs pull apart and remain
connected at chiasmata. In diakinesis the bivalent is highly condensed and chiasmata persist.

[Editable SVG](artwork/prophase_i.drawn.svg) | [Python recipe](cell_division/make_chromosome_prophase_i.py)

The [chromosome review generator](chromosome_review/make_chromosome_review.py) also writes
leptotene and zygotene as `c11.drawn.svg` and diplotene and diakinesis as `c12.drawn.svg`.

## Replication and recombination

Compare what happens to individual chromatids with what happens to the homolog pair.

| Individual chromatids | Homolog pair |
| --- | --- |
| ![One chromatid, joined sisters, and two separated chromosomes](../../docs/screenshots/genetics_original_replication.webp)<br>**Replication and sister separation.** Replication produces two sister chromatids joined at the centromere region. They count as one chromosome until they separate.<br>[Editable SVG](artwork/replication_and_separation.drawn.svg) / [Python recipe](cell_division/mixed/original_diagrams.py) | ![Two nonsisters exchange segments and remain connected at a chiasma](../../docs/screenshots/genetics_original_crossovers.webp)<br>**Crossover and chiasma.** Two nonsisters exchange distal segments. The chiasma marks the connection that remains as the homologs begin to separate.<br>[Editable SVG](artwork/crossovers.drawn.svg) / [Python recipe](cell_division/mixed/crossovers/crossovers_recipe.py) |
| ![Two parental and two recombinant chromatids with color-coded segments](../../docs/screenshots/genetics_original_recombination.webp)<br>**Recombinant products.** The two chromatids that exchanged segments now have tips from the other homolog. The other two retain their parental segment patterns.<br>[Editable SVG](artwork/recombination.drawn.svg) / [Python recipe](cell_division/mixed/recombination/recombination_recipes.py) | ![One homolog pair followed through meiosis I and II to four products](../../docs/screenshots/genetics_mixed_meiosis.webp)<br>**Sorting through meiosis.** Homologs separate in meiosis I and sisters separate in meiosis II. This overview follows chromosome sorting without modeling a crossover.<br>[Editable SVG](artwork/meiosis_overview.drawn.svg) / [Python recipe](cell_division/mixed/overview/overview_recipe.py) |

## Inversions

### Pairing and crossover outcomes

![Inversion pairing and the different crossover products when a centromere is outside or inside the inversion](../../docs/screenshots/genetics_original_inversion_loops.webp)

The pairing map follows one chromatid from each homolog. An inversion loop lets matching
regions pair. A single crossover inside a paracentric inversion can produce a dicentric
chromatid and an acentric fragment. With a pericentric inversion, each recombinant has
one centromere, a duplication, and a deletion.

[Editable SVG](artwork/inversion_loops.drawn.svg) | [Python recipe](inversions/inversion_loops.py)

### Trace a crossover

![Standard and inverted homologs showing marker positions and the inverted interval](../../docs/screenshots/genetics_original_inversion_exercise.webp)

Cross the heterozygote shown above to a tester homozygous for `m n q r s`. The table reports
alleles in a fixed marker-name order, `M N Q R S`, for gametes from the heterozygote.

| Gamete class | Alleles in marker-name order |
| --- | --- |
| Common | `MNQRS` or `mnqrs` |
| Rare | `MNqRS` |

Which exchanges explain the rare gamete? Write its marker order along the chromosome.
Does the chromosome still carry the inversion?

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

- Karyotype preparation template `illustrations/genetics/karyotypes/templates/karyotype_preparation.svg`.
- Linkage micrograph source `illustrations/genetics/linkage/b31_micrograph_source.svg`.
- Deletion micrograph `LOCAL_ONLY/genetics/deletions/polytene_chromosomes.png`
  (SHA-256 `45874c7a550b58000e9c73f16057989bb87c74dd59b88920ea08518fef7ce467`).
- Deletion chromosome image `LOCAL_ONLY/genetics/deletions/chromosome_5.png`
  (SHA-256 `8ef7947e59e0d180556bffb743e6c95ef2ea646aafed63f35cf264c092f6c946`).

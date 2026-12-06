# Genetics artwork

These SVGs show how chromosomes replicate, pair, exchange segments, and separate.
Chromosome lengths and cell shapes are schematic.

[Mitosis](#mitosis) | [Meiosis](#meiosis) | [Prophase I](#the-five-stages-of-prophase-i) |
[Replication and recombination](#replication-and-recombination) | [Inversions](#inversions)

## Cell division

Read each row from left to right. Click an image for the full-size WebP or use its
SVG link to place the stage in a slide. [Shared chromosome legend](artwork/prophase_i/legend.drawn.svg)

### Mitosis

Follow one replicated homolog pair through a single cell division.

| Stage | Next stage |
| --- | --- |
| [![Two condensed chromosomes inside a nuclear envelope](../../docs/screenshots/genetics_mitosis_prophase.webp)](../../docs/screenshots/genetics_mitosis_prophase.webp)<br>**Prophase**<br>Replicated chromosomes condense inside the nucleus.<br>[SVG](artwork/mitosis/prophase.drawn.svg) | [![Centromeres align on the metaphase plate between the spindle poles](../../docs/screenshots/genetics_mitosis_metaphase.webp)](../../docs/screenshots/genetics_mitosis_metaphase.webp)<br>**Metaphase**<br>Centromeres align at the metaphase plate.<br>[SVG](artwork/mitosis/metaphase.drawn.svg) |
| [![Teal and orange chromatids moving toward both poles](../../docs/screenshots/genetics_mitosis_anaphase.webp)](../../docs/screenshots/genetics_mitosis_anaphase.webp)<br>**Anaphase**<br>Sisters separate and move to opposite poles.<br>[SVG](artwork/mitosis/anaphase.drawn.svg) | [![Two cells with matching chromosome sets in their nuclei](../../docs/screenshots/genetics_mitosis_telophase.webp)](../../docs/screenshots/genetics_mitosis_telophase.webp)<br>**Telophase and cytokinesis**<br>Nuclei reform as the cell divides.<br>[SVG](artwork/mitosis/telophase.drawn.svg) |

[Python recipe](cell_division/make_chromosome_mitosis_panel.py)

### Meiosis

![One homolog pair followed through meiosis I and II to four products](../../docs/screenshots/genetics_mixed_meiosis.webp)

Homologs separate in meiosis I. Sister chromatids separate in meiosis II.

[Overview SVG](artwork/meiosis_overview.drawn.svg) | [Python recipe](cell_division/mixed/overview/overview_recipe.py)

### Meiosis stage by stage

This sequence follows chromosome sorting. The [prophase I sequence](#the-five-stages-of-prophase-i)
shows synapsis and crossing over in more detail.

| Stage | Next stage |
| --- | --- |
| [![One replicated teal homolog alongside one replicated orange homolog](../../docs/screenshots/genetics_meiosis_prophase_i.webp)](../../docs/screenshots/genetics_meiosis_prophase_i.webp)<br>**Prophase I**<br>Each homolog consists of two sister chromatids.<br>[SVG](artwork/meiosis/prophase_i.drawn.svg) | [![Two homologs face opposite spindle poles](../../docs/screenshots/genetics_meiosis_metaphase_i.webp)](../../docs/screenshots/genetics_meiosis_metaphase_i.webp)<br>**Metaphase I**<br>Homologs face opposite poles, with sisters joined.<br>[SVG](artwork/meiosis/metaphase_i.drawn.svg) |
| [![Two cells with one replicated chromosome each](../../docs/screenshots/genetics_meiosis_after_meiosis_i.webp)](../../docs/screenshots/genetics_meiosis_after_meiosis_i.webp)<br>**After meiosis I**<br>Each haploid cell retains a sister pair.<br>[SVG](artwork/meiosis/after_meiosis_i.drawn.svg) | [![A sister pair aligns at a plate in each cell](../../docs/screenshots/genetics_meiosis_metaphase_ii.webp)](../../docs/screenshots/genetics_meiosis_metaphase_ii.webp)<br>**Metaphase II**<br>The same sister pairs align again.<br>[SVG](artwork/meiosis/metaphase_ii.drawn.svg) |
| [![Sister chromatids separating in both cells](../../docs/screenshots/genetics_meiosis_anaphase_ii.webp)](../../docs/screenshots/genetics_meiosis_anaphase_ii.webp)<br>**Anaphase II**<br>Sisters separate in each cell.<br>[SVG](artwork/meiosis/anaphase_ii.drawn.svg) | [![Four cells that each contain a single chromosome](../../docs/screenshots/genetics_meiosis_products.webp)](../../docs/screenshots/genetics_meiosis_products.webp)<br>**Four haploid products**<br>Each cell receives one chromatid.<br>[SVG](artwork/meiosis/products.drawn.svg) |

[Python recipe](cell_division/make_chromosome_meiosis_panel.py)

### The five stages of prophase I

Each homolog already has two sister chromatids at the start of prophase I.

| Stage | Next stage |
| --- | --- |
| [![Two separate replicated homologs beginning to condense](../../docs/screenshots/genetics_prophase_i_leptotene.webp)](../../docs/screenshots/genetics_prophase_i_leptotene.webp)<br>**Leptotene**<br>Replicated homologs start to condense.<br>[SVG](artwork/prophase_i/leptotene.drawn.svg) | [![Corresponding regions of the homologs begin to pair](../../docs/screenshots/genetics_prophase_i_zygotene.webp)](../../docs/screenshots/genetics_prophase_i_zygotene.webp)<br>**Zygotene**<br>Synapsis begins.<br>[SVG](artwork/prophase_i/zygotene.drawn.svg) |
| [![Labeled synaptonemal complex and exchange between nonsister chromatids](../../docs/screenshots/genetics_prophase_i_pachytene.webp)](../../docs/screenshots/genetics_prophase_i_pachytene.webp)<br>**Pachytene**<br>Synapsis is complete. Nonsister chromatids exchange segments.<br>[SVG](artwork/prophase_i/pachytene.drawn.svg) | [![Separating homologs remain connected at a labeled chiasma](../../docs/screenshots/genetics_prophase_i_diplotene.webp)](../../docs/screenshots/genetics_prophase_i_diplotene.webp)<br>**Diplotene**<br>Chiasmata still connect the separating homologs.<br>[SVG](artwork/prophase_i/diplotene.drawn.svg) |
| [![A compact bivalent with a visible chiasma](../../docs/screenshots/genetics_prophase_i_diakinesis.webp)](../../docs/screenshots/genetics_prophase_i_diakinesis.webp)<br>**Diakinesis**<br>The bivalent condenses further.<br>[SVG](artwork/prophase_i/diakinesis.drawn.svg) | [![Key for homolog colors, sister chromatids, and centromeres](../../docs/screenshots/genetics_prophase_i_legend.webp)](../../docs/screenshots/genetics_prophase_i_legend.webp)<br>**Shared legend**<br>[SVG](artwork/prophase_i/legend.drawn.svg) |

[Python recipe](cell_division/make_chromosome_prophase_i.py)

The [chromosome review generator](chromosome_review/make_chromosome_review.py) arranges
leptotene and zygotene in `c11.drawn.svg` and diplotene and diakinesis in `c12.drawn.svg`.

## Replication and recombination

### Replication and sister separation

![One chromatid, joined sisters, and two separated chromosomes](../../docs/screenshots/genetics_original_replication.webp)

Replication produces two sister chromatids joined at the centromere region. They count as
one chromosome until they separate.

[SVG](artwork/replication_and_separation.drawn.svg) | [Python recipe](cell_division/mixed/original_diagrams.py)

### Crossover and chiasma

![Two nonsisters exchange segments and remain connected at a chiasma](../../docs/screenshots/genetics_original_crossovers.webp)

Two nonsister chromatids exchange distal segments. The chiasma marks the connection that
remains as the homologs begin to separate.

[SVG](artwork/crossovers.drawn.svg) | [Python recipe](cell_division/mixed/crossovers/crossovers_recipe.py)

### Recombinant products

![Two parental and two recombinant chromatids with color-coded segments](../../docs/screenshots/genetics_original_recombination.webp)

The two chromatids that exchanged segments now have tips from the other homolog. The other
two retain their parental segment patterns.

[SVG](artwork/recombination.drawn.svg) | [Python recipe](cell_division/mixed/recombination/recombination_recipes.py)

## Inversions

### Pairing and crossover outcomes

#### Paracentric inversion

[![Blue and rust chromatids pair in an inversion loop with matching B and C loci](../../docs/screenshots/genetics_original_inversion_loops.webp)](../../docs/screenshots/genetics_original_inversion_loops.webp)

The white zigzags mark the edges of the inverted interval. Both centromeres lie outside
that interval in a paracentric inversion. The loop aligns corresponding B and C loci.
The pairing map follows the two nonsister chromatids that take part in a single crossover
between B and C. The other two chromatids retain their parental configurations.

[Pairing SVG](artwork/inversion_loops.drawn.svg) | [Python recipe](inversions/inversion_loops.py)

Both recombinant products retain a white breakpoint within the rust material, and
the boundary between blue and rust marks the crossover.

| Dicentric chromatid | Acentric fragment |
| --- | --- |
| [![Blue and rust recombinant chromatid with two centromere collars](../../docs/screenshots/genetics_paracentric_dicentric.webp)](../../docs/screenshots/genetics_paracentric_dicentric.webp)<br>Two collars mark the centromeres.<br>[SVG](artwork/paracentric_dicentric.drawn.svg) | [![Blue and rust fragment with no centromere collar](../../docs/screenshots/genetics_paracentric_acentric.webp)](../../docs/screenshots/genetics_paracentric_acentric.webp)<br>The fragment has no centromere.<br>[SVG](artwork/paracentric_acentric.drawn.svg) |

#### Pericentric inversion

[![Blue and rust chromatids pair in a pericentric inversion loop with matching B and C loci](../../docs/screenshots/genetics_pericentric_inversion_loop.webp)](../../docs/screenshots/genetics_pericentric_inversion_loop.webp)

Both centromeres lie inside the inverted interval in this pairing. A crossover between B
and C gives two recombinant chromatids. Each carries one centromere and a duplicated
flanking segment paired with a loss of the opposite flank.

[Pairing SVG](artwork/pericentric_inversion_loop.drawn.svg) | [Python recipe](inversions/inversion_loops.py)

The white zigzags show the inversion boundaries in rust material. The blue-rust boundary
within each recombinant shows the crossover.

| Duplication A, loss D | Duplication D, loss A |
| --- | --- |
| [![Blue and rust recombinant chromatid with one centromere collar and two A loci](../../docs/screenshots/genetics_pericentric_recombinant_a.webp)](../../docs/screenshots/genetics_pericentric_recombinant_a.webp)<br>One collar. The loci read A-B-C-A.<br>[SVG](artwork/pericentric_recombinant_a.drawn.svg) | [![Blue and rust recombinant chromatid with one centromere collar and two D loci](../../docs/screenshots/genetics_pericentric_recombinant_d.webp)](../../docs/screenshots/genetics_pericentric_recombinant_d.webp)<br>One collar. The loci read D-C-B-D.<br>[SVG](artwork/pericentric_recombinant_d.drawn.svg) |

### Trace a crossover

![The interval between two breakpoints turns end for end, reversing the surface ridges and marker order](../../docs/screenshots/genetics_original_inversion_exercise.webp)

The dashed guides mark the breakpoints. The ridges in the chromosome surface reverse
direction as the interval turns end for end and takes on a blue-violet tint. The
centromere and flanks stay in place. Each locus keeps its color, and letter case
distinguishes the alleles on the two homologs.

Cross the heterozygote shown above to a tester homozygous for `m n q r s`. The table reports
alleles in a fixed marker-name order, `M N Q R S`, for gametes from the heterozygote.

| Gamete class | Alleles in marker-name order |
| --- | --- |
| Common | `MNQRS` or `mnqrs` |
| Rare | `MNqRS` |

Which exchanges explain the rare gamete? Write its marker order along the chromosome.
Does the chromosome still carry the inversion?

[SVG](artwork/inversion_exercise.drawn.svg) | [Python recipe](inversions_and_translocations/rearrangement_figures.py)

## Concept references

Hartl and Cochrane, *Genetics: Analysis of Genes and Genomes*, 9th ed.,
provides the teaching context for division and crossing over (Chapter 4,
Figures 4.3, 4.4, and 4.7 through 4.9) and inversion pairing and outcomes
(Chapter 6, Figures 6.24 through 6.27). The exercise uses a schematic locus order.
The figures use newly authored vector geometry and live text.

The inversion loop geometry illustrates the same pairing as the
[OpenStax diagram](https://s3.amazonaws.com/microsite-cuny-prod/media/courseware/openstax/m66494/Figure_13_03_08.jpg)
and [Li et al., Figure 1B](https://doi.org/10.1371/journal.pgen.1010702.g001).
[Pericentric inversion recombinants](https://pmc.ncbi.nlm.nih.gov/articles/PMC6868022/)
provide an empirical example of reciprocal terminal duplications and deletions.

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

# Genetics illustrations

The Genetics collection groups drawing code and its inputs by subject. Run a generator
from the project root and choose a scratch destination. For example, draw the
dihybrid seed phenotypes:

```sh
source source_me.sh && python3 -m illustrations.genetics.meiosis_assortment.seed_cross \
  _temp/seed_cross.drawn.svg
```

![Dihybrid cross grid showing seed color and shape in a 9 to 3 to 3 to 1 ratio](../../docs/screenshots/seed_cross.webp)

## Chromosome structure and division

The X-linked figures use adjacent JSON models and SVG templates to draw chromosome complements,
sex determination, and inheritance as individual SVGs. See the
[Drosophila chromosome references](cell_division/xlinked/README.md) and
[make_chromosome_xlinked.py](cell_division/make_chromosome_xlinked.py).

```sh
source source_me.sh && python3 -m illustrations.genetics.cell_division.make_chromosome_xlinked \
  --output-dir _temp/xlinked
```

![X and Y chromosome inheritance through meiosis and fertilization](../../docs/screenshots/genetics_xlinked.webp)

The full karyotype batch requires the local artwork template
`illustrations/genetics/karyotypes/templates/karyotype_preparation.svg` from the authoring
checkout. It provides the empirical image for `karyotype_preparation.image.svg`. See
[LOCAL_ARTWORK.md](LOCAL_ARTWORK.md#local-empirical-inputs) for the required local inputs.
The remaining figures cover chromosome forms, karyotyping, mitosis, and chromosome movement.
[karyotype_figures.py](karyotypes/karyotype_figures.py)

```sh
source source_me.sh && python3 -m illustrations.genetics.karyotypes.karyotype_figures \
  --output-dir _temp/karyotypes
```

Browse the [original cell division and chromosome artwork](LOCAL_ARTWORK.md) for
mitosis, meiosis, replication, and recombination SVGs, including the
[five substages of prophase I](LOCAL_ARTWORK.md#the-five-stages-of-prophase-i). See also
[chromosome transfer](chromosome_transfer/) and [fertilization](fertilization/).

## Inheritance

The linkage recipe reads [cis_sources.json](linkage/cis_sources.json) and writes
`cis_trans_wide.drawn.svg` and `cis_trans_portrait.drawn.svg`. See
[cis_recipe.py](linkage/cis_recipe.py) and the [linkage recipe index](linkage/README.md).

```sh
source source_me.sh && python3 -m illustrations.genetics.linkage.cis_recipe \
  --output-dir _temp/linkage
```

Also browse [seed assortment](meiosis_assortment/), [yeast tetrads](tetrads/), and
[Sxl regulation provenance](sxl_regulation/PROVENANCE.md). The linkage micrograph recipe
requires a local source listed in [LOCAL_ARTWORK.md](LOCAL_ARTWORK.md).

## Dosage and chromosome number

The chromosome-count recipe reads the models and templates in [templates/](aneuploidy/templates/).
It writes separate SVGs for ploidy, trisomy, and nondisjunction.
[chromosome_counts.py](aneuploidy/chromosome_counts.py)

```sh
source source_me.sh && python3 -m illustrations.genetics.aneuploidy.chromosome_counts \
  --output-dir _temp/aneuploidy
```

Also browse [dosage compensation](dosage_compensation/) and [polyploidy](polyploidy/).

## Chromosome rearrangements

The inversion loop recipe draws each pairing and its two recombinant products as separate SVGs.
[inversion_loops.py](inversions/inversion_loops.py)

| Paracentric inversion | Pericentric inversion |
| --- | --- |
| [![Paired chromatids with centromeres outside the inversion](../../docs/screenshots/genetics_original_inversion_loops.webp)](LOCAL_ARTWORK.md#paracentric-inversion)<br>Centromeres outside the inverted interval. | [![Paired chromatids with centromeres inside the inversion](../../docs/screenshots/genetics_pericentric_inversion_loop.webp)](LOCAL_ARTWORK.md#pericentric-inversion)<br>Centromeres inside the inverted interval. |

The inversion-alignment recipe writes separate SVGs for chromosome pairing, spindle stages,
and crossover exercises from geometry in its source. [inversion_alignments.py](inversions/inversion_alignments.py)

```sh
source source_me.sh && python3 -m illustrations.genetics.inversions.inversion_alignments \
  --output-dir _temp/inversions
```

Also browse [deletions](deletions/), [duplications](duplications/),
[inversions and translocations](inversions_and_translocations/), and
[translocation meiosis](translocation_meiosis/). The
[genetics artwork gallery](LOCAL_ARTWORK.md#inversions) shows the recombinant products and
inversion exercise. Its [local empirical inputs](LOCAL_ARTWORK.md#local-empirical-inputs) section lists
the deletion micrographs.

## Sequence and genome evidence

The HLA recipe adds a chromosome schematic to the tracked
[hla_region.svg.in](hla_region/source_artwork/hla_region.svg.in) and writes `hla_region.drawn.svg`.
[hla_region_recipe.py](hla_region/hla_region_recipe.py)

```sh
source source_me.sh && python3 -m illustrations.genetics.hla_region.hla_region_recipe \
  --output-dir _temp/hla_region
```

Also browse [genome composition](genome_composition/), [gene trees](gene_trees/), and
[phylogenetics](phylogenetics/).

## Shared teaching specimens

The chromosome engine demo writes individually numbered SVGs for classroom examples,
including chromosome banding, pairing, and rearrangements. Browse the
[chromosome review recipes](chromosome_review/) and
[make_chromosome_engine_mini2.py](chromosome_review/make_chromosome_engine_mini2.py).

```sh
source source_me.sh && python3 -m illustrations.genetics.chromosome_review.make_chromosome_engine_mini2 \
  --output-dir _temp/chromosome_review
```

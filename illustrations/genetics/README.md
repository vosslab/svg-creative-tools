# Genetics illustrations

The Genetics collection groups drawing code and its inputs by subject. Run a generator
from the project root and choose a scratch destination. For example, draw the
dihybrid seed phenotypes:

```sh
source source_me.sh && python3 -m illustrations.genetics.meiosis_assortment.seed_cross \
  _temp/seed_cross.drawn.svg
```

| Subject | Illustrations |
| --- | --- |
| Chromosome structure and division | [Karyotypes](karyotypes/), [cell division](cell_division/), [chromosome transfer](chromosome_transfer/), [fertilization](fertilization/) |
| Inheritance | [Assortment](meiosis_assortment/), [linkage](linkage/), [yeast tetrads](tetrads/), [Sxl regulation](sxl_regulation/) |
| Dosage and chromosome number | [Dosage compensation](dosage_compensation/), [aneuploidy](aneuploidy/), [polyploidy](polyploidy/) |
| Chromosome rearrangements | [Deletions](deletions/), [duplications](duplications/), [inversions](inversions/), [inversions and translocations](inversions_and_translocations/), [translocation meiosis](translocation_meiosis/) |
| Sequence and genome evidence | [HLA region](hla_region/), [genome composition](genome_composition/), [gene trees](gene_trees/), [phylogenetics](phylogenetics/) |
| Shared teaching specimens | [Chromosome review](chromosome_review/) |

Some recipes use existing micrographs or source drawing layers. See
[LOCAL_ARTWORK.md](LOCAL_ARTWORK.md) for the local inputs and their checksums.

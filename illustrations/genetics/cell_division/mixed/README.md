# Chromosome division and recombination

Run from the repository root:

```sh
source source_me.sh && python3 -m illustrations.genetics.cell_division.make_chromosome_mixed --output-dir /path/to/output
```

![Meiosis sequence showing homologous chromosomes separating before sister chromatids](../../../../docs/screenshots/genetics_mixed_meiosis.webp)

The recipes build editable schematics for replication, sister separation, the two meiotic
divisions, chromosome exchange, and the resulting chromatids. They draw the chromosome
bodies and labels with the toolkit's SVG parts. See the
[genetics artwork gallery](../../LOCAL_ARTWORK.md) for the editable gallery specimens.

[provenance.json](provenance.json) records the source and output paths from the earlier composite
versions.

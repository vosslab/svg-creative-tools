# Chromosome linkage figures

Each recipe reads its adjacent model and source artwork and writes the resulting SVGs
to the requested output directory. Run a recipe from the repository root:

```sh
source source_me.sh && python3 -m illustrations.genetics.linkage.cis_recipe --output-dir /path/to/output
```

To build all the linkage figures, run each module ending in `_recipe` with the same
`--output-dir`.

![Cis and trans arrangements of two loci on homologous chromosomes](../../../docs/screenshots/genetics_linkage_cis_trans.webp)

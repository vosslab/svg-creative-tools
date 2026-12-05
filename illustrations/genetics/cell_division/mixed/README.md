# Hybrid chromosome illustrations

Run from the repository root:

```sh
source source_me.sh && python3 -m illustrations.genetics.cell_division.make_chromosome_mixed --output-dir /path/to/output
```

![Meiosis sequence showing homologous chromosomes separating before sister chromatids](../../../../docs/screenshots/genetics_mixed_meiosis.webp)

Each family keeps its body geometry in its Python recipe and its immutable artwork in
`sources/`. The SVG templates retain labels, callouts, molecular images, and layout.
Prepared lossless WebP layers replace measured chromosome body regions. Their masks preserve the
preparation boundaries. The overview retains the original raster rendering used to measure
those boundaries. The chiasmata recipe keeps its original embedded images and masks the
region under the molecular inset.

[frozen_input_hashes.json](frozen_input_hashes.json) records the original and prepared inputs.
[provenance.json](provenance.json) records the source hashes and earlier reviewed builds.

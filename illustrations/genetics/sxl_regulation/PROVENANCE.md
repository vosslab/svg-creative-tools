# X-linked signal and Sxl activity

From the repository root, run:

```bash
source source_me.sh && python3 -m illustrations.genetics.sxl_regulation.build
```

The default destination is `output/sxl_regulation/`. Use `--output-dir PATH`
to write elsewhere.

[The reference SVG](sxl_signal_flow.drawn.svg) preserves the original wording,
branch outcomes, and gene-name formatting. The recipe reconstructs it using
styled labels, boxes, and connectors. The four *Sxl* gene names are italic.
ON, OFF, and the protein name SXL are upright.

![X-linked signal amount controlling Sxl activity and sexual-development outcomes](../../../docs/screenshots/genetics_sxl_signal.webp)

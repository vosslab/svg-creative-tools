# Public health and environmental evidence

![Share of U.S. soybean acreage planted with herbicide-tolerant varieties, 1996 to 2024](../../../docs/screenshots/biotech_public_health_soybean.webp)

From the repository root, run:

```bash
source source_me.sh && python3 -m illustrations.biotech.public_health_and_environment.build
```

The default destination is `output/public_health_and_environment/`. Use `--output-dir PATH`
to write elsewhere.

The charts use [U.S. drug overdose death counts, 2014-2024](overdose_deaths.csv) and [annual U.S. herbicide-tolerant soybean acreage estimates, 1996-2024](ge_soybean_adoption.csv).

| Figure | Reference |
| --- | --- |
| `ge_soybean_adoption.drawn.svg` | [USDA ERS, adoption of genetically engineered crops, 1996-2024](https://ers.usda.gov/sites/default/files/_laserfiche/Charts/58020/biotechcrops2024_d.html?v=56818) |
| `overdose_deaths.drawn.svg` | [CDC NCHS, Drug overdose deaths in the United States, 2023-2024](https://www.cdc.gov/nchs/products/databriefs/db549.htm) |
| `review_decision.drawn.svg` | [WHO, Responsible use of the life sciences (2022)](https://www.who.int/publications/i/item/9789240056107) |

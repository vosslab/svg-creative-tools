# Biotechnology illustrations

The Biotechnology collection groups drawing code and source references by subject.
Run commands from the project root.

## Protein detection

The proteomics recipe takes an output filename
and draws a single western blot detection schematic. [western_detection.py](proteomics/western_detection.py)

```sh
source source_me.sh && python3 -m illustrations.biotech.proteomics.western_detection \
  _temp/western_detection.drawn.svg
```

![Primary and secondary antibodies linking a Western blot target to a visible signal](../../docs/screenshots/western_detection.webp)

Each builder below takes an output directory and writes SVGs with fixed filenames.
Use the same bootstrap and choose a scratch directory.

## Receptor and kinase signaling

The signaling builder writes `new_signaling_trial.drawn.svg`. [build.py](receptor_signaling/build.py),
[receptor signaling provenance](receptor_signaling/PROVENANCE.md)

```sh
source source_me.sh && python3 -m illustrations.biotech.receptor_signaling.build \
  --output-dir _temp/receptor_signaling
```

![A membrane receptor and kinase activate one response and inhibit another](../../docs/screenshots/biotech_receptor_signaling.webp)

## Inherited susceptibility and somatic events

- Run `illustrations.biotech.inherited_cancer.build` with `--output-dir _temp/inherited_cancer`
  to write `inherited_cancer.drawn.svg`. The builder uses the geometry in its source. Use an
  authorized local copy of `inherited_cancer_legacy.png` for visual comparison.
  [build.py](inherited_cancer/build.py), [inherited cancer provenance](inherited_cancer/PROVENANCE.md)

![Four stages from a proto-oncogene to an oncogene in a cancerous cell](../../docs/screenshots/biotech_inherited_cancer.webp)

## Research methods and evaluation

- Run `illustrations.biotech.biotechnology_evidence.build` with
  `--output-dir _temp/biotechnology_evidence` for separate figures on topics such as sample
  coding, fluorescence, and publication bias. [build.py](biotechnology_evidence/build.py),
  [biotechnology evidence provenance](biotechnology_evidence/PROVENANCE.md)
- Run `illustrations.biotech.research_ethics.build` with `--output-dir _temp/research_ethics`
  for separate figures on ethics questions, consent, public views, and correction records.
  [build.py](research_ethics/build.py), [research ethics provenance](research_ethics/PROVENANCE.md)

![A fluorescent protein absorbs shorter-wavelength light and emits longer-wavelength light](../../docs/screenshots/biotech_evidence_fluorescence.webp)

## Oversight, environment, and public health

- Run `illustrations.biotech.biotechnology_regulation.build` with
  `--output-dir _temp/biotechnology_regulation` for separate oversight and regulation
  schematics. [build.py](biotechnology_regulation/build.py),
  [biotechnology regulation provenance](biotechnology_regulation/PROVENANCE.md)
- Run `illustrations.biotech.public_health_and_environment.build` with
  `--output-dir _temp/public_health_and_environment` for two trend charts and a review decision
  diagram. The charts read [overdose_deaths.csv](public_health_and_environment/overdose_deaths.csv)
  and [ge_soybean_adoption.csv](public_health_and_environment/ge_soybean_adoption.csv).
  [build.py](public_health_and_environment/build.py),
  [public health and environment provenance](public_health_and_environment/PROVENANCE.md)

![Share of U.S. soybean acreage planted with herbicide-tolerant varieties, 1996 to 2024](../../docs/screenshots/biotech_public_health_soybean.webp)

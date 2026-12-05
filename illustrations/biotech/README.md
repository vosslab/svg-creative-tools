# Biotechnology illustrations

The Biotechnology collection groups drawing code and source references by subject.
Run a generator from the project root. For example, draw the western blot detection
schematic:

```sh
source source_me.sh && python3 -m illustrations.biotech.proteomics.western_detection \
  _temp/western_detection.drawn.svg
```

| Subject | Illustrations |
| --- | --- |
| Protein detection | [Proteomics](proteomics/) |
| Receptor and kinase signaling | [Receptor signaling](receptor_signaling/PROVENANCE.md) |
| Inherited susceptibility and somatic events | [Inherited cancer](inherited_cancer/PROVENANCE.md) |
| Research methods and evaluation | [Biotechnology evidence](biotechnology_evidence/PROVENANCE.md), [research ethics](research_ethics/PROVENANCE.md) |
| Oversight, environment, and public health | [Biotechnology regulation](biotechnology_regulation/PROVENANCE.md), [public health and environment](public_health_and_environment/PROVENANCE.md) |

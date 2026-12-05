# Genetics artwork

This page shows the prepared artwork layers used by the genetics SVG recipes.
The lossless WebPs are the recipe inputs. Prepared backgrounds preserve source
artwork around body regions redrawn by the recipes.

## Mitosis panel

![Prepared mitosis-panel background](cell_division/mitosis_panel/background.webp)

<details>
<summary>Mitosis masks and protection</summary>

![Mitosis-panel chromosome-body mask](cell_division/mitosis_panel/body-mask.webp)

![Mitosis-panel leader protection layer](cell_division/mitosis_panel/protected-leaders.webp)

</details>

## Meiosis panel

![Prepared meiosis-panel background](cell_division/meiosis_panel/background.webp)

<details>
<summary>Meiosis masks and protection</summary>

![Meiosis-panel chromosome-body mask](cell_division/meiosis_panel/body-mask.webp)

![Meiosis-panel foreground protection layer](cell_division/meiosis_panel/foreground-protection.webp)

</details>

## Hybrid chromosome figures

### Before, replication, separation

![Chromosome before replication artwork](cell_division/mixed/intro/sources/before_cleaned.webp)

![Chromosome replication artwork](cell_division/mixed/intro/sources/replication_cleaned.webp)

![Chromatid separation artwork](cell_division/mixed/intro/sources/separation_cleaned.webp)

<details>
<summary>Intro figure masks</summary>

![Chromosome before replication body mask](cell_division/mixed/intro/sources/before_body_mask.webp)

![Chromosome replication body mask](cell_division/mixed/intro/sources/replication_body_mask.webp)

![Chromatid separation body mask](cell_division/mixed/intro/sources/separation_body_mask.webp)

</details>

### Overview

![Meiosis overview reference artwork](cell_division/mixed/overview/sources/original_artwork.webp)

![Meiosis overview prepared cleanup layer](cell_division/mixed/overview/sources/body_cleanup.webp)

<details>
<summary>Overview figure mask</summary>

![Meiosis overview body mask](cell_division/mixed/overview/sources/body_mask.webp)

</details>

### Recombination

![Recombinant chromosomes artwork](cell_division/mixed/recombination/sources/cleaned_artwork.webp)

<details>
<summary>Recombination figure mask</summary>

![Recombinant chromosomes body mask](cell_division/mixed/recombination/sources/body_mask.webp)

</details>

## Inversion source crops

![Inversion loop callout source crop](inversions/source_artwork/inversion_loop_callout.webp)

![Inversion crop](inversions_and_translocations/source_artwork/inversion_exercise_source.webp)

## Verification records

These manifests record active WebP checksums:

- [mitosis manifest](cell_division/mitosis_panel/manifest.json)
- [meiosis manifest](cell_division/meiosis_panel/manifest.json)
- [hybrid source manifest](cell_division/mixed/frozen_input_hashes.json)

<details>
<summary>Pre-migration sources and source fingerprints</summary>

The entries below preserve the source identifiers used before the PNG-to-WebP
migration. They include local authoring inputs that are not gallery assets.
Paths are relative to this page unless they begin with `LOCAL_ONLY/`, which is
relative to the repository root. The deletion recipe accepts `--polytene` and
`--chromosome-5` to supply its two local inputs.

```text
cell_division/meiosis_panel/background.png
  0c51a3377e8becb3a03ed2ad2cfb21f428ad85891b1133c0964c080f49a6b855
cell_division/meiosis_panel/original.jpg
  dcf22878bc4b6977afea4b73b98e536a72c25e55e23c30abdbf60f765d9c62bb
cell_division/mitosis_panel/background.png
  4583fec3c346a0efc7cacc4fb326790f7a4cb6e4a3061fe17449fd88e7ce8b14
cell_division/mitosis_panel/mitosis.jpg
  1f42c15937330d7a9c149f6349a680f7d18bde77778e10ee8d3b11e7b6539960
cell_division/mitosis_panel/protected-leaders.png
  7b31b448ca6c1b5288fde496a0985d3776f1e539368cdb956b00b8d446b166f9
cell_division/mixed/crossovers/sources/crossovers_chiasmata.svg
  530274f854e7d0eb5f0af420a11056798c8450acf759205b2bdbb9713c6d0927
cell_division/mixed/intro/sources/before_cleaned.png
  4cfcb7edd47b46a4ac4898111b33cb1ca414eaaf205e9f066e2474615ca15e55
cell_division/mixed/intro/sources/chromatid_separation.svg
  759513c111854f1592dddccdcc7dec2f0b68c84042c882680056ee34ab85237b
cell_division/mixed/intro/sources/chromosome_before_replication.svg
  4d5817ddea21aa490889593e8a16917ab97a28878d479a8603d04ec5a43fbe22
cell_division/mixed/intro/sources/chromosome_replication.svg
  d70481c3febd67d410e42e76ccbfdf76dc5936e7035544f87a7f9bd0fe358d19
cell_division/mixed/intro/sources/replication_cleaned.png
  8b792546a750d1f655a823186626161ad8c8e46d02aa550dd7f9ef59677fb742
cell_division/mixed/intro/sources/separation_cleaned.png
  d0ecc600411a8686b40171f09a4958200e0a55ea87322e43ccd3a85037792933
cell_division/mixed/overview/sources/body_cleanup.png
  4f261928077b5f642bf56baf84e6fb34be55b2566b49aadc91d2df6a8292ea57
cell_division/mixed/overview/sources/meiosis_overview.svg
  a9da8a88cd94a4d3dcdccc14e27033e9f3df8d568fe753ed77d62fc188c4cf2f
cell_division/mixed/overview/sources/original_artwork.png
  38c0dcbb31f3ec8711415286903288aca4b0f2f57e7dcf183cdbafc57f717a89
cell_division/mixed/recombination/sources/cleaned_artwork.png
  9c051d34df2a4582eaed890440dfe9c488db04c97d3a6034f5e0f5e2815d966d
cell_division/mixed/recombination/sources/recombinant_chromosomes.svg
  0b65737531b36ec3a922dcd8d5c3e1dd8612ab037a73260c0c03d5c724940cc9
cell_division/mixed/recombination/sources/recombinant_chromosomes_review.svg
  73d7e182c26e7b5ddbe48aab8d90ad6b59929672980e31a8c31f76fbbe588da6
linkage/b31_micrograph_source.svg
  776283594e4b4c0183b61377232dfc8036a08e28a41ebc81100b0190ab0fc594
karyotypes/templates/karyotype_preparation.svg
  2ce1beba02dcb6b9c7c6222594cb033aedf975916d85cb1ae409a15fe7c29595
inversions/source_artwork/inversion_loop_callout.png
  7ea982fcd7dd45381f1003b56febe172a23b67b0436025bb6712c108494bd471
inversions/source_artwork/inversion_loop_callout.webp
  f49259aca5a9325b92e1a4e964e2cfc0dda423b9c76d5115bf87c774b54fdea1
inversions_and_translocations/source_artwork/inversion_exercise_source.png
  21eec189a0b24c096a7f2c19a7ef9eb9fd74f77c8877f5a9c38ea107d50822a6
inversions_and_translocations/source_artwork/inversion_exercise_source.webp
  838cba158e2a7300195fa5c7790043b9a59a2fc3d43471b56e26415eaa6b9c2c
LOCAL_ONLY/genetics/deletions/polytene_chromosomes.png
  archive member: Pictures/1000000100000297000001F40FF1B515.png
  45874c7a550b58000e9c73f16057989bb87c74dd59b88920ea08518fef7ce467
LOCAL_ONLY/genetics/deletions/chromosome_5.png
  archive member: Pictures/10000001000000F20000009DE3468877.png
  8ef7947e59e0d180556bffb743e6c95ef2ea646aafed63f35cf264c092f6c946
```

</details>

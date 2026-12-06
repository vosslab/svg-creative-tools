"""The inversion exercise uses equally sized bands for schematic loci."""

import pathlib

import lxml.etree
import pytest
import svgpathtools

import illustrations.genetics.inversions_and_translocations.rearrangement_figures


#============================================
def test_gene_band_width_survives_inversion_and_turn(tmp_path: pathlib.Path) -> None:
	path = tmp_path / 'inversion.svg'
	illustrations.genetics.inversions_and_translocations.rearrangement_figures.write_inversion_testcross(
		path, exercise=True)
	root = lxml.etree.parse(path)
	bands = root.xpath('//*[@class="gene-locus"]')
	marker_ids = [band.getparent().get('id') for band in bands]
	for stage in ('standard-', 'turn-interval-', 'inverted-'):
		assert any(marker_id.startswith(stage) for marker_id in marker_ids)
	widths = [svgpathtools.parse_path(band.get('d'))[0].length() for band in bands]
	assert min(widths) == pytest.approx(max(widths), abs=.001)

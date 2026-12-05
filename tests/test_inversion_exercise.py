"""The inversion exercise uses equally sized bands for schematic loci."""

import pathlib

import lxml.etree
import pytest
import svgpathtools

import illustrations.genetics.inversions_and_translocations.rearrangement_figures as figures


#============================================
def test_gene_band_width_survives_inversion_and_turn(tmp_path: pathlib.Path) -> None:
	path = tmp_path / 'inversion.svg'
	figures.write_inversion_testcross(path, exercise=True)
	root = lxml.etree.parse(path)
	bands = root.xpath('//*[@class="gene-locus"]')
	widths = [svgpathtools.parse_path(band.get('d'))[0].length() for band in bands]
	assert len(widths) == 15  # Five loci in each of the three states.
	assert min(widths) == pytest.approx(max(widths), abs=.001)

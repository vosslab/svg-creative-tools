"""Inversion figures keep schematic locus cards full size."""

import pathlib

import lxml.etree
import pytest
import svgpathtools

import svg_tools.parts

import illustrations.genetics.inversions.inversion_loops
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


#============================================
def test_straight_inversion_figures_keep_terminal_cards_full_size(tmp_path: pathlib.Path) -> None:
	illustrations.genetics.inversions.inversion_loops.write_paracentric_figures(tmp_path)
	illustrations.genetics.inversions.inversion_loops.write_pericentric_figures(tmp_path)
	names = ('paracentric_dicentric', 'paracentric_acentric',
		'pericentric_recombinant_a', 'pericentric_recombinant_d')
	terminal_widths, internal_widths = [], []
	for name in names:
		root = lxml.etree.parse(tmp_path / f'{name}.drawn.svg')
		cards = root.xpath('//*[@data-layer="gene-locus"]')
		assert len(cards) == 4
		assert root.xpath('//*[@data-layer="directional-texture"]')
		for card in cards:
			band = card.xpath('./*[@class="gene-locus"]')[0]
			left, right, _, _ = svgpathtools.parse_path(band.get('d')).bbox()
			widths = terminal_widths if card.get('data-gene') in ('A', 'D') else internal_widths
			widths.append(right - left)
	assert min(terminal_widths) == pytest.approx(max(internal_widths), abs=.001)


#============================================
def test_inversion_loop_chevrons_follow_reversed_material(monkeypatch: pytest.MonkeyPatch) -> None:
	"""The inverted homolog and its overpass follow reverse material direction."""
	loops = illustrations.genetics.inversions.inversion_loops
	captured = []
	real_render_path = loops.svg_tools.chromosomes.renderer.render_path

	def capture(*args: object, **kwargs: object) -> svg_tools.parts.SvgPart:
		captured.extend(kwargs['directional_textures'])
		return real_render_path(*args, **kwargs)

	monkeypatch.setattr(loops.svg_tools.chromosomes.renderer, 'render_path', capture)
	standard_pose = loops.svg_tools.chromosomes.surface.authored_centerline(loops.STANDARD_LOOP_PATH, closed=False)
	inverted_pose = loops.svg_tools.chromosomes.surface.authored_centerline(loops.INVERTED_LOOP_PATH, closed=False)
	loops._loop_chromatid('standard-loop', standard_pose, loops.STANDARD_LOCI)
	loops._loop_chromatid('inverted-loop', inverted_pose, loops.INVERTED_LOCI, inverted=True)
	loops._loop_overpass(inverted_pose)
	standard, inverted, overpass = captured
	assert standard.start < standard.stop
	assert inverted.start > inverted.stop
	assert overpass.start > overpass.stop
	main_start = inverted_pose[0].length()
	assert inverted.phase == pytest.approx(main_start)
	assert overpass.phase == pytest.approx(main_start - loops.LOOP_WIDTH)

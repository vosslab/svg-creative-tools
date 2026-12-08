"""Protect material coordinates and native ends in chromosome artwork."""

import pytest
import lxml.etree
import svgpathtools

import svg_tools.chromosomes.renderer
import svg_tools.chromosomes.topology


#============================================
def test_curved_chromatid_anchors_follow_source_arc_distance() -> None:
	model = svg_tools.chromosomes.topology.chromosome('A', length=120, centromere=.43, genes={'rb+': .24})
	part = svg_tools.chromosomes.renderer.render('A', model, points=((10, 20), (55, 29), (115, 18)),
		width=16, scale=1.5, palette={('A', 'body'): '#00775F'})
	root = lxml.etree.fromstring(part.fragment)
	path = svgpathtools.parse_path(root.find('./g[@data-layer="body"]/path').attrib['d'])
	for anchor, fraction in (('centromere', .43), ('gene:A/A/rb%2B', .24)):
		point = path.point(path.ilength(path.length()*fraction))
		assert part.anchors[anchor] == pytest.approx((point.real, point.imag))


#============================================
def test_split_fragment_marks_the_cut_and_retains_its_native_end_cap() -> None:
	model = svg_tools.chromosomes.topology.chromosome('A', length=100)
	left, right = svg_tools.chromosomes.topology.split(model, .4)
	for fragment, cap_edge, expected_end in ((left, 0, 0), (right, 1, right.length)):
		part = svg_tools.chromosomes.renderer.render_path('fragment', fragment, f'M 0 0 H {fragment.length}',
			palette={('A', 'body'): '#3479A8'}, mark_cuts=True)
		root = lxml.etree.fromstring(part.fragment)
		cap, = root.findall('.//path[@data-layer="telomere"]')
		cap_bounds = svgpathtools.parse_path(cap.attrib['d']).bbox()
		assert cap_bounds[cap_edge] == pytest.approx(expected_end)
		mark, = root.findall('.//g[@data-layer="break"]')
		outline, white = mark
		assert (outline.get('fill'), white.get('fill')) == ('#131313', '#FFFFFF')
		left, right, _, _ = svgpathtools.parse_path(outline.get('d')).bbox()
		assert (left > fragment.length/2 if cap_edge == 0 else right < fragment.length/2)


#============================================
def test_join_beside_centromere_keeps_both_marks_visible() -> None:
	topology = svg_tools.chromosomes.topology
	first = topology.chromosome('A', length=100, centromere=.47)
	second = topology.chromosome('B', length=100)
	left, _ = topology.split(first, .5)
	_, right = topology.split(second, .5)
	part = svg_tools.chromosomes.renderer.render_path('joined', topology.join(left, right),
		'M 0 0 H 100', width=20, palette={('A', 'body'): '#246AB2', ('B', 'body'): '#BD333B'})
	root = lxml.etree.fromstring(part.fragment)
	assert part.anchors['centromere'] == pytest.approx((47, 0))
	assert root.find('.//g[@data-layer="break"]') is None
	mark, = root.findall('.//g[@data-layer="junction"]')
	left_edge, _, _, _ = svgpathtools.parse_path(mark[0].get('d')).bbox()
	assert left_edge > 47 + 20*16/30


#============================================
def test_ring_draws_closed_material_without_telomeres() -> None:
	model = svg_tools.chromosomes.topology.chromosome('A', length=200)
	_, tail = svg_tools.chromosomes.topology.split(model, .2)
	internal, _ = svg_tools.chromosomes.topology.split(tail, .75)
	part = svg_tools.chromosomes.renderer.render_ring('ring', internal, center=(150, 90), width=14,
		scale=2, palette={('A', 'body'): '#3479A8'})
	root = lxml.etree.fromstring(part.fragment)
	body = root.find('./g[@data-layer="body"]')
	path = svgpathtools.parse_path(body.find('./path').get('d'))
	assert path.isclosed()
	assert path.length() == pytest.approx(internal.length*2)
	assert body.find('./path[@data-layer="telomere"]') is None

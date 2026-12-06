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
def test_split_fragment_has_only_its_native_end_cap() -> None:
	model = svg_tools.chromosomes.topology.chromosome('A', length=100)
	left, right = svg_tools.chromosomes.topology.split(model, .4)
	for fragment, cap_edge, expected_end in ((left, 0, 0), (right, 1, right.length)):
		part = svg_tools.chromosomes.renderer.render('fragment', fragment, points=((0, 0), (100, 0)),
			palette={('A', 'body'): '#3479A8'})
		root = lxml.etree.fromstring(part.fragment)
		cap, = root.findall('.//path[@data-layer="telomere"]')
		cap_bounds = svgpathtools.parse_path(cap.attrib['d']).bbox()
		assert cap_bounds[cap_edge] == pytest.approx(expected_end)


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

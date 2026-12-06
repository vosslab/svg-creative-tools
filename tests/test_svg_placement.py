"""Placement preserves geometry and local references."""

import lxml.etree
import pytest

import svg_tools.chromosomes.renderer
import svg_tools.parts


def test_transform_and_layout() -> None:
	part = svg_tools.parts.SvgPart('<rect/>', (0, 0, 10, 20), {'tip': (10, 0)})
	placed = svg_tools.parts.transform(part, x=30, y=5, rotation=90, scale=2)
	assert placed.bounds == pytest.approx((-10, 5, 30, 25))
	assert placed.anchors['tip'] == pytest.approx((30, 25))
	aligned = svg_tools.parts.align([part, placed], 'top', 7)
	assert [p.bounds[1] for p in aligned] == pytest.approx([7, 7])
	spaced = svg_tools.parts.distribute(aligned, 'x', 4)
	assert spaced[1].bounds[0] - spaced[0].bounds[2] == pytest.approx(4)
	combined = svg_tools.parts.group({'first': spaced[0], 'second': spaced[1]})
	assert combined.anchors['second.tip'] == pytest.approx(spaced[1].anchors['tip'])
	assert combined.bounds[2] == pytest.approx(spaced[1].bounds[2])


def test_group_repeated_chromosome_ids_and_references() -> None:
	segment = svg_tools.chromosomes.renderer.Segment('A', '#FFFFFF', 40)
	model = svg_tools.chromosomes.renderer.Chromosome((segment, segment),
		(svg_tools.chromosomes.renderer.Centromere(1),))
	part = svg_tools.chromosomes.renderer.chromosome_part('chrom', model, orientation='vertical')
	combined = svg_tools.parts.group({'one': part, 'two': svg_tools.parts.transform(part, x=80)})
	root = lxml.etree.fromstring(combined.fragment)
	ids = [el.attrib['id'] for el in root.iter() if 'id' in el.attrib]
	assert len(ids) == len(set(ids))
	assert len(root) == 2
	for copy in root:
		local_ids = {element.get('id') for element in copy.iter() if 'id' in element.attrib}
		clip = next(element.get('clip-path') for element in copy.iter() if 'clip-path' in element.attrib)
		assert clip[5:-1] in local_ids

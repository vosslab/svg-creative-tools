"""Protect contact geometry when placing SVG parts."""

import pytest

import svg_tools._xml
import svg_tools.parts
import svg_tools.organelles.parts


#============================================
def test_place_anchor_rotates_before_matching_contact() -> None:
	part = svg_tools.parts.SvgPart('<rect/>', (0, 0, 4, 2),
		{'contact': (4, 1), 'center': (2, 1)})
	placed = svg_tools.parts.place_anchor(part, 'contact', (10, 12), rotation=90)
	assert placed.anchors['contact'] == pytest.approx((10, 12))
	assert placed.anchors['center'] == pytest.approx((10, 10))


#============================================
@pytest.mark.parametrize('kind', (
	'smooth_er', 'central_vacuole', 'contractile_vacuole', 'digestive_vacuole',
	'nucleolus', 'peroxisome', 'flagellum',
))
@pytest.mark.parametrize(('width', 'height'), ((24, 16), (160, 58)))
def test_organelle_can_be_colored_and_placed(kind: str, width: float, height: float) -> None:
	color = '#78abcd'
	part = svg_tools.organelles.parts.organelle(kind=kind, width=width, height=height, color=color)
	art = svg_tools._xml.parse(f'<g>{part.fragment}</g>')
	assert any(color in (element.get('fill'), element.get('stroke')) for element in art.iter())
	assert part.anchors['center'] == (0, 0)
	left, top, right, bottom = part.bounds
	for name in ('left', 'right', 'top', 'bottom'):
		x, y = part.anchors[name]
		assert left <= x <= right and top <= y <= bottom

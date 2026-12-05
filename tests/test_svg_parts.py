"""Check local part geometry and renderer adapters."""

import math
import pytest

import svg_tools.parts


#============================================
def test_part_validates_geometry() -> None:
	part = svg_tools.parts.SvgPart('<circle/>', (-1, -1, 1, 1), {'center': (0, 0)})
	assert part.anchors['center'] == (0, 0)
	with pytest.raises(ValueError):
		svg_tools.parts.SvgPart('', (0, 0, math.inf, 1), {})
	with pytest.raises(ValueError):
		svg_tools.parts.SvgPart('', (0, 0, 1, 1), {'bad': (math.nan, 0)})


#============================================
def test_place_anchor_rotates_before_matching_contact() -> None:
	part = svg_tools.parts.SvgPart('<rect/>', (0, 0, 4, 2),
		{'contact': (4, 1), 'center': (2, 1)})
	placed = svg_tools.parts.place_anchor(part, 'contact', (10, 12), rotation=90)
	assert placed.anchors['contact'] == pytest.approx((10, 12))
	assert placed.anchors['center'] == pytest.approx((10, 10))

"""Shared annotation parts preserve authored geometry and feature targets."""

import pytest

from svg_tools import annotations


#============================================
def test_curved_connector_uses_curve_extent_and_final_tangent() -> None:
	connector = annotations.curved_connector('M 0 0 Q 50 100 100 0', stroke_width=4,
		head='filled', head_size=10)
	assert connector.anchors['start'] == (0, 0)
	assert connector.anchors['end'] == (100, 0)
	assert connector.bounds[1:] == pytest.approx((-2, 102, 52))
	assert '<polygon' in connector.fragment


#============================================
def test_feature_callout_returns_placed_part_with_each_target_anchor() -> None:
	callout = annotations.feature_callout('feature', position=(100, 25),
		targets=((100, 80), (140, 80)))
	assert callout.anchors['center'] == (100, 25)
	assert callout.anchors['target_0'] == (100, 80)
	assert callout.anchors['target_1'] == (140, 80)
	assert callout.bounds[3] >= 81
	assert callout.fragment.count('<polyline') == 4

"""Shared annotation parts preserve authored geometry and feature targets."""

from svg_tools import annotations


#============================================
def test_curved_connector_bounds_include_the_stroked_curve() -> None:
	connector = annotations.curved_connector('M 0 0 Q 50 100 100 0', stroke_width=4,
		head='filled', head_size=10)
	# The curve peaks at y=50 and the stroke extends another two units.
	assert connector.bounds[3] >= 52


#============================================
def test_feature_callout_returns_placed_part_with_each_target_anchor() -> None:
	callout = annotations.feature_callout('feature', position=(100, 25),
		targets=((100, 80), (140, 80)))
	assert callout.anchors['target_0'] == (100, 80)
	assert callout.anchors['target_1'] == (140, 80)
	assert callout.bounds[3] > 80

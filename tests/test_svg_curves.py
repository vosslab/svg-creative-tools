"""Protect distance and orientation contracts used by curved illustrations."""

import math

import pytest

import svg_tools.curves
import svgpathtools


def test_straight_spacing_and_endpoint() -> None:
	samples = svg_tools.curves.sample_curve("M 0 0 L 10 0", spacing=2)
	for sample, x in zip(samples, range(0, 11, 2), strict=True):
		assert sample == pytest.approx((x, 0, 0))
	assert len(svg_tools.curves.sample_curve("M 0 0 L 10 0", spacing=3)) == 4


def test_curve_tangents_and_distance() -> None:
	samples = svg_tools.curves.sample_curve("M 0 0 C 0 10 10 10 10 0", spacing=5)
	assert len(samples) == 5
	assert samples[0] == pytest.approx((0, 0, 90))
	assert samples[-1] == pytest.approx((10, 0, -90))
	assert samples[2] == pytest.approx((5, 7.5, 0))


def test_distance_at_coordinate_follows_monotone_curve() -> None:
	path = svgpathtools.parse_path('M 0 0 C 0 100 100 100 100 200')
	distance = svg_tools.curves.distance_at_coordinate(path, 75, axis='x')
	point = path.point(path.ilength(distance))
	assert point.real == pytest.approx(75)


def test_distance_at_coordinate_handles_decreasing_endpoints() -> None:
	path = svgpathtools.parse_path('M 10 0 L 0 20')
	assert svg_tools.curves.distance_at_coordinate(path, 10, axis='x') == 0
	assert svg_tools.curves.distance_at_coordinate(path, 0, axis='x') == path.length()
	assert svg_tools.curves.distance_at_coordinate(path, 0, axis='y') == 0
	assert svg_tools.curves.distance_at_coordinate(path, 20, axis='y') == path.length()
	assert svg_tools.curves.distance_at_coordinate(path, 5, axis='x') == pytest.approx(path.length()/2)
	assert svg_tools.curves.distance_at_coordinate(path, 10, axis='y') == pytest.approx(path.length()/2)


def test_distance_at_coordinate_rejects_unsupported_queries() -> None:
	path = svgpathtools.parse_path('M 0 0 L 10 10')
	with pytest.raises(ValueError, match='outside'):
		svg_tools.curves.distance_at_coordinate(path, 11, axis='x')
	with pytest.raises(ValueError, match='Axis'):
		svg_tools.curves.distance_at_coordinate(path, 5, axis='z')


@pytest.mark.parametrize("spacing", [0, -1, math.inf, math.nan])
def test_invalid_spacing(spacing: float) -> None:
	with pytest.raises(ValueError, match="Spacing"):
		svg_tools.curves.sample_curve("M 0 0 L 10 0", spacing=spacing)


def test_zero_length_path() -> None:
	with pytest.raises(ValueError, match="Path length"):
		svg_tools.curves.sample_curve("M 0 0 L 0 0", spacing=1)

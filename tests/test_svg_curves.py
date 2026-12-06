"""Protect distance and orientation contracts used by curved illustrations."""

import pytest

import svg_tools.curves
import svgpathtools


def test_spacing_does_not_append_an_off_interval_endpoint() -> None:
	samples = svg_tools.curves.sample_curve("M 0 0 L 10 0", spacing=3)
	assert [sample[0] for sample in samples] == pytest.approx([0, 3, 6, 9])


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


def test_distance_at_coordinate_handles_decreasing_coordinates() -> None:
	path = svgpathtools.parse_path('M 10 0 L 0 20')
	assert svg_tools.curves.distance_at_coordinate(path, 5, axis='x') == pytest.approx(path.length()/2)

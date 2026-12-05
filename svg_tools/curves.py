"""Distance-based placement along SVG paths."""

import math

import svgpathtools


#============================================
def distance_at_coordinate(path: svgpathtools.Path, coordinate: float, *, axis: str) -> float:
	"""Return arc distance where a strictly monotone path reaches an x or y coordinate.

	The requested axis must change strictly monotonically from the path start to its end.
	Coordinates at either endpoint return its exact arc-distance endpoint; coordinates
	outside that closed endpoint span raise ValueError.
	"""
	if axis not in ('x', 'y'):
		raise ValueError("Axis must be 'x' or 'y'")
	if not math.isfinite(coordinate):
		raise ValueError('Coordinate must be finite')
	if not path or not path.iscontinuous():
		raise ValueError('Supply a nonempty continuous path')
	start = path.start.real if axis == 'x' else path.start.imag
	end = path.end.real if axis == 'x' else path.end.imag
	if start == end:
		raise ValueError(f'Path endpoints must have distinct {axis} coordinates')
	if coordinate == start:
		return 0.0
	length = path.length()
	if coordinate == end:
		return length
	minimum, maximum = sorted((start, end))
	if coordinate < minimum or coordinate > maximum:
		raise ValueError(f'Coordinate {coordinate} is outside the path {axis} span')
	increasing = end > start
	low, high = 0.0, 1.0
	# Bisection resolves the normalized SVG-path parameter to double precision.
	for _ in range(53):
		middle = (low + high) / 2
		point = path.point(middle)
		value = point.real if axis == 'x' else point.imag
		if (value < coordinate) == increasing:
			low = middle
		else:
			high = middle
	distance = path.length(0, (low + high) / 2)
	return distance


#============================================
def sample_curve(path_d: str, *, spacing: float) -> list[tuple[float, float, float]]:
	"""Return x, y, and tangent angle in degrees at regular path distances.

	The start is included. The end is included only when its distance is a whole
	spacing interval, allowing for floating-point rounding.
	"""
	if not math.isfinite(spacing) or spacing <= 0:
		raise ValueError("Spacing must be finite and positive")
	path = svgpathtools.parse_path(path_d)
	length = path.length()
	if not math.isfinite(length) or length <= 0:
		raise ValueError("Path length must be finite and positive")
	count = math.floor(length / spacing)
	samples = []
	for index in range(count + 1):
		distance = min(index * spacing, length)
		parameter = path.ilength(distance) if distance else 0.0
		point = path.point(parameter)
		tangent = path.unit_tangent(parameter)
		angle = math.degrees(math.atan2(tangent.imag, tangent.real))
		samples.append((point.real, point.imag, angle))
	if math.isclose((count + 1) * spacing, length, rel_tol=1e-12, abs_tol=1e-12):
		point = path.point(1.0)
		tangent = path.unit_tangent(1.0)
		angle = math.degrees(math.atan2(tangent.imag, tangent.real))
		samples.append((point.real, point.imag, angle))
	return samples

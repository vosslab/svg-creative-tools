"""Rough endoplasmic reticulum as a projected helicoidal cisterna."""

import math

import lxml.etree

import svg_tools._style
import svg_tools.parts


#============================================
def _project(angle: float, across: float, width: float, height: float) -> tuple[float, float]:
	"""Project a radial ruling between eccentric inner and outer helical rims."""
	c = math.cos(angle)
	s = math.sin(angle)
	inner_x = .06 + .20 * c
	outer_x = .46 * c + .022 * math.sin(2 * angle) * s
	inner_depth = .085 * s
	outer_depth = .165 * s * (1 - .30 * c) - .016 * math.sin(2 * angle)
	# Each revolution descends one pitch. Depth tilts toward the viewer.
	level = -.027 + .33 * (angle / math.tau - 1) + .095 * (angle - math.tau - s) / math.tau
	x = inner_x + across * (outer_x - inner_x)
	y = level + inner_depth + across * (outer_depth - inner_depth)
	return x * width, y * height


#============================================
def _path(group: lxml.etree._Element, points: list[tuple[float, float]], role: str,
	fill: str, close: bool = False) -> lxml.etree._Element:
	"""Write one projected face or visible contour."""
	d = 'M ' + ' L '.join(f'{x:.6g},{y:.6g}' for x, y in points)
	attrs = {'d': d + (' Z' if close else ''), 'fill': fill, 'data-role': role}
	if close:
		attrs['stroke'] = 'none'
	return lxml.etree.SubElement(group, 'path', attrs)


#============================================
def _clears_rim(x: float, y: float, edges: list[list[tuple[float, float]]],
	clearance: float) -> bool:
	"""Keep the whole ribosome inside the projected membrane outline."""
	for edge in edges:
		for (ax, ay), (bx, by) in zip(edge, edge[1:]):
			dx, dy = bx - ax, by - ay
			fraction = ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)
			fraction = max(0, min(1, fraction))
			if math.hypot(x - ax - fraction * dx, y - ay - fraction * dy) < clearance:
				return False
	return True


#============================================
def render(width: float, height: float, color: str) -> svg_tools.parts.SvgPart:
	"""Draw one sheet between its two open ends through just over two turns."""
	svg_tools._style.validate_dimensions(width, height)
	group = lxml.etree.Element('g', svg_tools._style.outline(width, height))
	ink = group.get('stroke')
	stroke = float(group.get('stroke-width'))
	thickness = .047 * height
	extents = []
	# Paint lower turns first, then the back and front halves of each turn.
	for turn in (2, 1, 0):
		for front in (False, True):
			start = max(-math.pi / 4, turn * math.tau - (0 if front else math.pi))
			end = min(4.12 * math.pi, turn * math.tau + (math.pi if front else 0))
			angles = [start + (end - start) * step / 32 for step in range(33)]
			inner = [_project(angle, 0, width, height) for angle in angles]
			outer = [_project(angle, 1, width, height) for angle in angles]
			extents.extend(inner + outer)
			# The viewer sees the inner wall at the back, the outer wall at the front.
			rim = outer if front else inner
			lower = [(x, y + thickness) for x, y in rim]
			if start == -math.pi / 4:
				cap = [inner[0], outer[0]]
				cap += [(x, y + thickness) for x, y in cap[::-1]]
				_path(group, cap, 'terminal-face', color, True)
				_path(group, cap + cap[:1], 'terminal-rim', 'none')
			hidden = inner if front else outer
			hidden_lower = [(x, y + thickness) for x, y in hidden]
			_path(group, hidden + hidden_lower[::-1], 'sheet-edge', color, True)
			_path(group, hidden_lower, 'membrane-rim', 'none').set('stroke-opacity', '.38')
			# Underpaint the shared radial edge to avoid a rasterizer hairline.
			if front:
				for i in (0, -1):
					if i == -1 and end == 4.12 * math.pi:
						continue
					seam = _path(group, [inner[i], outer[i]], 'sheet-joint', 'none')
					seam.set('stroke', color)
			_path(group, inner + outer[::-1], 'sheet-face', color, True)
			wall = rim + lower[::-1]
			_path(group, wall, 'sheet-edge', color, True)
			_path(group, wall, 'sheet-shadow', ink, True).set('fill-opacity', '.25' if front else '.52')
			for edge in (inner, outer, lower):
				contour = _path(group, edge, 'membrane-rim', 'none')
				if edge is hidden or not front:
					contour.set('stroke-opacity', '.55')
					contour.set('stroke-width', str(stroke * .72))
			radius = .014 * min(width, height)
			edges = [inner, outer, [inner[0], outer[0]], [inner[-1], outer[-1]]]
			for fraction, offset in ((.43, .15), (.78, .55)):
				for i in range(7):
					angle = start + (i + offset) * math.pi / 7
					if angle >= end - .06:
						break
					x, y = _project(angle, fraction, width, height)
					if not _clears_rim(x, y, edges, radius + stroke / 2):
						continue
					lxml.etree.SubElement(group, 'circle', {
						'cx': f'{x:.6g}', 'cy': f'{y:.6g}', 'r': str(radius),
						'fill': ink, 'fill-opacity': '.85', 'stroke': 'none', 'data-role': 'ribosome',
					})
			if start == -math.pi / 4 or end == 4.12 * math.pi:
				index = 0 if start == -math.pi / 4 else -1
				cap = [inner[index], outer[index]]
				_path(group, cap, 'terminal-edge', 'none')
				if index == -1:
					cap += [(x, y + thickness) for x, y in cap[::-1]]
					_path(group, cap, 'terminal-face', color, True)
					_path(group, cap + cap[:1], 'terminal-rim', 'none')
	left = min(extents, key=lambda p: p[0])
	right = _project(math.tau, 1, width, height)
	top = min(extents, key=lambda p: p[1])
	bottom = max(extents, key=lambda p: p[1])
	anchors = {'center': (0, 0), 'left': left, 'right': right, 'top': top,
		'bottom': (bottom[0], bottom[1] + thickness)}
	bounds = (left[0] - stroke / 2, top[1] - stroke / 2,
		right[0] + stroke / 2, bottom[1] + thickness + stroke / 2)
	return svg_tools.parts.SvgPart(lxml.etree.tostring(group, encoding='unicode'), bounds, anchors)

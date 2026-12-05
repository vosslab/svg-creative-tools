"""Editable, locally positioned workflow nodes and authored connectors."""

import math

import lxml.etree
import svgpathtools

import svg_tools._xml
import svg_tools.parts
import svg_tools.text


#============================================
def box(label: str | list[svg_tools.text.TextRun], width: float, height: float, fill: str, *, shape: str = 'process',
	font_size: float = 16, stroke: str = '#344651', stroke_width: float = 2) -> svg_tools.parts.SvgPart:
	"""Create a process box or decision diamond centered on the local origin.

	Labels or styled text runs wrap inside the shape and raise ValueError when they cannot fit.
	"""
	if (shape not in ('process', 'decision') or not all(math.isfinite(v) and v > 0
		for v in (width, height, font_size, stroke_width))):
		raise ValueError('Shape and positive finite dimensions are required')
	available_width = width * (.46 if shape == 'decision' else .85)
	available_height = height * (.46 if shape == 'decision' else .8)
	runs = [svg_tools.text.TextRun(label)] if isinstance(label, str) else label
	text = svg_tools.text.wrapped_text(0, 0, runs,
		width=available_width, height=available_height, size=font_size, color=stroke)
	text = svg_tools.parts.transform(text, x=-(text.bounds[0] + text.bounds[2])/2,
		y=-(text.bounds[1] + text.bounds[3])/2)
	w, h = width/2, height/2
	if shape == 'decision' and (max(abs(text.bounds[0]), abs(text.bounds[2]))/w
		+ max(abs(text.bounds[1]), abs(text.bounds[3]))/h > 1):
		raise ValueError('Text overflows the decision diamond')
	group = lxml.etree.Element('g')
	paint = lxml.etree.SubElement(group, 'g', {'fill': fill, 'stroke': stroke,
		'stroke-width': str(stroke_width), 'stroke-linejoin': 'round'})
	if shape == 'process':
		lxml.etree.SubElement(paint, 'rect', {'x': str(-w), 'y': str(-h),
			'width': str(width), 'height': str(height), 'rx': '8'})
	else:
		lxml.etree.SubElement(paint, 'polygon', {'points': f'0,{-h} {w},0 0,{h} {-w},0'})
	group.append(svg_tools._xml.parse(text.fragment))
	fragment = lxml.etree.tostring(group, encoding='unicode')
	margin = stroke_width/2
	bounds = (min(-w-margin, text.bounds[0]), min(-h-margin, text.bounds[1]),
		max(w+margin, text.bounds[2]), max(h+margin, text.bounds[3]))
	return svg_tools.parts.SvgPart(fragment, bounds, {'center': (0, 0), 'left': (-w, 0),
		'right': (w, 0), 'top': (0, -h), 'bottom': (0, h)})


#============================================
def connector(points: list[tuple[float, float]], *, kind: str = 'activation',
	color: str = '#344651', stroke_width: float = 2, head_size: float = 10
	) -> svg_tools.parts.SvgPart:
	"""Connect authored points; heads follow the final nonzero segment.

	Binding, bracket, and callout draw plain lines; indirect draws a dashed line.
	Use text.label or text.wrapped_text for branch and callout labels.
	"""
	if (kind not in ('activation', 'inhibition', 'binding', 'indirect', 'bracket', 'callout')
		or len(points) < 2 or not all(len(p) == 2 and all(math.isfinite(v) for v in p) for p in points)
		or not all(math.isfinite(v) and v > 0 for v in (stroke_width, head_size))):
		raise ValueError('Invalid connector geometry or kind')
	end = points[-1]
	previous = next((p for p in reversed(points[:-1]) if p != end), None)
	if previous is None:
		raise ValueError('Connector requires a nonzero segment')
	dx, dy = end[0]-previous[0], end[1]-previous[1]
	length = math.hypot(dx, dy)
	ux, uy = dx/length, dy/length
	px, py = -uy, ux
	geometry = ' '.join(f'{x},{y}' for x, y in points)
	group = lxml.etree.Element('g', {'fill': 'none', 'stroke': color, 'stroke-width': str(stroke_width),
		'stroke-linecap': 'round', 'stroke-linejoin': 'round'})
	line = lxml.etree.SubElement(group, 'polyline', {'points': geometry})
	if kind == 'indirect':
		line.set('stroke-dasharray', '6 5')
	head_points = []
	if kind == 'activation':
		head_points = [(end[0]-head_size*ux + head_size*.5*px, end[1]-head_size*uy + head_size*.5*py),
			end, (end[0]-head_size*ux - head_size*.5*px, end[1]-head_size*uy - head_size*.5*py)]
	elif kind == 'inhibition':
		head_points = [(end[0]+head_size*.5*px, end[1]+head_size*.5*py),
			(end[0]-head_size*.5*px, end[1]-head_size*.5*py)]
	if head_points:
		lxml.etree.SubElement(group, 'polyline', {'points': ' '.join(f'{x},{y}' for x, y in head_points)})
	fragment = lxml.etree.tostring(group, encoding='unicode')
	all_points = list(points) + head_points
	margin = stroke_width/2
	bounds = (min(p[0] for p in all_points)-margin, min(p[1] for p in all_points)-margin,
		max(p[0] for p in all_points)+margin, max(p[1] for p in all_points)+margin)
	return svg_tools.parts.SvgPart(fragment, bounds, {'start': points[0], 'end': end})


#============================================
def curved_connector(path_d: str, *, color: str = '#344651', stroke_width: float = 2,
	head: str = 'open', head_size: float = 10) -> svg_tools.parts.SvgPart:
	"""Draw an authored SVG path with an arrowhead aligned to its final tangent.

	``head='filled'`` provides a native marker-like arrowhead without an SVG ID;
	``head='open'`` matches :func:`connector` activation heads.
	"""
	if (not isinstance(path_d, str) or head not in ('filled', 'open')
		or not all(math.isfinite(value) and value > 0 for value in (stroke_width, head_size))):
		raise ValueError('A path, positive paint dimensions, and a known head are required')
	path = svgpathtools.parse_path(path_d)
	if not path:
		raise ValueError('Connector path must contain a segment')
	final = next((segment for segment in reversed(path) if segment.length() > 0), None)
	if final is None:
		raise ValueError('Connector path requires a nonzero segment')
	tangent = final.unit_tangent(1)
	if not all(math.isfinite(value) for value in (tangent.real, tangent.imag)):
		raise ValueError('Connector path must have a finite final tangent')
	end = final.end
	ux, uy = tangent.real, tangent.imag
	px, py = -uy, ux
	base_left = (end.real-head_size*ux + head_size*.5*px, end.imag-head_size*uy + head_size*.5*py)
	base_right = (end.real-head_size*ux - head_size*.5*px, end.imag-head_size*uy - head_size*.5*py)
	end_point = (end.real, end.imag)
	group = lxml.etree.Element('g', {'fill': 'none', 'stroke': color, 'stroke-width': str(stroke_width),
		'stroke-linecap': 'round', 'stroke-linejoin': 'round'})
	lxml.etree.SubElement(group, 'path', {'d': path_d})
	if head == 'filled':
		lxml.etree.SubElement(group, 'polygon', {'points': ' '.join(
			f'{x},{y}' for x, y in (base_left, end_point, base_right)), 'fill': color, 'stroke': 'none'})
		head_points = (base_left, end_point, base_right)
	else:
		lxml.etree.SubElement(group, 'polyline', {'points': ' '.join(
			f'{x},{y}' for x, y in (base_left, end_point, base_right))})
		head_points = (base_left, end_point, base_right)
	xmin, xmax, ymin, ymax = path.bbox()
	margin = stroke_width/2
	head_margin = 0 if head == 'filled' else margin
	bounds = (min(xmin-margin, *(point[0]-head_margin for point in head_points)),
		min(ymin-margin, *(point[1]-head_margin for point in head_points)),
		max(xmax+margin, *(point[0]+head_margin for point in head_points)),
		max(ymax+margin, *(point[1]+head_margin for point in head_points)))
	fragment = lxml.etree.tostring(group, encoding='unicode')
	return svg_tools.parts.SvgPart(fragment, bounds,
		{'start': (path.start.real, path.start.imag), 'end': end_point})


#============================================
def feature_callout(text: str, *, position: tuple[float, float], targets: tuple[tuple[float, float], ...],
	font_size: float = 24, height: float = 38, fill: str = '#FFFFFF', stroke: str = '#344651',
	stroke_width: float = 1.6, connector_color: str = '#526E76', connector_width: float = 2.2,
	head_size: float = 8) -> svg_tools.parts.SvgPart:
	"""Return a measured label bubble and open leaders to its named features."""
	if (not isinstance(text, str) or not text or len(position) != 2 or not targets
		or not all(len(point) == 2 and all(math.isfinite(value) for value in point)
			for point in (position, *targets))
		or not all(math.isfinite(value) and value > 0
			for value in (font_size, height, stroke_width, connector_width, head_size))):
		raise ValueError('A label, finite feature positions, and positive paint dimensions are required')
	left, _, right, _ = svg_tools.text.measure_text(text, size=font_size, bold=True)
	bubble = box([svg_tools.text.TextRun(text, bold=True)], (right-left)*1.23 + 8, height, fill,
		font_size=font_size, stroke=stroke, stroke_width=stroke_width)
	bubble = svg_tools.parts.transform(bubble, x=position[0], y=position[1])
	leaders = []
	for target in targets:
		edge = bubble.anchors['bottom' if target[1] > position[1] else 'top']
		leaders.append(connector([edge, target], color=connector_color,
			stroke_width=connector_width, head_size=head_size))
	bounds = svg_tools.parts.union_bounds(bubble.bounds, *(leader.bounds for leader in leaders))
	anchors = {**bubble.anchors, **{f'target_{index}': target for index, target in enumerate(targets)}}
	return svg_tools.parts.SvgPart('<g>' + ''.join(leader.fragment for leader in leaders)
		+ bubble.fragment + '</g>', bounds, anchors)

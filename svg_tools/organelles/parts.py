"""Standalone organelle artwork centered at the caller's local origin."""

import collections.abc

import lxml.etree

import svg_tools._style
import svg_tools._xml
import svg_tools.organelles.bodies
import svg_tools.organelles.flagellum
import svg_tools.organelles.rough_er
import svg_tools.organelles.smooth_er
import svg_tools.organelles.vacuoles
import svg_tools.parts


#============================================
def nucleus(*, width: float, height: float, color: str) -> svg_tools.parts.SvgPart:
	"""Draw a nucleus without automatically adding nucleoli or chromosomes."""
	part = _oval(width, height, color)
	group = svg_tools._xml.parse(part.fragment)
	group.insert(1, lxml.etree.Element('ellipse', {
		'cx': '0', 'cy': '0', 'rx': str(.435 * width), 'ry': str(.435 * height),
		'fill': 'none', 'stroke-width': str(.5 * float(group.attrib['stroke-width']))}))
	return svg_tools.parts.SvgPart(lxml.etree.tostring(group, encoding='unicode'),
		part.bounds, part.anchors)


#============================================
def nucleolus(*, width: float, height: float, color: str) -> svg_tools.parts.SvgPart:
	"""Draw one nucleolus as a separate, caller-placed part."""
	return svg_tools.organelles.bodies.nucleolus(width=width, height=height, color=color)


#============================================
def _oval(width: float, height: float, color: str) -> svg_tools.parts.SvgPart:
	svg_tools._style.validate_dimensions(width, height)
	group = lxml.etree.Element('g', svg_tools._style.outline(width, height))
	rx, ry = .48 * width, .48 * height
	lxml.etree.SubElement(group, 'ellipse',
		{'cx': '0', 'cy': '0', 'rx': str(rx), 'ry': str(ry), 'fill': color})
	svg_tools._style.paint_inset_edges(group, width, height)
	anchors = {'center': (0 * width, 0 * height), 'top': (0 * width, -ry),
		'bottom': (0 * width, ry), 'left': (-rx, 0 * height), 'right': (rx, 0 * height)}
	return svg_tools.parts.SvgPart(lxml.etree.tostring(group, encoding='unicode'),
		svg_tools._style.padded_bounds(width, height), anchors)


#============================================
def organelle(*, kind: str, width: float, height: float, color: str) -> svg_tools.parts.SvgPart:
	"""Draw a schematic organelle, centered at the origin, without a label.

	Kinds are mitochondrion, chloroplast, er, rough_er, smooth_er, golgi, lysosome,
	vesicle, central_vacuole, contractile_vacuole, digestive_vacuole, nucleolus,
	peroxisome and flagellum. Generic ER shows connected cisternae. Rough ER shows
	ribosomes on the cytosolic face. Smooth ER shows branching tubules.
	Lysosome and vesicle are generic outlines; callers compose their contents.
	Cardinal anchors mark the body boundary, excluding stroke and nearby vesicles.
	"""
	if kind == 'rough_er':
		return svg_tools.organelles.rough_er.render(width, height, color)
	if kind == 'smooth_er':
		return svg_tools.organelles.smooth_er.render(width, height, color)
	if kind == 'flagellum':
		return svg_tools.organelles.flagellum.render(width, height, color)
	if kind in ('central_vacuole', 'contractile_vacuole', 'digestive_vacuole'):
		return svg_tools.organelles.vacuoles.render(kind, width, height, color)
	if kind == 'nucleolus':
		return nucleolus(width=width, height=height, color=color)
	if kind == 'peroxisome':
		return svg_tools.organelles.bodies.peroxisome(width=width, height=height, color=color)
	if kind in ('mitochondrion', 'chloroplast', 'golgi'):
		return _section(kind, width, height, color)
	if kind in ('lysosome', 'vesicle'):
		return _oval(width, height, color)
	if kind != 'er':
		raise ValueError('Unknown organelle kind')
	return _er(width, height, color)


#============================================
def _er(width: float, height: float, color: str) -> svg_tools.parts.SvgPart:
	"""Draw the connected generic cisternae."""
	features = (
		('M -.45 -.29 C -.29 -.42 -.14 -.38 .01 -.30 C .17 -.22 .31 -.22 '
			'.44 -.31 C .48 -.34 .49 -.27 .45 -.24 C .31 -.13 .15 -.14 -.01 -.22 '
			'C -.18 -.30 -.30 -.32 -.43 -.21 C -.48 -.18 -.49 -.26 -.45 -.29 Z'),
		('M -.45 -.09 C -.29 -.22 -.14 -.18 .01 -.10 C .17 -.02 .31 -.02 '
			'.44 -.11 C .48 -.14 .49 -.07 .45 -.04 C .31 .07 .15 .06 -.01 -.02 '
			'C -.18 -.10 -.30 -.12 -.43 -.01 C -.48 .02 -.49 -.06 -.45 -.09 Z'),
		('M -.45 .11 C -.29 -.02 -.14 .02 .01 .10 C .17 .18 .31 .18 .44 .09 '
			'C .48 .06 .49 .13 .45 .16 C .31 .27 .15 .26 -.01 .18 C -.18 .10 '
			'-.30 .08 -.43 .19 C -.48 .22 -.49 .14 -.45 .11 Z'),
		('M -.38 .29 C -.25 .20 -.12 .23 .01 .30 C .15 .37 .27 .36 .38 .28 '
			'C .42 .25 .44 .32 .40 .35 C .27 .44 .14 .45 -.01 .38 C -.16 .30 '
			'-.26 .29 -.36 .36 C -.40 .39 -.43 .32 -.38 .29 Z'),
	)
	svg_tools._style.validate_dimensions(width, height)
	group = lxml.etree.Element('g', svg_tools._style.outline(width, height))
	for bridge in (
		'M .41 -.29 Q .49 -.31 .48 -.24 L .48 -.10 Q .48 -.04 .41 -.05 Z',
		'M -.42 -.10 Q -.49 -.12 -.48 -.05 L -.48 .11 Q -.48 .18 -.42 .16 Z',
		'M .39 .10 Q .48 .08 .47 .16 L .44 .30 Q .43 .36 .37 .33 Z',
	):
		lxml.etree.SubElement(group, 'path', {
			'd': svg_tools._style.scaled_path(bridge, width, height), 'fill': color})
	for path in features:
		lxml.etree.SubElement(group, 'path', {
			'd': svg_tools._style.scaled_path(path, width, height), 'fill': color})
	for join in ('M .415 -.265 L .465 -.265 M .415 -.08 L .465 -.08',
		'M -.465 -.075 L -.415 -.075 M -.465 .14 L -.415 .14',
		'M .405 .13 L .46 .13 M .39 .31 L .43 .31'):
		lxml.etree.SubElement(group, 'path', {
			'd': svg_tools._style.scaled_path(join, width, height), 'fill': 'none',
			'stroke': color, 'stroke-width': str(.03 * min(width, height))})
	anchors = {'center': (0, 0), 'top': (-.2323 * width, -.3741 * height),
		'bottom': (.1773 * width, .4259 * height), 'left': (-.4812 * width, -.0661 * height),
		'right': (.4811 * width, -.2544 * height)}
	return svg_tools.parts.SvgPart(lxml.etree.tostring(group, encoding='unicode'),
		svg_tools._style.padded_bounds(width, height), anchors)


#============================================
def _section(kind: str, width: float, height: float, color: str) -> svg_tools.parts.SvgPart:
	"""Draw sectional anatomy on a centered 100-unit artboard with uniform final strokes."""
	svg_tools._style.validate_dimensions(width, height)
	group = lxml.etree.Element('g', svg_tools._style.outline(width, height))
	pen = float(group.get('stroke-width'))

	def path(d: str, fill: str, weight: float = 0, role: str = '', opacity: float = 1,
		parent: lxml.etree._Element = group) -> lxml.etree._Element:
		attrs = {'d': svg_tools._style.scaled_path(d, width / 100, height / 100), 'fill': fill}
		if weight:
			attrs['stroke-width'] = str(pen * weight)
		else:
			attrs['stroke'] = 'none'
		if role:
			attrs['data-role'] = role
		if opacity != 1:
			attrs['fill-opacity'] = str(opacity)
		return lxml.etree.SubElement(parent, 'path', attrs)

	if kind == 'mitochondrion':
		points = _mitochondrion(path, color)
	elif kind == 'chloroplast':
		points = _chloroplast(path, group, width, height, color, pen)
	else:
		points = _golgi(path, group, width, height, color, pen)
	anchors = {key: (x * width / 100, y * height / 100) for key, (x, y) in points.items()}
	anchors['center'] = (0, 0)
	return svg_tools.parts.SvgPart(lxml.etree.tostring(group, encoding='unicode'),
		svg_tools._style.padded_bounds(width, height), anchors)


#============================================
def _mitochondrion(path: collections.abc.Callable, color: str) -> dict:
	"""Cut through a curved mitochondrial tubule, following the inner membrane around its folds."""
	outer = ('M -47 11 C -47 -8 -35 -32 -22 -37 C -8 -44 1 -35 13 -30 '
		'C 22 -26 28 -32 36 -32 C 43 -32 48 -24 48 -13 '
		'C 48 4 33 18 18 19 C 7 21 2 17 -8 25 C -18 34 -23 42 -33 40 '
		'C -42 38 -47 27 -47 11 Z')
	path(outer, color, 1, 'outer-membrane')
	# A deeper cut surface is visible along the near lip and the folded membrane lumens.
	path(outer, '#b74300', opacity=.43)
	path('M -46 16 C -44 34 -35 40 -27 36 C -17 31 -13 20 -3 16 '
		'C 9 11 15 18 30 10 C 41 4 46 -6 47 -15 '
		'C 48 4 33 18 18 19 C 7 21 2 17 -8 25 C -18 34 -23 42 -33 40 '
		'C -40 38 -45 30 -46 16 Z', '#344651', opacity=.22)
	matrix = ('M -42 12 C -42 -1 -36 -15 -32 -21 '
		'C -34 -12 -32 1 -28 10 C -25 17 -22 14 -24 8 '
		'C -28 -6 -28 -22 -24 -28 C -20 -33 -16 -34 -13 -34 '
		'C -18 -26 -20 -15 -17 -6 C -15 0 -12 -1 -13 -7 '
		'C -14 -17 -8 -30 -4 -31 C 0 -31 3 -28 6 -26 '
		'C 1 -23 -3 -15 -3 -9 C -3 -4 0 -5 2 -10 '
		'C 5 -18 10 -23 14 -23 C 19 -21 22 -22 25 -23 '
		'C 20 -17 18 -11 18 -5 C 18 0 21 0 22 -5 '
		'C 25 -15 30 -23 35 -25 C 40 -26 43 -21 43 -15 '
		'C 43 -7 36 1 33 4 C 35 -1 36 -9 33 -10 '
		'C 30 -11 31 -2 26 5 C 23 10 17 12 13 12 '
		'C 14 7 14 1 12 -2 C 10 -6 7 -5 8 -1 C 10 5 7 11 3 13 '
		'C -3 13 -5 15 -9 17 C -7 12 -6 6 -9 2 C -12 -2 -14 0 -13 4 '
		'C -11 12 -17 23 -22 27 C -29 35 -34 34 -38 29 C -41 25 -42 18 -42 12 Z')
	path(matrix, color, .68, 'inner-membrane')
	path(matrix, '#ffffff', opacity=.18)
	# The exposed wall catches light on the far side of each folded lamina.
	for edge in (
		'M -30 -21 C -32 -10 -29 2 -26 9 C -29 -3 -30 -14 -30 -21 Z',
		'M -11 -32 C -15 -24 -18 -15 -15 -8 C -16 -17 -12 -28 -8 -32 Z',
		'M 8 -26 C 3 -22 0 -16 -1 -11 C 2 -18 6 -23 11 -25 Z',
		'M 27 -23 C 23 -17 21 -10 20 -5 C 22 -12 26 -21 30 -24 Z',
		'M -21 29 C -16 24 -11 15 -11 9 C -10 16 -14 24 -18 28 Z'):
		path(edge, '#ffffff', opacity=.54)
	return {'left': (-47, 11), 'right': (48, -13), 'top': (-11.95, -39.57),
		'bottom': (-30, 40.31)}


#============================================
def _chloroplast(path: collections.abc.Callable, group: lxml.etree._Element, width: float,
	height: float, color: str, pen: float) -> dict:
	"""A lenticular envelope cut obliquely across three interconnected grana."""
	outer = ('M -48 9 C -48 -9 -35 -28 -18 -36 C -8 -41 1 -43 10 -43 '
		'C 30 -43 47 -30 48 -12 C 49 8 33 27 13 36 C -6 45 -28 45 -41 31 '
		'C -46 26 -48 18 -48 9 Z')
	inner = ('M -44 7 C -44 -9 -31 -25 -16 -32 C 4 -42 28 -42 39 -29 '
		'C 51 -14 38 10 18 22 C -2 35 -27 38 -39 25 C -43 21 -44 14 -44 7 Z')
	path(outer, color, 1, 'outer-membrane')
	path(outer, '#3b7600', opacity=.46)
	path(inner, color, .56, 'inner-membrane')
	path(inner, '#ffffff', opacity=.28)
	path('M -38 29 C -21 43 5 34 23 23 C 34 16 42 7 46 -5 '
		'C 43 12 31 26 13 34 C -7 44 -26 42 -38 29 Z', '#00775f', opacity=.39)
	# Lamellae meet the sidewalls at different heights, passing behind the near grana.
	for ribbon in (
		'M -23 -2 C -15 -6 -12 -17 2 -17 L 2 -13 C -12 -12 -12 0 -23 3 Z',
		'M -22 12 C -10 14 -7 -3 3 -2 L 3 2 C -6 2 -8 19 -22 17 Z',
		'M 2 -8 C 13 -11 16 -15 24 -14 L 24 -10 C 15 -11 12 -5 2 -4 Z',
		'M 1 0 C 12 3 18 0 25 -3 L 25 1 C 17 5 12 8 1 4 Z'):
		path(ribbon, '#3b7600', .34, 'stroma-lamella', .60)
	for x, y, rx, ry, count in ((0, -20, 9.4, 6.4, 5), (26, -10, 8.5, 5.8, 3), (-23, -1, 10.4, 6.4, 4)):
		granum = lxml.etree.SubElement(group, 'g', {'data-role': 'granum',
			'transform': f'translate({x * width / 100} {y * height / 100})'})
		for layer in reversed(range(count)):
			level = 4.8 * layer
			disc = (f'M {-rx} {level} C {-rx} {level - ry} {rx} {level - ry} {rx} {level} '
				f'L {rx} {level + 2} C {rx} {level + ry + 3} {-rx} {level + ry + 3} {-rx} {level + 2} Z')
			path(disc, '#004f00', .40, 'thylakoid', parent=granum)
			lxml.etree.SubElement(granum, 'ellipse', {'cx': '0', 'cy': str(level * height / 100),
				'rx': str(rx * width / 100), 'ry': str(ry * .79 * height / 100),
				'fill': '#d1e3bf', 'fill-opacity': '.54', 'stroke-width': str(.26 * pen)})
		path('M -7 -.7 Q -3 -3.6 3 -2.4 Q -3 -2.2 -7 .4 Z', '#ffffff', opacity=.42, parent=granum)
	return {'left': (-48, 9), 'right': (48.04, -10.2), 'top': (10, -43), 'bottom': (-13.09, 42.23)}


#============================================
def _golgi(path: collections.abc.Callable, group: lxml.etree._Element, width: float,
	height: float, color: str, pen: float) -> dict:
	"""Layer four shallow, cupped cisternae with unequal flared rims and detached carriers."""
	# Lay the nearest cisterna over the lower sheets; their crescent-shaped faces remain visible.
	for x, y, sx, sy in ((3, 23, .76, .82), (-2, 8, .98, .98),
		(-2, -6, 1.05, 1.04), (-2, -22, .91, .98)):
		sac = lxml.etree.SubElement(group, 'g', {
			'transform': f'translate({x * width / 100} {y * height / 100}) scale({sx} {sy})'})
		# The two membranes diverge around each rim and converge along the cupped middle.
		face = ('M -40 -8 C -40 -15 -36 -19 -32 -17 C -28 -15 -29 -8 -23 -4 '
			'C -11 5 8 4 20 -7 C 25 -11 24 -20 29 -23 C 35 -27 41 -22 40 -15 '
			'C 39 -8 34 -5 28 -4 C 24 -3 23 -2 20 1 C 7 12 -12 14 -26 4 '
			'C -30 1 -35 3 -38 -1 C -40 -3 -40 -6 -40 -8 Z')
		path(face, color, .82, 'cisterna', parent=sac)
		path('M -39 -5 C -36 0 -32 -2 -27 0 C -13 9 5 10 19 -1 '
			'C 24 -6 25 -7 30 -8 C 35 -9 38 -13 39 -17 C 40 -10 35 -6 28 -4 '
			'C 24 -3 23 -2 20 1 C 7 12 -12 14 -26 4 C -30 1 -35 3 -38 -1 Z',
			'#935d00', opacity=.62, parent=sac)
		path('M -37 -10 C -37 -15 -34 -17 -32 -14 C -30 -10 -31 -7 -27 -4 '
			'C -31 -5 -37 -5 -37 -10 Z M 27 -11 C 29 -16 28 -21 33 -22 '
			'C 36 -23 38 -20 36 -17 C 34 -13 30 -13 27 -11 Z',
			'#ffffff', opacity=.64, role='rim-lumen', parent=sac)
	for x, y, r in ((-45, 28, 5.6), (44, -34, 6.3)):
		lxml.etree.SubElement(group, 'circle', {'cx': str(x * width / 100), 'cy': str(y * height / 100),
			'r': str(r * min(width, height) / 100), 'fill': color, 'stroke-width': str(.8 * pen),
			'data-role': 'golgi-vesicle'})
	return {'left': (-44, -14.32), 'right': (40.12, -23.18), 'top': (28.32, -45.93),
		'bottom': (-1.22, 31.60)}

"""Sectional artwork for plant, contractile, and digestive vacuoles."""

import collections.abc

import lxml.etree

import svg_tools._style
import svg_tools.parts


#============================================
def render(kind: str, width: float, height: float, color: str) -> svg_tools.parts.SvgPart:
	"""Draw a vacuole schematic at the origin on a 100-unit artboard."""
	svg_tools._style.validate_dimensions(width, height)
	group = lxml.etree.Element('g', svg_tools._style.outline(width, height))
	pen = float(group.get('stroke-width'))
	sx, sy = width / 100, height / 100

	def path(d: str, fill: str, role: str, weight: float = 0,
		opacity: float = 1) -> None:
		attrs = {'d': svg_tools._style.scaled_path(d, sx, sy), 'fill': fill, 'data-role': role}
		if weight:
			attrs['stroke-width'] = str(weight * pen)
		else:
			attrs['stroke'] = 'none'
		if opacity != 1:
			attrs['fill-opacity'] = str(opacity)
		lxml.etree.SubElement(group, 'path', attrs)

	points = _RENDERERS[kind](path, color)
	anchors = {name: (x * sx, y * sy) for name, (x, y) in points.items()}
	anchors['center'] = (0, 0)
	return svg_tools.parts.SvgPart(lxml.etree.tostring(group, encoding='unicode'),
		svg_tools._style.padded_bounds(width, height), anchors)


#============================================
def _central(path: collections.abc.Callable, color: str) -> dict:
	"""Show a large tonoplast-bound sac in a thin rim of plant cytoplasm."""
	path('M -48 -17 L -46 -34 Q -45 -43 -37 -43 L 17 -45 '
		'Q 38 -45 43 -37 Q 48 -26 48 -12 L 46 28 Q 45 40 37 41 '
		'L -17 45 Q -40 45 -44 36 Q -48 25 -48 8 Z', '#d7d9bb', 'cell-wall', .72)
	path('M -44 -16 L -42 -33 Q -41 -38 -36 -38 L 18 -40 '
		'Q 35 -40 39 -34 Q 44 -24 44 -12 L 42 27 Q 41 34 36 36 '
		'L -17 40 Q -36 40 -41 34 Q -44 22 -44 8 Z', '#f5f1dc', 'peripheral-cytoplasm', .46)
	path('M -39 -7 C -39 -19 -37 -29 -30 -32 Q -22 -36 -8 -35 L 18 -36 '
		'Q 26 -36 30 -32 C 37 -26 40 -16 40 -10 C 40 -3 37 4 34 8 '
		'C 29 14 34 28 25 31 Q 9 36 -13 36 C -28 36 -28 30 -33 27 '
		'Q -39 23 -39 11 Z',
		color, 'tonoplast', .94)
	path('M -35 -4 C -35 -20 -32 -27 -25 -30 Q -19 -33 -9 -32 '
		'Q -21 -30 -27 -25 Q -32 -18 -35 -4 Z', '#ffffff', 'lumen-highlight', opacity=.68)
	path('M 36 -3 C 31 8 28 11 30 19 Q 32 29 22 31 Q 8 34 -8 33 '
		'Q 5 31 19 27 Q 25 24 25 17 Q 26 6 36 -3 Z',
		'#344651', 'lumen-shade', opacity=.13)
	path('M 33 21 C 33 16 36 13 39 16 C 42 19 41 26 38 29 '
		'C 35 31 33 28 33 21 Z', '#c1acd5', 'peripheral-nucleus', .51)
	path('M -35 33 C -35 30 -32 31 -29 33 C -26 35 -26 37 -30 37 '
		'C -33 37 -36 36 -35 33 Z M 35 -35 C 38 -34 40 -30 40 -27 '
		'C 40 -24 38 -25 36 -28 C 33 -32 33 -35 35 -35 Z '
		'M -41 -26 C -42 -30 -40 -35 -37 -35 C -33 -35 -35 -30 -37 -27 '
		'C -39 -23 -40 -23 -41 -26 Z', '#8fab70', 'peripheral-chloroplast', .40)
	return {'left': (-39, -7), 'right': (40, -10), 'top': (18, -36), 'bottom': (-13, 36)}


#============================================
def _contractile(path: collections.abc.Callable, color: str) -> dict:
	"""Show a Paramecium reservoir with six open radial canals during filling."""
	path('M 3 -45 C 6 -45 6 -42 5 -39 Q 2 -28 3 -20 Q 4 -16 9 -15 '
		'Q 13 -13 17 -18 C 20 -25 28 -28 39 -31 Q 42 -32 43 -30 '
		'Q 44 -28 41 -27 C 30 -23 27 -20 25 -16 Q 22 -10 19 -7 '
		'Q 18 -2 22 0 C 30 4 37 6 45 5 Q 48 5 48 8 '
		'Q 48 10 45 10 C 35 13 30 12 23 10 Q 18 7 17 11 '
		'Q 15 15 9 17 Q 6 18 8 24 C 9 31 9 36 14 42 '
		'Q 16 46 13 46 Q 11 46 9 44 C 4 38 3 31 1 27 '
		'Q -2 24 -2 21 Q -3 17 -9 17 Q -15 16 -20 21 '
		'C -24 26 -30 33 -39 37 Q -42 38 -43 36 Q -44 34 -41 32 '
		'C -34 28 -28 23 -25 16 Q -23 12 -19 9 Q -15 7 -17 1 '
		'Q -19 -3 -24 -4 C -33 -3 -40 -8 -45 -11 '
		'Q -48 -12 -48 -14 Q -48 -17 -44 -16 C -35 -12 -32 -10 -25 -11 '
		'Q -21 -12 -17 -10 Q -13 -9 -9 -13 Q -5 -16 -6 -20 '
		'C -8 -27 -1 -34 0 -41 Q 1 -45 3 -45 Z',
		color, 'reservoir-and-collecting-canals', .85)
	path('M -13 -2 Q -10 -12 -2 -12 Q 6 -13 11 -7 Q 3 -10 -2 -7 '
		'Q -10 -6 -13 -2 Z', '#ffffff', 'reservoir-highlight', opacity=.73)
	path('M 13 -1 Q 18 6 10 12 Q 4 17 -6 13 Q 5 12 9 8 Q 13 4 13 -1 Z',
		'#344651', 'reservoir-shade', opacity=.16)
	path('M 23 -21 Q 30 -27 39 -29 Q 32 -26 24 -19 Z '
		'M 24 4 Q 31 8 43 7 Q 33 10 24 6 Z '
		'M -23 18 Q -28 27 -38 34 Q -31 27 -24 18 Z',
		'#ffffff', 'collecting-canal-highlights', opacity=.67)
	return {'left': (-48, -14), 'right': (48, 8), 'top': (3, -45), 'bottom': (13, 46)}


#============================================
def _digestive(path: collections.abc.Callable, color: str) -> dict:
	"""Enclose recognizable food cell profiles and partly digested fragments."""
	path('M -41 -1 C -41 -11 -36 -16 -32 -23 C -27 -31 -17 -39 -6 -39 '
		'C 1 -39 9 -36 15 -35 C 32 -34 42 -21 42 -7 C 42 5 37 8 35 16 '
		'C 33 27 20 39 7 39 C -7 39 -14 34 -21 31 C -36 24 -41 14 -41 -1 Z',
		color, 'digestive-vacuole-membrane', .86)
	path('M -36 -7 Q -32 -22 -20 -29 Q -12 -34 -3 -33 Q -17 -30 -24 -22 '
		'Q -29 -17 -36 -7 Z', '#ffffff', 'lumen-highlight', opacity=.65)
	path('M 37 -7 Q 40 2 32 13 C 29 26 18 35 7 36 Q -8 36 -20 28 '
		'Q -7 33 6 31 Q 22 30 31 13 Q 35 6 37 -7 Z',
		'#344651', 'lumen-shade', opacity=.13)
	path('M -24 -9 Q -27 -12 -24 -15 Q -21 -17 -18 -14 L -13 -8 '
		'Q -11 -5 -13 -3 Q -16 0 -19 -3 Z M 9 -20 Q 15 -24 19 -24 '
		'Q 24 -24 24 -21 Q 24 -18 20 -17 L 14 -14 Q 10 -12 8 -15 Q 6 -18 9 -20 Z '
		'M 14 19 L 21 13 Q 24 11 27 14 Q 29 16 26 19 L 20 25 Q 17 28 14 25 Q 11 22 14 19 Z',
		'#8c6546', 'ingested-rods', .39)
	path('M -21 11 C -18 7 -11 7 -8 11 C -5 15 -7 22 -10 25 '
		'C -15 30 -22 26 -24 22 C -26 18 -24 14 -21 11 Z '
		'M -9 12 C -9 7 -4 5 -1 7 C 3 9 2 12 0 15 Q -4 18 -8 16 Z',
		'#b57a65', 'ingested-yeast-profiles', .44)
	path('M -16 13 Q -22 14 -21 20 Q -18 16 -15 16 Q -12 14 -16 13 Z',
		'#ffffff', 'food-highlight', opacity=.50)
	path('M 19 -5 Q 21 -9 25 -7 L 28 -4 Q 30 -1 26 2 L 22 1 Z '
		'M 1 24 Q 4 20 7 23 Q 11 26 7 29 Q 4 31 1 28 Z '
		'M -5 -19 Q -2 -23 0 -20 Q 3 -18 1 -15 Q -1 -12 -5 -15 Z',
		'#735054', 'digestive-fragments', opacity=.66)
	path('M 5 -5 Q 8 -9 11 -6 Q 13 -4 10 -2 Q 7 0 5 -2 Z '
		'M 27 5 Q 29 2 31 5 Q 32 8 29 9 Q 26 9 27 5 Z '
		'M -31 3 Q -29 0 -26 2 Q -24 4 -27 6 Q -30 7 -31 3 Z',
		'#8c6546', 'digestive-particles', opacity=.56)
	return {'left': (-41, -1), 'right': (42, -7), 'top': (-6, -39), 'bottom': (7, 39)}


_RENDERERS = {
	'central_vacuole': _central,
	'contractile_vacuole': _contractile,
	'digestive_vacuole': _digestive,
}

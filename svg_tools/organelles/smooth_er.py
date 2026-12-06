"""A local patch of interconnected smooth-ER tubules."""

import lxml.etree

import svg_tools._style
import svg_tools.parts


# Cytosolic openings interrupt the silhouette while the tubular junctions stay continuous.
_MEMBRANE = (
	'M -80 -20 C -80 -27 -72 -27 -68 -25 C -63 -23 -61 -24 -58 -29 '
	'C -51 -40 -41 -42 -32 -43 C -28 -44 -28 -49 -23 -49 '
	'C -19 -49 -17 -45 -14 -43 C -6 -38 4 -45 15 -44 '
	'C 31 -44 34 -31 45 -27 C 57 -23 68 -35 72 -31 '
	'C 79 -24 62 -21 62 -16 C 62 -12 67 -9 70 -2 '
	'C 73 5 79 8 79 14 C 79 22 67 18 62 24 '
	'C 52 36 38 34 27 38 C 23 40 22 49 17 49 '
	'C 11 49 10 43 6 43 C -4 42 -9 37 -17 35 '
	'C -29 32 -38 44 -44 40 C -48 38 -44 33 -47 30 '
	'C -51 24 -63 29 -70 22 C -78 15 -76 5 -71 -3 '
	'C -67 -9 -68 -13 -74 -14 C -77 -14 -80 -16 -80 -20 Z '
	'M -62 -9 C -59 -15 -58 -20 -53 -26 C -46 -35 -36 -36 -27 -35 '
	'C -20 -35 -20 -30 -24 -25 C -30 -18 -33 -14 -37 -8 '
	'C -42 -2 -54 1 -61 -3 C -63 -4 -64 -6 -62 -9 Z '
	'M -18 -23 C -9 -34 4 -36 15 -36 C 30 -36 38 -22 32 -19 '
	'C 26 -15 15 -15 8 -8 C 2 -3 0 -2 -5 -5 '
	'C -12 -9 -19 -8 -23 -12 C -25 -14 -22 -18 -18 -23 Z '
	'M 33 -11 C 50 -18 56 -15 62 -2 C 66 7 62 11 54 11 '
	'C 40 12 29 10 20 4 C 11 -2 22 -7 33 -11 Z '
	'M -68 9 C -67 4 -63 3 -58 5 C -49 7 -43 6 -41 12 '
	'C -39 17 -41 22 -46 21 C -52 18 -59 22 -64 17 C -67 15 -69 13 -68 9 Z '
	'M -32 2 C -25 -3 -18 -4 -11 1 C -6 5 -5 11 -8 16 '
	'C -12 24 -18 24 -23 27 C -30 30 -36 33 -36 25 '
	'C -36 18 -40 9 -32 2 Z '
	'M 4 7 C 11 6 17 12 27 15 C 32 17 34 22 29 25 '
	'C 20 31 15 37 7 34 C 1 32 -9 31 -10 27 '
	'C -11 24 -5 21 -3 16 C -1 13 0 9 4 7 Z '
	'M 40 20 C 46 18 54 18 55 20 C 55 23 47 26 40 27 '
	'C 35 28 35 23 40 20 Z'
)

_HIGHLIGHTS = (
	'M -75 -21 C -69 -24 -64 -18 -59 -23 C -64 -16 -70 -22 -75 -21 Z '
	'M -49 -31 C -43 -38 -34 -39 -25 -39 C -33 -37 -42 -37 -49 -31 Z '
	'M -5 -37 C 8 -45 23 -42 30 -35 C 20 -41 9 -42 -5 -37 Z '
	'M -33 -10 C -29 -18 -23 -24 -20 -27 C -24 -20 -27 -13 -33 -10 Z '
	'M 10 -5 C 20 -15 34 -18 46 -19 C 31 -16 19 -12 10 -5 Z '
	'M -35 2 C -30 -5 -21 -8 -14 -6 C -21 -6 -29 -1 -35 2 Z '
	'M -70 9 C -71 16 -67 20 -62 21 C -69 21 -73 15 -70 9 Z '
	'M 31 12 C 41 15 53 13 57 14 C 50 17 39 17 31 12 Z '
	'M 1 34 C 7 37 16 40 20 33 C 18 42 9 40 1 34 Z'
)


#============================================
def render(width: float, height: float, color: str) -> svg_tools.parts.SvgPart:
	"""Draw a ribosome-free reticulum with open cytosol between the tubules."""
	svg_tools._style.validate_dimensions(width, height)
	sx, sy = width / 170, height / 110
	style = svg_tools._style.outline(width, height)
	group = lxml.etree.Element('g', style)
	lxml.etree.SubElement(group, 'path', {
		'd': svg_tools._style.scaled_path(_MEMBRANE, sx, sy), 'fill': color,
		'fill-rule': 'evenodd', 'data-role': 'smooth-er-tubules',
	})
	lxml.etree.SubElement(group, 'path', {
		'd': svg_tools._style.scaled_path(_HIGHLIGHTS, sx, sy),
		'fill': '#ffffff', 'fill-opacity': '.55', 'stroke': 'none',
	})
	anchors = {'center': (0, 0), 'left': (-80 * sx, -20 * sy),
		'right': (79 * sx, 14 * sy), 'top': (-23 * sx, -49 * sy), 'bottom': (17 * sx, 49 * sy)}
	half_pen = .5 * float(style['stroke-width'])
	bounds = (-80 * sx - half_pen, -49 * sy - half_pen, 79 * sx + half_pen, 49 * sy + half_pen)
	return svg_tools.parts.SvgPart(lxml.etree.tostring(group, encoding='unicode'), bounds, anchors)

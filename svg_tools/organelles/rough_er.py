"""An oblique section through interconnected rough-ER cisternae."""

import lxml.etree

import svg_tools._style
import svg_tools.parts


# Curved walls overlap from back to front. The cut edges expose the cisternal lumen.
_CISTERNAE = (
	(
		'M -67 -45 C -48 -38 -34 -27 -12 -28 C 12 -27 38 -34 65 -52 '
		'Q 71 -56 71 -48 C 69 -29 56 -17 35 -9 C 7 2 -29 0 -50 -15 '
		'Q -67 -28 -69 -41 Q -70 -46 -67 -45 Z',
		'M -64 -41 Q -46 -31 -34 -28 M -25 -25 Q -5 -21 11 -25 '
		'M 21 -27 Q 45 -33 66 -48',
		((-54, -29), (-30, -20), (-16, -14), (7, -17), (31, -21), (55, -31)),
	),
	(
		'M -80 -39 C -64 -26 -45 -17 -26 -15 C -15 -14 -15 -20 -13 -23 '
		'Q -11 -27 -8 -24 C -6 -20 -11 -15 -4 -14 C 25 -13 58 -29 78 -46 '
		'Q 83 -50 82 -41 C 79 -20 54 2 29 11 C -2 20 -31 13 -55 0 '
		'Q -77 -11 -83 -34 Q -85 -42 -80 -39 Z',
		'M -77 -33 Q -57 -17 -36 -13 M -27 -11 Q -14 -8 -11 -15 L -10 -20 '
		'M -4 -10 Q 13 -8 31 -15 M 40 -18 Q 61 -27 77 -41',
		((-70, -21), (-61, -12), (-43, -7), (-24, -4), (-7, -2),
			(12, -5), (32, -8), (52, -18), (71, -26)),
	),
	(
		'M -91 -29 C -74 -14 -58 -6 -39 -3 C -14 2 4 9 27 1 '
		'C 40 -3 39 -10 41 -15 Q 43 -20 46 -18 C 49 -16 44 -8 49 -8 '
		'C 62 -11 82 -27 94 -36 L 94 -30 C 96 -15 80 0 67 14 '
		'C 53 28 39 31 25 41 C 9 52 -2 56 -20 49 C -36 42 -48 44 -62 33 '
		'C -77 21 -86 11 -91 -6 Q -99 -33 -91 -29 Z',
		'M -89 -24 Q -72 -8 -52 -3 M -43 0 C -24 3 -11 10 4 9 '
		'M 15 8 Q 35 6 41 -3 Q 43 -7 44 -13 M 51 -4 C 69 -11 82 -24 92 -31',
		((-86, -12), (-79, 0), (-69, -2), (-64, 10), (-52, 5), (-49, 18),
			(-37, 10), (-31, 24), (-23, 15), (-11, 26), (-6, 17), (3, 32),
			(9, 18), (19, 25), (25, 13), (39, 15), (46, 5), (56, 8),
			(61, -3), (73, -7), (79, -16), (-61, 23), (-42, 32),
			(-24, 37), (-11, 42), (9, 41), (29, 34), (48, 23)),
	),
)


#============================================
def render(width: float, height: float, color: str) -> svg_tools.parts.SvgPart:
	"""Draw nested membrane sheets with lumina exposed along their cut margins."""
	svg_tools._style.validate_dimensions(width, height)
	group = lxml.etree.Element('g', {
		'transform': f'scale({width / 200} {height / 120})',
		'stroke-linecap': 'round', 'stroke-linejoin': 'round',
	})
	ink = '#344651'
	for (face, openings, ribosomes), shadow in zip(_CISTERNAE, ('.18', '.10', '0')):
		sheet = lxml.etree.SubElement(group, 'g', {'data-role': 'cisterna'})
		lxml.etree.SubElement(sheet, 'path', {
			'd': face, 'fill': color, 'stroke': ink, 'stroke-width': '1.5'})
		lxml.etree.SubElement(sheet, 'path', {'d': face, 'fill': ink, 'fill-opacity': shadow})
		# A pale cut membrane surrounds the darker cisternal space in section.
		for shade, weight, opacity in (('#ffffff', '6', '.85'), (ink, '3.7', '.65')):
			lxml.etree.SubElement(sheet, 'path', {'d': openings, 'fill': 'none',
				'stroke': shade, 'stroke-width': weight, 'stroke-opacity': opacity})
		for x, y in ribosomes:
			lxml.etree.SubElement(sheet, 'circle', {'cx': str(x), 'cy': str(y),
				'r': '1.75', 'fill': ink, 'data-role': 'ribosome'})
	# The near wall turns under along its irregular basal margin.
	lxml.etree.SubElement(group, 'path', {
		'd': 'M -91 -6 C -86 11 -77 21 -62 33 C -48 44 -36 42 -20 49 '
			'C -2 56 9 52 25 41 C 39 31 53 28 67 14 C 49 29 36 26 20 37 '
			'C 3 48 -6 45 -22 40 C -47 33 -68 37 -91 -6 Z',
		'fill': ink, 'fill-opacity': '.16'})
	anchors = {'center': (0, 0), 'left': (-.475 * width, -.210 * height),
		'right': (.471 * width, -.228 * height), 'top': (.342 * width, -.444 * height),
		'bottom': (-.018 * width, .437 * height)}
	return svg_tools.parts.SvgPart(lxml.etree.tostring(group, encoding='unicode'),
		(-.49 * width, -.46 * height, .485 * width, .455 * height), anchors)

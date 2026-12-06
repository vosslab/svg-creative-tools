"""A motile eukaryotic flagellum with an enlarged transverse section."""

import lxml.etree

import svg_tools._style
import svg_tools.parts


_CELL_LEFT = 'M -87 25 C -82 20 -75 17 -70 17 C -68 17 -68 14 -68 11'
_SHEATH = (
	'C -69 -20 -63 -43 -44 -44 C -22 -45 -12 -10 9 -12 '
	'C 30 -14 40 -38 62 -39 C 72 -40 80 -36 86 -31 Q 88 -29 86 -28 '
	'C 73 -33 65 -34 56 -29 C 41 -22 31 -4 11 -3 C -13 0 -28 -36 -43 -36 '
	'C -57 -37 -60 -13 -59 10'
)
_CELL_RIGHT = 'C -59 15 -57 16 -54 16 C -45 16 -36 20 -31 23'


#============================================
def render(width: float, height: float, color: str) -> svg_tools.parts.SvgPart:
	"""Draw a continuous cell membrane and a typical 9+2 axoneme section."""
	svg_tools._style.validate_dimensions(width, height)
	scale = min(width / 180, height / 110)
	group = lxml.etree.Element('g', {
		'transform': f'scale({scale})', 'color': '#344651',
		'stroke-linecap': 'round', 'stroke-linejoin': 'round',
	})
	lxml.etree.SubElement(group, 'path', {
		'd': f'{_CELL_LEFT} L -59 10 {_CELL_RIGHT} L -35 38 '
			'Q -60 49 -83 39 Z',
		'fill': '#edf5f1', 'data-role': 'cytoplasm',
	})
	lxml.etree.SubElement(group, 'path', {
		'd': f'M -68 11 {_SHEATH} L -65 20 Q -68 18 -68 11 Z',
		'fill': color, 'data-role': 'flagellar-sheath',
	})
	# The sheath catches a narrow light along the upper margin.
	lxml.etree.SubElement(group, 'path', {
		'd': 'M -65 10 C -66 -18 -61 -40 -44 -41 C -24 -43 -12 -7 9 -9 '
			'C 29 -11 41 -36 62 -37 C 70 -38 78 -35 83 -32',
		'fill': 'none', 'stroke': '#ffffff', 'stroke-width': '1.5', 'stroke-opacity': '.70',
	})
	lxml.etree.SubElement(group, 'path', {
		'd': f'{_CELL_LEFT} {_SHEATH} {_CELL_RIGHT}',
		'fill': 'none', 'stroke': 'currentColor', 'stroke-width': '1.5',
		'data-role': 'cell-and-flagellar-membrane',
	})
	basal_body = lxml.etree.SubElement(group, 'g', {
		'data-role': 'basal-body', 'stroke': 'currentColor', 'stroke-width': '1',
	})
	lxml.etree.SubElement(basal_body, 'path', {
		'd': 'M -68 18 C -67 16 -60 16 -59 18 L -59 35 '
			'C -59 38 -68 38 -68 35 Z',
		'fill': color,
	})
	lxml.etree.SubElement(basal_body, 'path', {
		'd': 'M -65.5 20 L -65.5 35 M -62 20 L -62 35',
		'fill': 'none', 'stroke-opacity': '.54',
	})
	lxml.etree.SubElement(group, 'path', {
		'd': 'M 25 -18 L 29 -9 L 34 -6',
		'fill': 'none', 'stroke': 'currentColor', 'stroke-width': '1',
		'data-role': 'section-leader',
	})
	_cross_section(group, color)
	anchors = {name: (x * scale, y * scale) for name, (x, y) in {
		'center': (0, 0), 'left': (-87, 25), 'right': (87, -29.25),
		'top': (-43.08, -44.02), 'bottom': (43, 47), 'base': (-63.5, 20),
		'tip': (87, -29.25), 'section': (43, 19),
	}.items()}
	bounds = (-88 * scale, -46 * scale, 89 * scale, 48 * scale)
	return svg_tools.parts.SvgPart(lxml.etree.tostring(group, encoding='unicode'), bounds, anchors)


#============================================
def _cross_section(parent: lxml.etree._Element, color: str) -> None:
	"""Repeat one shared-wall doublet around two separate central singlets."""
	section = lxml.etree.SubElement(parent, 'g', {
		'transform': 'translate(43 19)', 'stroke': 'currentColor',
		'data-role': 'axoneme-cross-section',
	})
	lxml.etree.SubElement(section, 'circle', {
		'r': '28', 'fill': color, 'stroke-width': '1.4', 'data-role': 'section-membrane',
	})
	lxml.etree.SubElement(section, 'circle', {
		'r': '25.4', 'fill': '#ffffff', 'fill-opacity': '.73', 'stroke-width': '.65',
	})
	for angle in range(0, 360, 40):
		doublet = lxml.etree.SubElement(section, 'g', {
			'transform': f'rotate({angle})', 'data-role': 'microtubule-doublet',
			'fill': color, 'stroke-width': '.85',
		})
		lxml.etree.SubElement(doublet, 'path', {
			'd': 'M -.15 -18.5 A 2.15 2.15 0 1 1 -.15 -15.5 Z',
		})
		lxml.etree.SubElement(doublet, 'circle', {'cx': '-2', 'cy': '-17', 'r': '2.45'})
	for x in ('-3.55', '3.55'):
		lxml.etree.SubElement(section, 'circle', {
			'cx': x, 'r': '2.45', 'fill': color, 'stroke-width': '.85',
			'data-role': 'central-microtubule',
		})

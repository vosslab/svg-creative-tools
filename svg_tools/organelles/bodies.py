"""Sectional artwork for a nucleolus and a rat liver peroxisome."""

import lxml.etree

import svg_tools._style
import svg_tools.parts


#============================================
def nucleolus(*, width: float, height: float, color: str) -> svg_tools.parts.SvgPart:
	"""Draw a fill-defined nucleolar body with embedded fibrillar regions."""
	svg_tools._style.validate_dimensions(width, height)
	group = lxml.etree.Element('g', {'data-role': 'nucleolus'})
	body = (
		'M -.08 -.46 C .06 -.46 .09 -.32 .24 -.34 C .38 -.36 .47 -.24 .47 -.11 '
		'C .47 .00 .39 .04 .38 .15 C .37 .33 .22 .44 .06 .44 '
		'C -.11 .44 -.13 .35 -.27 .33 C -.40 .31 -.48 .22 -.48 .10 '
		'C -.48 -.02 -.39 -.08 -.39 -.20 C -.38 -.37 -.25 -.46 -.08 -.46 Z'
	)
	dense = (
		'M -.34 -.16 C -.37 -.25 -.28 -.36 -.18 -.35 C -.10 -.34 -.11 -.27 -.03 -.23 '
		'C .07 -.17 .01 -.05 -.07 -.02 C -.14 .01 -.13 .08 -.23 .07 '
		'C -.34 .07 -.37 -.03 -.34 -.16 Z '
		'M .02 .13 C .07 .09 .13 .10 .15 .03 C .17 -.03 .15 -.11 .23 -.14 '
		'C .33 -.19 .39 -.07 .32 .02 C .27 .09 .34 .15 .28 .23 '
		'C .21 .32 .05 .37 -.01 .28 C -.04 .23 -.04 .18 .02 .13 Z'
	)
	centers = (
		'M -.29 -.20 C -.29 -.25 -.23 -.28 -.19 -.27 C -.13 -.26 -.16 -.20 -.12 -.18 '
		'C -.08 -.16 -.11 -.11 -.17 -.10 C -.24 -.09 -.30 -.14 -.29 -.20 Z '
		'M .20 -.05 C .21 -.09 .27 -.11 .29 -.08 C .32 -.04 .28 .00 .26 .02 '
		'C .22 .05 .19 .02 .20 -.05 Z '
		'M .06 .21 C .09 .16 .14 .19 .18 .16 C .24 .13 .26 .20 .20 .24 '
		'C .14 .28 .03 .27 .06 .21 Z'
	)
	for role, path, fill, opacity in (
		('granular-component', body, color, '1'),
		('dense-fibrillar-component', dense, '#344651', '.25'),
		('fibrillar-centers', centers, '#FFFFFF', '.32'),
	):
		lxml.etree.SubElement(group, 'path', {'data-role': role, 'fill': fill, 'fill-opacity': opacity,
			'd': svg_tools._style.scaled_path(path, width, height)})
	_granules(group, width, height, '.26', (
		(-.18, -.39), (-.07, -.37), (.01, -.30), (.09, -.24), (.17, -.27), (.29, -.25),
		(.34, -.19), (.40, -.10), (.39, -.03), (.33, .08), (.33, .17), (.27, .28),
		(.19, .33), (.11, .37), (.03, .37), (-.11, .29), (-.07, .19), (-.16, .18),
		(-.23, .24), (-.31, .22), (-.36, .15), (-.41, .09), (-.37, .03), (-.28, .13),
		(-.18, .11), (-.07, .08), (.05, .02), (.10, -.05), (.07, -.13), (.13, -.17),
	))
	anchors = {'center': (0, 0), 'top': (-.08 * width, -.46 * height),
		'bottom': (.06 * width, .44 * height), 'left': (-.48 * width, .10 * height),
		'right': (.47 * width, -.11 * height)}
	return svg_tools.parts.SvgPart(lxml.etree.tostring(group, encoding='unicode'),
		svg_tools._style.padded_bounds(width, height), anchors)


#============================================
def peroxisome(*, width: float, height: float, color: str) -> svg_tools.parts.SvgPart:
	"""Draw a single-membrane profile with a fine matrix and an urate oxidase crystalloid."""
	svg_tools._style.validate_dimensions(width, height)
	group = lxml.etree.Element('g', {'data-role': 'peroxisome'})
	rx, ry = .48 * width, .48 * height
	lxml.etree.SubElement(group, 'ellipse', {'data-role': 'peroxisomal-membrane',
		'cx': '0', 'cy': '0', 'rx': str(rx), 'ry': str(ry), 'fill': color,
		**svg_tools._style.outline(width, height)})
	svg_tools._style.paint_inset_edges(group, width, height, (
		'M -.421 -.101 C -.395 -.292 -.230 -.426 -.036 -.438 '
		'C -.20 -.400 -.344 -.276 -.421 -.101 Z',
		'M -.32 .296 C -.153 .436 .150 .446 .349 .259 '
		'C .20 .399 -.119 .400 -.32 .296 Z',
	))
	_granules(group, width, height, '.38', (
		(-.13, -.35), (-.04, -.38), (.05, -.35), (.15, -.36), (.23, -.30), (.32, -.23),
		(-.26, -.28), (-.19, -.24), (-.12, -.27), (-.02, -.28), (.09, -.27), (.21, -.22),
		(-.32, -.20), (-.23, -.17), (-.16, -.19), (-.06, -.18), (.18, -.16), (.29, -.14),
		(.36, -.09), (-.37, -.10), (-.28, -.07), (-.19, -.06), (-.12, -.09), (.31, -.04),
		(-.38, .03), (-.29, .02), (-.22, .06), (-.32, .10), (-.33, .19), (-.25, .16),
		(-.16, .14), (.17, .04), (.24, .10), (.30, .05), (.38, .02), (.35, .13),
		(-.26, .25), (-.20, .31), (-.18, .22), (-.11, .29), (-.08, .36), (-.04, .23),
		(.02, .31), (.04, .20), (.12, .16), (.14, .26), (.23, .22), (.30, .19),
		(.21, .30), (.09, .35),
	))
	core = ('M -.17 .03 L .01 -.17 Q .04 -.192 .13 -.19 L .22 -.11 L .20 -.04 '
		'L .02 .16 Q -.01 .176 -.101 .159 Z')
	lxml.etree.SubElement(group, 'path', {'data-role': 'crystalloid', 'fill': '#603C00', 'fill-opacity': '.64',
		'd': svg_tools._style.scaled_path(core, width, height)})
	striations = 'M -.13 .05 L .07 -.17 M -.09 .10 L .13 -.15 M -.04 .14 L .17 -.11'
	lxml.etree.SubElement(group, 'path', {'fill': 'none', 'stroke': '#FFFFFF', 'stroke-opacity': '.52',
		'stroke-width': str(.012 * min(width, height)),
		'd': svg_tools._style.scaled_path(striations, width, height)})
	anchors = {'center': (0, 0), 'top': (0, -ry), 'bottom': (0, ry), 'left': (-rx, 0), 'right': (rx, 0)}
	return svg_tools.parts.SvgPart(lxml.etree.tostring(group, encoding='unicode'),
		svg_tools._style.padded_bounds(width, height), anchors)


#============================================
def _granules(group: lxml.etree._Element, width: float, height: float, opacity: str,
	points: tuple[tuple[float, float], ...]) -> None:
	"""Add fine texture at the same relative positions at either drawing scale."""
	granules = lxml.etree.SubElement(group, 'g', {'data-role': 'granules',
		'fill': '#344651', 'fill-opacity': opacity})
	for x, y in points:
		lxml.etree.SubElement(granules, 'ellipse', {'cx': str(x * width), 'cy': str(y * height),
			'rx': str(.010 * width), 'ry': str(.010 * height)})

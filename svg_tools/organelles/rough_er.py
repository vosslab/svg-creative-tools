"""Rough ER sheets in an oblique view, with a continuous inner rim."""

import lxml.etree

import svg_tools._style
import svg_tools.parts


# The front of the top sheet turns down to the middle sheet's back edge.
_OUTER_BACK = ('M .38 -.318 C .275 -.413 .052 -.473 -.150 -.445 '
	'C -.331 -.420 -.490 -.337 -.478 -.266')
_OUTER_FRONT = ('C -.467 -.194 -.324 -.123 -.199 -.109 '
	'C -.018 -.089 .175 -.123 .30 -.11')
_INNER_EDGE = ('C .15 -.149 .118 -.138 .069 -.172 C -.020 -.235 .078 -.323 .185 -.301')
_BACK_EDGE = 'Q .283 -.285 .38 -.318'
_OUTER_TURN = 'C .390 -.101 .474 -.072 .471 -.007 C .468 .056 .414 .064 .38 .032'
_LOWER_INNER_TURN = 'C .270 .065 .359 .006 .355 -.043'
_INNER_TURN = _LOWER_INNER_TURN + ' C .351 -.105 .282 -.177 .215 -.135'
_TURN_RETURN = 'C .414 .064 .468 .088 .471 .032 C .474 -.033 .390 -.062 .30 -.071'
_FRONT_RETURN = 'C .175 -.084 -.018 -.050 -.199 -.070 C -.324 -.084 -.467 -.155 -.478 -.227'
_MIDDLE_CAP = 'C .289 -.086 .248 -.102 .215 -.135'
_MIDDLE_RETURN = 'C .175 -.071 -.018 -.050 -.199 -.070 C -.324 -.084 -.467 -.155 -.478 -.227'
_BOTTOM_FRONT = ('C -.468 -.196 -.344 -.140 -.219 -.124 '
	'C -.056 -.104 .169 -.065 .334 -.098 C .507 -.132 .470 -.249 .380 -.318')
_BOTTOM_RETURN = ('C .470 -.249 .507 -.093 .334 -.059 '
	'C .169 -.026 -.056 -.065 -.219 -.085 C -.344 -.101 -.468 -.157 -.478 -.227')
_REAR_FOLD = ('M -.471 .066 C -.485 .128 -.458 .219 -.391 .270 '
	'C -.358 .296 -.308 .295 -.281 .261 C -.357 .227 -.380 .165 -.354 .123 Z')
_RIBOSOMES = (
	((-.404, -.238), (-.324, -.222), (-.238, -.253), (-.167, -.173),
		(-.079, -.154), (.013, -.172), (.128, -.127), (.236, -.112), (.301, -.145)),
	((-.396, -.283), (-.331, -.236), (-.266, -.197), (-.221, -.274),
		(-.143, -.182), (-.112, -.282), (-.040, -.144), (.062, -.128)),
	((-.407, -.287), (-.347, -.234), (-.294, -.336), (-.251, -.219),
		(-.200, -.363), (-.175, -.291), (-.154, -.168), (-.080, -.231),
		(-.044, -.370), (.005, -.134), (.032, -.302), (.076, -.405),
		(.122, -.349), (-.021, -.283), (.205, -.370), (.270, -.336), (.407, -.053)),
)


#============================================
def render(width: float, height: float, color: str) -> svg_tools.parts.SvgPart:
	"""Draw a shallow rough ER stack around a cytosolic opening."""
	svg_tools._style.validate_dimensions(width, height)
	group = lxml.etree.Element('g', svg_tools._style.outline(width, height))
	outline_color = group.attrib['stroke']
	stroke = float(group.attrib['stroke-width'])
	radius = .014 * min(width, height)
	for level, offset in enumerate((.55, .35, 0)):
		deck = lxml.etree.SubElement(group, 'g', {'transform': f'translate(0 {offset * height})'})
		if level == 0:
			outer = _OUTER_BACK + ' ' + _BOTTOM_FRONT
			face = outer + ' Z'
			lower_edge = 'M .38 -.318 ' + _BOTTOM_RETURN
			rim = 'M -.478 -.266 ' + _BOTTOM_FRONT + ' ' + _BOTTOM_RETURN + ' Z'
		elif level == 1:
			outer = _OUTER_BACK + ' ' + _OUTER_FRONT + ' ' + _MIDDLE_CAP + ' ' + _INNER_EDGE
			face = outer + ' ' + _BACK_EDGE + ' Z'
			rim = 'M -.478 -.266 ' + _OUTER_FRONT + ' ' + _MIDDLE_RETURN + ' Z'
			lower_edge = 'M .30 -.11 ' + _MIDDLE_RETURN
		else:
			_draw_turn(deck, width, height, color, outline_color, stroke)
			outer = _OUTER_BACK + ' ' + _OUTER_FRONT
			face = outer + ' L .215 -.135 ' + _INNER_EDGE + ' ' + _BACK_EDGE + ' Z'
			outer += ' M .288 -.137 Q .247 -.156 .215 -.135 ' + _INNER_EDGE + ' ' + _BACK_EDGE
			lower_edge = 'M .30 -.071 ' + _FRONT_RETURN
			rim = 'M -.478 -.266 ' + _OUTER_FRONT + ' L .30 -.071 ' + _FRONT_RETURN + ' Z'
		_edge_band(deck, rim, width, height, color, outline_color)
		_path(deck, face, width, height, {'fill': color, 'stroke': 'none', 'data-role': 'sheet-face'})
		_path(deck, outer, width, height, {'fill': 'none'})
		_path(deck, lower_edge, width, height, {'fill': 'none', 'stroke-width': str(.63 * stroke)})
		for x, y in _RIBOSOMES[level]:
			lxml.etree.SubElement(deck, 'circle', {'cx': str(x * width), 'cy': str(y * height),
				'r': str(radius), 'fill': outline_color, 'fill-opacity': '.70', 'stroke': 'none',
				'data-role': 'ribosome'})
		if level == 0:
			_edge_band(group, _REAR_FOLD, width, height, color, outline_color)
	# Conservative normalized extrema include the small exposed ribosomes.
	bounds = (-.49 * width - stroke / 2, -.46 * height - stroke / 2,
		.49 * width + stroke / 2, .52 * height + stroke / 2)
	anchors = {'center': (0, 0), 'left': (-.478 * width, .084 * height),
		'right': (.472 * width, -.018 * height), 'top': (-.097 * width, -.451 * height),
		'bottom': (.180 * width, .49 * height)}
	fragment = lxml.etree.tostring(group, encoding='unicode')
	return svg_tools.parts.SvgPart(fragment, bounds, anchors)


#============================================
def _draw_turn(deck: lxml.etree._Element, width: float, height: float, color: str,
	outline_color: str, stroke: float) -> None:
	"""Draw the descending face behind the near lip so it masks the far rim."""
	outer_turn = 'M .30 -.11 ' + _OUTER_TURN
	_edge_band(deck, outer_turn + ' ' + _TURN_RETURN + ' Z', width, height, color, outline_color)
	face = ('M .191 -.144 L .30 -.11 ' + _OUTER_TURN + ' Q .283 .065 .185 .049 '
		+ _INNER_TURN + ' Z')
	_path(deck, face, width, height, {'fill': color, 'stroke': 'none', 'data-role': 'sheet-ramp'})
	_path(deck, ('M .344 -.098 C .393 -.095 .458 -.060 .452 -.011 '
		'C .447 .019 .414 .034 .386 .023 C .402 -.014 .388 -.078 .344 -.098 Z'),
		width, height, {'fill': outline_color, 'fill-opacity': '.15', 'stroke': 'none'})
	_path(deck, outer_turn + ' M .185 .049 ' + _LOWER_INNER_TURN,
		width, height, {'fill': 'none'})
	_path(deck, 'M .38 .032 ' + _TURN_RETURN, width, height,
		{'fill': 'none', 'stroke-width': str(.63 * stroke)})


#============================================
def _path(group: lxml.etree._Element, path: str, width: float, height: float,
	attrs: dict[str, str]) -> None:
	lxml.etree.SubElement(group, 'path', {'d': svg_tools._style.scaled_path(path, width, height), **attrs})


#============================================
def _edge_band(group: lxml.etree._Element, path: str, width: float, height: float,
	color: str, outline_color: str) -> None:
	d = svg_tools._style.scaled_path(path, width, height)
	lxml.etree.SubElement(group, 'path', {'d': d, 'fill': color, 'stroke': 'none'})
	lxml.etree.SubElement(group, 'path', {'d': d, 'fill': outline_color, 'stroke': 'none',
		'fill-opacity': '.22', 'data-role': 'sheet-edge'})

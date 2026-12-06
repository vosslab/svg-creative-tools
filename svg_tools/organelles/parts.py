"""Standalone organelle artwork centered at the caller's local origin."""

import lxml.etree

import svg_tools._style
import svg_tools._xml
import svg_tools.organelles.rough_er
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
	return _oval(width, height, color)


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

	Kinds are mitochondrion, chloroplast, er, rough_er, golgi, lysosome and vesicle.
	ER shows generic cisternae. Rough ER shows ribosomes on the cytosolic face.
	Lysosome and vesicle are generic outlines; callers compose their contents.
	Cardinal anchors mark the body boundary, excluding stroke and nearby vesicles.
	"""
	if kind == 'rough_er':
		return svg_tools.organelles.rough_er.render(width, height, color)
	features = {
		'mitochondrion': [
			('M -.44 0 C -.44 -.21 -.34 -.35 -.20 -.35 C -.04 -.35 .04 -.22 '
				'.19 -.27 C .33 -.32 .44 -.18 .44 0 C .44 .23 .24 .37 .02 .37 '
				'C -.23 .37 -.44 .24 -.44 0 Z'),
			# A single closed matrix boundary leaves each crista lumen open to the intermembrane space.
			('M -.369 0 C -.369 -.144 -.312 -.275 -.240 -.285 '
				'C -.223 -.287 -.215 -.283 -.213 -.263 '
				'C -.208 -.214 -.224 -.149 -.214 -.087 '
				'C -.200 .004 -.162 .114 -.123 .100 '
				'C -.098 .091 -.116 .048 -.139 .005 '
				'C -.182 -.075 -.191 -.148 -.177 -.263 '
				'C -.174 -.283 -.163 -.280 -.149 -.276 '
				'C -.064 -.253 .009 -.188 .139 -.211 '
				'C .158 -.214 .168 -.217 .172 -.195 '
				'C .179 -.142 .162 -.114 .150 -.079 '
				'C .135 -.031 .143 .012 .166 .014 '
				'C .198 .016 .216 -.110 .208 -.192 '
				'C .206 -.214 .217 -.217 .234 -.218 '
				'C .313 -.216 .370 -.113 .370 .008 '
				'C .370 .145 .278 .233 .158 .274 '
				'C .112 .290 .070 .300 .041 .300 '
				'C .026 .300 .019 .299 .020 .281 '
				'C .024 .198 .068 .159 .081 .094 '
				'C .088 .056 .077 .027 .054 .040 '
				'C .010 .066 -.014 .172 -.015 .276 '
				'C -.015 .295 -.019 .300 -.038 .299 '
				'C -.212 .288 -.369 .192 -.369 0 Z'),
		],
		'chloroplast': [
			('M -.44 0 C -.44 -.22 -.25 -.35 0 -.35 C .25 -.35 .44 -.21 .44 0 '
				'C .44 .21 .24 .35 0 .35 C -.25 .35 -.44 .21 -.44 0 Z'),
			('M -.38 0 C -.38 -.18 -.21 -.29 0 -.29 C .21 -.29 .38 -.18 .38 0 '
				'C .38 .18 .21 .29 0 .29 C -.21 .29 -.38 .18 -.38 0 Z'),
		],
		'er': [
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
		],
		'golgi': [
			('M -.249 -.327 C -.098 -.270 .087 -.267 .221 -.333 '
				'C .272 -.357 .292 -.385 .312 -.355 C .328 -.331 .306 -.294 .273 -.285 '
				'C .082 -.219 -.110 -.226 -.260 -.262 C -.293 -.270 -.309 -.297 -.302 -.324 '
				'C -.294 -.349 -.275 -.338 -.249 -.327 Z'),
			('M -.293 -.163 C -.108 -.100 .094 -.113 .271 -.193 '
				'C .304 -.210 .327 -.217 .337 -.195 C .349 -.163 .325 -.142 .294 -.138 '
				'C .090 -.067 -.112 -.047 -.304 -.093 C -.334 -.100 -.355 -.120 -.346 -.158 '
				'C -.338 -.184 -.320 -.173 -.293 -.163 Z'),
			('M -.323 .012 C -.127 .076 .097 .047 .281 -.036 '
				'C .315 -.055 .340 -.054 .350 -.030 C .366 .004 .339 .023 .303 .024 '
				'C .099 .089 -.119 .125 -.337 .080 C -.369 .072 -.382 .045 -.374 .019 '
				'C -.368 -.002 -.351 .003 -.323 .012 Z'),
			('M -.276 .194 C -.104 .240 .087 .210 .240 .140 '
				'C .288 .115 .308 .102 .319 .126 C .337 .159 .315 .192 .273 .195 '
				'C .089 .263 -.101 .295 -.297 .261 C -.330 .256 -.354 .236 -.345 .203 '
				'C -.335 .172 -.310 .185 -.276 .194 Z'),
		],
		'lysosome': [], 'vesicle': [],
	}
	if kind not in features:
		raise ValueError('Unknown organelle kind')
	if kind in ('lysosome', 'vesicle'):
		return _oval(width, height, color)
	svg_tools._style.validate_dimensions(width, height)
	group = lxml.etree.Element('g', svg_tools._style.outline(width, height))
	stroke_width = float(group.attrib['stroke-width'])
	if kind == 'er':
		for bridge in (
			'M .41 -.29 Q .49 -.31 .48 -.24 L .48 -.10 Q .48 -.04 .41 -.05 Z',
			'M -.42 -.10 Q -.49 -.12 -.48 -.05 L -.48 .11 Q -.48 .18 -.42 .16 Z',
			'M .39 .10 Q .48 .08 .47 .16 L .44 .30 Q .43 .36 .37 .33 Z',
		):
			lxml.etree.SubElement(group, 'path', {
				'd': svg_tools._style.scaled_path(bridge, width, height), 'fill': color})
	for index, path in enumerate(features[kind]):
		attributes = {'d': svg_tools._style.scaled_path(path, width, height)}
		if kind in ('er', 'golgi') or index == 0:
			attributes['fill'] = color
		else:
			attributes.update(fill='none', **{'stroke-width': str(.5 * stroke_width)})
		if kind == 'mitochondrion':
			attributes['data-role'] = 'outer-membrane' if index == 0 else 'inner-membrane'
			if index == 1:
				attributes.update(fill='#ffffff', **{'fill-opacity': '.45'})
		if kind == 'chloroplast' and index == 1:
			attributes.update(fill='#ffffff', **{'fill-opacity': '.48'})
		if kind == 'golgi':
			attributes['data-role'] = 'cisterna'
		lxml.etree.SubElement(group, 'path', attributes)
		if kind == 'mitochondrion' and index == 0:
			for plane, shade, opacity in (
				(('M -.41 .09 C -.28 .31 .05 .33 .23 .25 C .36 .19 .40 .08 .40 -.06 '
					'C .44 .19 .25 .37 .02 .37 C -.20 .37 -.38 .25 -.41 .09 Z'),
					'#344651', '.18'),
				(('M -.415 -.04 C -.402 -.201 -.326 -.319 -.214 -.321 '
					'C -.161 -.322 -.122 -.312 -.089 -.297 C -.131 -.304 -.165 -.302 -.209 -.300 '
					'C -.310 -.297 -.377 -.192 -.394 -.045 Z'),
					'#ffffff', '.50'),
			):
				lxml.etree.SubElement(group, 'path', {
					'd': svg_tools._style.scaled_path(plane, width, height),
					'fill': shade, 'fill-opacity': opacity, 'stroke': 'none'})
	if kind == 'er':
		for join in ('M .415 -.265 L .465 -.265 M .415 -.08 L .465 -.08',
			'M -.465 -.075 L -.415 -.075 M -.465 .14 L -.415 .14',
			'M .405 .13 L .46 .13 M .39 .31 L .43 .31'):
			lxml.etree.SubElement(group, 'path', {
				'd': svg_tools._style.scaled_path(join, width, height), 'fill': 'none',
				'stroke': color, 'stroke-width': str(.03 * min(width, height))})
	if kind == 'golgi':
		for highlight in (
			'M -.255 -.310 C -.099 -.253 .083 -.249 .252 -.326',
			'M -.303 -.147 C -.107 -.083 .091 -.096 .289 -.181',
			'M -.332 .029 C -.129 .092 .095 .067 .308 -.026',
			'M -.295 .205 C -.105 .260 .082 .227 .272 .142',
		):
			lxml.etree.SubElement(group, 'path', {
				'd': svg_tools._style.scaled_path(highlight, width, height), 'fill': 'none',
				'stroke': '#ffffff', 'stroke-opacity': '.55',
				'stroke-width': str(.65 * stroke_width)})
		# The lower-left cis face is toward the ER in the animal-cell vignette.
		for x, y, radius in ((-.422, .214, .052), (.410, -.266, .066)):
			lxml.etree.SubElement(group, 'circle', {
				'cx': str(x * width), 'cy': str(y * height), 'r': str(radius * min(width, height)),
				'fill': color, 'stroke-width': str(.8 * stroke_width), 'data-role': 'golgi-vesicle'})
	if kind == 'chloroplast':
		# Each bridge and the two thylakoids it joins share one outline.
		thylakoid_stroke = str(.44 * stroke_width)
		for lamella in (
			'M -.276 .006 C -.242 .000 -.208 .000 -.174 .006 '
			'C -.132 .014 -.102 -.069 -.052 -.083 '
			'C -.020 -.089 .016 -.089 .051 -.083 C .070 -.080 .070 -.051 .051 -.049 '
			'C .014 -.044 -.021 -.044 -.054 -.049 C -.094 -.044 -.126 .042 -.174 .040 '
			'C -.208 .045 -.242 .045 -.276 .040 C -.295 .037 -.295 .009 -.276 .006 Z',
			'M -.051 .023 C -.019 .017 .016 .017 .051 .023 '
			'C .103 .025 .129 -.010 .174 -.016 C .208 -.022 .242 -.022 .276 -.016 '
			'C .295 -.013 .295 .015 .276 .018 C .242 .023 .208 .023 .174 .018 '
			'C .134 .020 .106 .055 .051 .057 C .016 .062 -.020 .062 -.051 .057 '
			'C -.070 .054 -.070 .026 -.051 .023 Z',
		):
			lxml.etree.SubElement(group, 'path', {
				'd': svg_tools._style.scaled_path(lamella, width, height),
				'fill': color, 'stroke-width': thylakoid_stroke,
				'data-role': 'stroma-lamella'})
		for x, layers in ((-.225, (-.099, -.046, .060)), (0, (-.135, -.029, .077)),
			(.225, (-.068, .038, .091))):
			for y in layers:
				left, right = x - .051, x + .051
				sac = (f'M {left} {y} C {x - .017} {y - .003} {x + .017} {y - .003} {right} {y} '
					f'C {right + .019} {y + .003} {right + .019} {y + .029} {right} {y + .032} '
					f'C {x + .017} {y + .035} {x - .017} {y + .035} {left} {y + .032} '
					f'C {left - .019} {y + .029} {left - .019} {y + .003} {left} {y} Z')
				lxml.etree.SubElement(group, 'path', {
					'd': svg_tools._style.scaled_path(sac, width, height), 'fill': color,
					'stroke-width': thylakoid_stroke, 'data-role': 'thylakoid'})
			lxml.etree.SubElement(group, 'ellipse', {
				'cx': str(x * width), 'cy': str((layers[0] + .012) * height),
				'rx': str(.045 * width), 'ry': str(.009 * height),
				'fill': '#ffffff', 'fill-opacity': '.45', 'stroke': 'none'})
		for edge, shade, opacity in (
			('M -.405 -.03 C -.39 -.19 -.24 -.315 -.04 -.315', '#ffffff', '.65'),
			('M -.22 .285 C -.02 .36 .25 .29 .36 .14', '#344651', '.22'),
		):
			lxml.etree.SubElement(group, 'path', {
				'd': svg_tools._style.scaled_path(edge, width, height), 'fill': 'none',
				'stroke': shade, 'stroke-opacity': opacity,
				'stroke-width': str(.015 * min(width, height))})
	anchors = {'center': (0 * width, 0 * height)}
	if kind == 'mitochondrion':
		anchors.update(top=(-.20 * width, -.35 * height), bottom=(.02 * width, .37 * height),
			left=(-.44 * width, 0), right=(.44 * width, 0))
	elif kind == 'chloroplast':
		anchors.update(top=(0, -.35 * height), bottom=(0, .35 * height),
			left=(-.44 * width, 0), right=(.44 * width, 0))
	elif kind == 'er':
		anchors.update(top=(-.2323 * width, -.3741 * height), bottom=(.1773 * width, .4259 * height),
			left=(-.4812 * width, -.0661 * height), right=(.4811 * width, -.2544 * height))
	elif kind == 'golgi':
		anchors.update(top=(.2925 * width, -.3680 * height), bottom=(-.1367 * width, .2747 * height),
			left=(-.3763 * width, .0339 * height), right=(.3547 * width, -.0113 * height))
	return svg_tools.parts.SvgPart(lxml.etree.tostring(group, encoding='unicode'),
		svg_tools._style.padded_bounds(width, height), anchors)

"""Schematic cell envelopes centered at the local origin."""

import lxml.etree

import svg_tools._style
import svg_tools.parts


#============================================
def cell_envelope(*, kind: str, width: float, height: float, color: str,
	wall_color: str | None = None) -> svg_tools.parts.SvgPart:
	"""Draw one envelope; plant cells require an explicit wall color.

	The fused yeast contour is one continuous envelope with left and right lobe
	anchors. Edge anchors are approximate boundary placement points, excluding stroke.
	"""
	paths = {
		'animal': ('M 0 -0.48 C 0.31 -0.52 0.49 -0.32 0.48 -0.03 C 0.52 0.24 '
			'0.32 0.48 0.03 0.48 C -0.26 0.51 -0.49 0.32 -0.48 0.04 '
			'C -0.52 -0.24 -0.31 -0.49 0 -0.48 Z'),
		'bacterial': ('M -0.28 -0.43 L 0.28 -0.43 C 0.57 -0.43 0.57 0.43 0.28 0.43 '
			'L -0.28 0.43 C -0.57 0.43 -0.57 -0.43 -0.28 -0.43 Z'),
		'yeast': ('M 0 -0.48 C 0.30 -0.48 0.48 -0.28 0.48 0 C 0.48 0.28 0.30 0.48 '
			'0 0.48 C -0.30 0.48 -0.48 0.28 -0.48 0 C -0.48 -0.28 -0.30 -0.48 '
			'0 -0.48 Z'),
		'fused_yeast': ('M 0 -0.28 C 0.14 -0.45 0.30 -0.48 0.39 -0.38 C 0.54 -0.24 '
			'0.54 0.24 0.39 0.38 C 0.30 0.48 0.14 0.45 0 0.28 C -0.14 0.45 '
			'-0.30 0.48 -0.39 0.38 C -0.54 0.24 -0.54 -0.24 -0.39 -0.38 '
			'C -0.30 -0.48 -0.14 -0.45 0 -0.28 Z'),
		'plant': ('M -0.38 -0.48 L 0.38 -0.48 Q 0.48 -0.48 0.48 -0.38 L 0.48 0.38 '
			'Q 0.48 0.48 0.38 0.48 L -0.38 0.48 Q -0.48 0.48 -0.48 0.38 '
			'L -0.48 -0.38 Q -0.48 -0.48 -0.38 -0.48 Z'),
	}
	if kind not in paths:
		raise ValueError('Unknown cell envelope kind')
	if kind == 'plant' and wall_color is None:
		raise ValueError('Plant cells require a wall color')
	anchors = {'center': (0, 0), 'top': (0, -.48), 'bottom': (0, .48),
		'left': (-.48, 0), 'right': (.48, 0)}
	if kind == 'bacterial':
		anchors.update(top=(0, -.43), bottom=(0, .43), left=(-.4975, 0), right=(.4975, 0))
	if kind == 'fused_yeast':
		anchors.update(top=(0, -.28), bottom=(0, .28), left=(-.5025, 0), right=(.5025, 0),
			left_lobe=(-.27, 0), right_lobe=(.27, 0))
	return _shape(paths[kind], width, height, color, anchors,
		wall_color if kind == 'plant' else None)


#============================================
def _shape(path: str, width: float, height: float, color: str,
	anchors: dict[str, tuple[float, float]], wall_color: str | None = None) -> svg_tools.parts.SvgPart:
	svg_tools._style.validate_dimensions(width, height)
	group = lxml.etree.Element('g', svg_tools._style.outline(width, height))
	shape = svg_tools._style.scaled_path(path, width, height)
	if wall_color is not None:
		lxml.etree.SubElement(group, 'path', {'d': shape, 'fill': wall_color})
		shape = svg_tools._style.scaled_path(path, .87 * width, .87 * height)
		lxml.etree.SubElement(group, 'path', {'d': shape, 'fill': color})
	else:
		lxml.etree.SubElement(group, 'path', {'d': shape, 'fill': color})
	# Inset highlights follow the edges and leave the interior available for parts.
	if 'left_lobe' in anchors:
		edges = (
			'M -.46 -.06 C -.45 -.31 -.31 -.43 -.16 -.38 L -.17 -.36 '
			'C -.31 -.40 -.42 -.28 -.43 -.06 Z M .08 -.34 C .25 -.45 .39 -.40 '
			'.44 -.20 L .42 -.20 C .36 -.38 .23 -.41 .09 -.31 Z',
			'M -.45 .16 C -.40 .38 -.22 .45 -.08 .32 L -.09 .30 '
			'C -.22 .41 -.37 .36 -.42 .16 Z M .08 .32 C .23 .45 .40 .38 '
			'.45 .16 L .42 .16 C .37 .36 .23 .41 .09 .30 Z',
		)
		svg_tools._style.paint_inset_edges(group, width, height, edges)
	else:
		scale = .9 if wall_color is not None or anchors['top'][1] == -.43 else 1
		svg_tools._style.paint_inset_edges(group, scale * width, scale * height)
	return svg_tools.parts.SvgPart(lxml.etree.tostring(group, encoding='unicode'),
		svg_tools._style.padded_bounds(width, height),
		{name: (x * width, y * height) for name, (x, y) in anchors.items()})

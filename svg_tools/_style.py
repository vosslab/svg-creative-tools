"""Shared styling for normalized schematic paths."""

import re
import math

import lxml.etree
import svgpathtools


_INSET_EDGES = (
	'M -.43 -.08 C -.43 -.30 -.25 -.44 0 -.44 L 0 -.41 C -.23 -.41 -.40 -.27 -.40 -.08 Z',
	'M -.34 .30 C -.18 .45 .17 .46 .35 .27 L .32 .26 C .15 .42 -.16 .42 -.32 .28 Z',
)


#============================================
def scaled_path(path: str, width: float, height: float) -> str:
	"""Bake dimensions into authored path coordinates, preserving close commands."""
	chunks = re.split(r'([zZ])', path)
	result = []
	for chunk in chunks:
		if chunk in ('z', 'Z'):
			result.append('Z')
		elif chunk.strip():
			result.append(svgpathtools.parse_path(chunk).scaled(width, height).d())
	return ' '.join(result)


#============================================
def outline(width: float, height: float) -> dict[str, str]:
	"""Return a uniform outline in the part's final coordinate space."""
	return {'stroke': '#344651', 'stroke-width': str(min(.02 * min(width, height), 3.0)),
		'stroke-linecap': 'round', 'stroke-linejoin': 'round'}


#============================================
def validate_dimensions(width: float, height: float) -> None:
	"""Require positive, finite dimensions for a schematic part."""
	if not all(math.isfinite(value) and value > 0 for value in (width, height)):
		raise ValueError('Width and height must be finite and positive')


#============================================
def padded_bounds(width: float, height: float) -> tuple[float, float, float, float]:
	"""Return centered bounds with the standard margin for painted edges."""
	return (-.5525 * width, -.5525 * height, .5525 * width, .5525 * height)


#============================================
def paint_inset_edges(group: lxml.etree._Element, width: float, height: float,
	edges: tuple[str, str] = _INSET_EDGES) -> None:
	"""Add a highlight and shadow inside a silhouette."""
	for edge, shade, opacity in zip(edges, ('#ffffff', '#344651'), ('.60', '.18')):
		lxml.etree.SubElement(group, 'path', {'d': scaled_path(edge, width, height),
			'fill': shade, 'fill-opacity': opacity, 'stroke': 'none'})

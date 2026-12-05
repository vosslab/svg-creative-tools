"""Validate self-contained drawings before raster measurement."""

import math
import re

import lxml.etree

import svg_tools._xml


SVG = f'{{{svg_tools._xml.SVG}}}'
MAX_XML_NODES = 100_000
MAX_XML_DEPTH = 128
MAX_XML_TEXT_CHARACTERS = 2_000_000


#============================================
def dimensions(root: lxml.etree._Element, source: str) -> tuple[float, float]:
	"""Validate an image-free SVG and read its intrinsic dimensions."""
	if root.tag != SVG + 'svg':
		raise ValueError(f'{source}: expected an SVG root')
	_validate_elements(root, source)
	width, height = root.get('width'), root.get('height')
	if width is not None and height is not None:
		result = (_length(width, source), _length(height, source))
	else:
		viewbox = root.get('viewBox', '').replace(',', ' ').split()
		if len(viewbox) != 4:
			raise ValueError(f'{source}: SVG requires dimensions or a four-number viewBox')
		x, y, width, height = map(float, viewbox)
		if not all(math.isfinite(value) for value in (x, y, width, height)):
			raise ValueError(f'{source}: SVG viewBox must be finite')
		result = (width, height)
	if any(not math.isfinite(value) or value <= 0 for value in result):
		raise ValueError(f'{source}: SVG dimensions must be finite and positive')
	return result


#============================================
def _validate_elements(root: lxml.etree._Element, source: str) -> None:
	"""Keep XML bounded and disallow active content and external references."""
	stack = [(root, 1)]
	node_count = 0
	text_characters = 0
	while stack:
		element, depth = stack.pop()
		node_count += 1
		if node_count > MAX_XML_NODES or depth > MAX_XML_DEPTH:
			raise ValueError(f'{source}: SVG XML node or depth limit exceeded')
		text_characters += len(element.text or '') + len(element.tail or '')
		if text_characters > MAX_XML_TEXT_CHARACTERS:
			raise ValueError(f'{source}: SVG XML text limit exceeded')
		stack.extend((child, depth + 1) for child in element)
		if element.tag in {SVG + 'image', SVG + 'feImage'}:
			raise ValueError(f'{source}: .drawn.svg cannot contain image elements')
		if element.tag in {SVG + 'script', SVG + 'foreignObject'}:
			raise ValueError(f'{source}: SVG drawings must be static')
		if element.get('{http://www.w3.org/XML/1998/namespace}base') is not None:
			raise ValueError(f'{source}: SVG resources must be local to the document')
		for name, value in element.attrib.items():
			local_name = name.rsplit('}', 1)[-1]
			if local_name.lower().startswith('on'):
				raise ValueError(f'{source}: SVG drawings must be static')
			if local_name == 'href' and not value.startswith((
					'#', 'data:image/png;base64,', 'data:image/jpeg;base64,',
					'data:image/webp;base64,')):
				raise ValueError(f'{source}: SVG resources must be local to the document')
			_check_css_resources(value, source)
		if element.tag == SVG + 'style':
			_check_css_resources(element.text or '', source)


#============================================
def _check_css_resources(value: str, source: str) -> None:
	"""Allow only same-document style resources."""
	if '@import' in value.lower():
		raise ValueError(f'{source}: SVG styles must be self-contained')
	for match in re.finditer(r"url\(\s*['\"]?([^)'\"]+)", value, re.IGNORECASE):
		if not match.group(1).strip().startswith('#'):
			raise ValueError(f'{source}: SVG style resources must be local fragments')


#============================================
def _length(value: str, source: str) -> float:
	"""Convert an explicit absolute SVG viewport length into CSS pixels."""
	match = re.fullmatch(r'\s*([+\-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+\-]?\d+)?)\s*(px|pt|pc|mm|cm|in)?\s*', value)
	if match is None:
		raise ValueError(f'{source}: SVG viewport lengths must use absolute units')
	factors = {None: 1, 'px': 1, 'pt': 96 / 72, 'pc': 16, 'mm': 96 / 25.4,
		'cm': 96 / 2.54, 'in': 96}
	return float(match.group(1)) * factors[match.group(2)]

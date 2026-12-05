"""Offline Font Awesome Free solid SVG icons."""

import pathlib
import re
import zipfile

import PIL.ImageColor

import svg_tools.parts
import svg_tools.svg_import


_ICONS = pathlib.Path(__file__).resolve().parents[1] / 'assets/fontawesome_free/solid.zip'


#============================================
def search_icons(query: str) -> list[str]:
	"""Return sorted icon names containing the case-insensitive query."""
	with zipfile.ZipFile(_ICONS) as archive:
		names = (filename.removesuffix('.svg') for filename in archive.namelist())
		return sorted(name for name in names if query.casefold() in name.casefold())


#============================================
def icon(name: str, *, size: float, color: str) -> svg_tools.parts.SvgPart:
	"""Load a Font Awesome SVG with a Pillow-supported color name or hex color."""
	# ASVS 2.2.1/5.3.2: allow a filename only, never a path.
	if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', name):
		raise ValueError('Invalid Font Awesome icon name')
	with zipfile.ZipFile(_ICONS) as archive:
		try:
			markup = archive.read(name + '.svg').decode('utf-8')
		except KeyError as exc:
			raise ValueError(f'Unknown Font Awesome icon: {name}') from exc
	if not isinstance(color, str):
		raise ValueError('Color must be a valid color name or hex color')
	color = '#' + ''.join(f'{channel:02x}' for channel in PIL.ImageColor.getrgb(color))
	markup = markup.replace('currentColor', color)
	return svg_tools.svg_import.import_svg(markup, name='icon-' + name, size=size)

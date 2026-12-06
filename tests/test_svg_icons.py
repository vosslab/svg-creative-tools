"""Font Awesome icons retain their vector geometry, color, and attribution."""

import pathlib

import lxml.etree

from svg_tools.drawing import write_svg
from svg_tools.icons import icon
from svg_tools.parts import group


SVG = '{http://www.w3.org/2000/svg}'


def test_export_keeps_vector_and_attribution(tmp_path: pathlib.Path) -> None:
	part = icon('vial', size=24, color='red')
	path = tmp_path / 'icon.svg'
	write_svg(path, 24, 24, 'Vial', 'Vial icon', group({'vial': part}).fragment)
	root = lxml.etree.parse(path).getroot()
	assert root.findall('.//' + SVG + 'path')
	assert 'Font Awesome Free' in path.read_text(encoding='utf-8')

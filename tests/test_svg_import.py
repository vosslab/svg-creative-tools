"""Static figure import preserves viewports, references, and editable text."""


import pathlib

import lxml.etree
import pytest

from svg_tools.parts import group
from svg_tools.drawing import write_svg
from svg_tools.svg_import import import_svg

#============================================
def test_import_preserves_viewport_text_metadata_and_xlink(tmp_path: pathlib.Path) -> None:
	source = (
		b'<!-- License: ISC -->'
		b'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"'
		b' xmlns:dc="http://purl.org/dc/elements/1.1/" viewBox="10 20 40 20" fill="red">'
		b'<metadata><dc:title>Figure metadata</dc:title></metadata>'
		b'<defs><path id="line" d="M0 0L2 2"/></defs><use xlink:href="#line"/>'
		b'<text x="12" y="30">Live words</text></svg>'
	)
	part = import_svg(source, name='figure', size=80)
	assert part.bounds == (0, 0, 80, 40)
	output = tmp_path / 'figure.svg'
	write_svg(output, 80, 40, 'Figure', 'Imported figure', part.fragment)
	root = lxml.etree.parse(output).getroot()
	figure = root.find('{http://www.w3.org/2000/svg}svg')
	assert figure.get('viewBox') == '10 20 40 20' and figure.get('fill') == 'red'
	assert figure.find('{http://www.w3.org/2000/svg}text').text == 'Live words'
	assert figure.find('{http://www.w3.org/2000/svg}use').get(
		'{http://www.w3.org/1999/xlink}href') == '#figure-line'
	assert figure.find('.//{http://purl.org/dc/elements/1.1/}title').text == 'Figure metadata'
	assert '<!-- License: ISC -->' in output.read_text()


#============================================
def test_matplotlib_universal_style_is_scoped_and_preserves_override() -> None:
	svg = (
		'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10">'
		'<defs><style>*{stroke-linejoin: round; stroke-linecap: butt}</style></defs>'
		'<path style="stroke-linejoin: bevel" d="M0 0L10 10"/></svg>'
	)
	part = import_svg(svg, name='plot')
	root = lxml.etree.fromstring(part.fragment)
	path = root.find('{http://www.w3.org/2000/svg}path')
	style = dict(rule.strip().split(':', 1) for rule in path.get('style').split(';') if rule.strip())
	assert style['stroke-linejoin'].strip() == 'bevel'
	assert style['stroke-linecap'].strip() == 'butt'
	assert '<style' not in part.fragment


#============================================
@pytest.mark.parametrize('svg', [
	'<svg viewBox="0 0 1 1"><script/></svg>',
	'<svg viewBox="0 0 1 1" xml:base="https://example.com/"/>',
	'<svg viewBox="0 0 1 1"><image href="https://example.com/a.png"/></svg>',
	'<svg viewBox="0 0 1 1"><path onclick="x()"/></svg>',
	'<svg viewBox="0 0 1 1"><use href="https://example.com/#x"/></svg>',
	'<svg viewBox="0 0 1 1"><path fill="url(https://example.com/a)"/></svg>',
	'<svg viewBox="0 0 1 1"><style>path {fill:red}</style></svg>',
	'<!DOCTYPE svg SYSTEM "https://example.com/external.dtd"><svg viewBox="0 0 1 1"/>',
	'<!DOCTYPE svg [<!ENTITY a "bad">]><svg viewBox="0 0 1 1">&a;</svg>',
])
def test_rejects_unsafe_svg(svg: str) -> None:
	with pytest.raises(ValueError):
		import_svg(svg, name='x')


#============================================
def test_grouped_imports_preserve_accessibility_and_metadata() -> None:
	svg = '''<svg viewBox="0 0 10 10" aria-labelledby="title" aria-describedby="desc">
	<!-- License: id="title" --><title id="title">Title</title><desc id="desc">Description</desc>
	<defs><path id="shape" d="M0 0"/></defs><use href="#shape"/></svg>'''
	first = import_svg(svg, name='first')
	second = import_svg(svg, name='second')
	fragment = group({'a': first, 'b': second}).fragment
	root = lxml.etree.fromstring(fragment)
	ids = {element.get('id') for element in root.iter() if element.get('id')}
	assert len(ids) == 6
	figures = root.findall('.//svg')
	assert len(figures) == 2
	for figure in figures:
		assert figure.get('aria-labelledby') == figure.find('title').get('id')
		assert figure.get('aria-describedby') == figure.find('desc').get('id')
		assert figure.find('use').get('href') == '#' + figure.find('defs/path').get('id')
	assert fragment.count('<!-- License: id="title" -->') == 2
	assert [element.text for element in root.iter('title')] == ['Title', 'Title']

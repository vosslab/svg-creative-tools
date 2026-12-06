"""Protect editable scientific labels and existing drawings on invalid input."""

import pathlib

import lxml.etree
import pytest

import svg_tools.drawing
import svg_tools.normalize_svg


#============================================
def test_foreign_namespace_does_not_collide_with_xlink(tmp_path: pathlib.Path) -> None:
	dc = 'http://purl.org/dc/elements/1.1/'
	xlink = 'http://www.w3.org/1999/xlink'
	body = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="{dc}" xmlns:link="{xlink}">'
		'<path id="mark"/><use link:href="#mark" xlink:href="metadata"/></svg>')
	output = tmp_path / 'metadata.svg'
	svg_tools.drawing.write_svg(output, 20, 20, 'Title', 'Description', body)
	root = lxml.etree.parse(output).getroot()
	assert root.nsmap['xlink'] == xlink
	use = root.find('.//{http://www.w3.org/2000/svg}use')
	assert use.get(f'{{{xlink}}}href') == '#mark' and use.get(f'{{{dc}}}href') == 'metadata'


#============================================
def test_write_svg_removes_only_full_canvas_white_backgrounds(tmp_path: pathlib.Path) -> None:
	"""Keep white cells and definitions while clearing inherited viewport backgrounds."""
	output = tmp_path / "transparent.svg"
	body = (
		'<rect width="100" height="80" fill="white"/>'
		'<rect x="4" y="5" width="20" height="12" rx="3" fill="white"/>'
		'<defs><mask id="opaque"><svg viewBox="0 0 20 10">'
		'<rect width="100%" height="100%" fill="white"/></svg></mask></defs>'
		'<svg viewBox="0 0 20 10"><rect width="100%" height="100%" fill="#fff"/>'
		'<rect x="2" y="2" width="8" height="4" rx="2" fill="white"/></svg>')
	svg_tools.drawing.write_svg(output, 100, 80, "Title", "Description", body)
	root = lxml.etree.parse(output).getroot()
	ns = {"s": "http://www.w3.org/2000/svg"}
	direct_rectangles = root.findall("s:rect", ns)
	assert len(direct_rectangles) == 1
	assert direct_rectangles[0].get("rx") == "3"
	assert root.find("s:defs/s:mask/s:svg/s:rect", ns) is not None
	nested = root.find("s:svg", ns)
	assert len(nested.findall("s:rect", ns)) == 1
	assert nested.find("s:rect", ns).get("rx") == "2"


#============================================
def test_scientific_labels_survive_and_invalid_xml_preserves_file(tmp_path: pathlib.Path) -> None:
	"""Fix serialization if labels change or malformed XML overwrites a usable drawing."""
	output = tmp_path / "labels.drawn.svg"
	label = "5\u2032 CH\u2082 \u03b1 & <allele>"
	body = '<g id="labels">' + svg_tools.drawing.text(
		10, 20, label, size=16, color="#123456") + '</g>'
	svg_tools.drawing.write_svg(output, 300, 80, "A & B", label, body)
	payload = output.read_bytes()
	root = lxml.etree.fromstring(payload)
	ns = {"s": "http://www.w3.org/2000/svg"}
	assert payload.isascii()
	assert root.find("s:g/s:text", ns).text == label
	assert root.find("s:title", ns).text == "A & B"
	assert root.find("s:desc", ns).text == label
	with pytest.raises(lxml.etree.XMLSyntaxError):
		svg_tools.drawing.write_svg(output, 300, 80, "Broken", "", "<g>")
	assert output.read_bytes() == payload


#============================================
@pytest.mark.parametrize(('body', 'message'), [
	(b'<image/>', 'cannot contain image elements'),
	(b'<use href="https://example.com/figure.svg#mark"/>', 'resources must be local'),
	(b'<style>@import "https://example.com/style.css";</style>', 'styles must be self-contained'),
])
def test_crop_rejects_external_or_raster_components(body: bytes, message: str) -> None:
	drawing = b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10">' + body + b'</svg>'
	with pytest.raises(ValueError, match=message):
		svg_tools.normalize_svg.normalize(drawing, 'figure.drawn.svg')

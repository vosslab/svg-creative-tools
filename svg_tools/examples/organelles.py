#!/usr/bin/env python3
"""Draw organelle parts and a separately composed animal cell."""

import pathlib

import lxml.etree

import svg_tools._xml
import svg_tools.cells
import svg_tools.organelles.parts
import svg_tools.drawing
import svg_tools.parts
import svg_tools.text


LYSOSOME_CONTENTS = (
	'<path d="M -25 -16 C -20 -25 -7 -24 -4 -17 C -2 -12 -7 -9 -12 -10 '
	'C -17 -11 -20 -4 -25 -6 C -30 -8 -29 -13 -25 -16 Z" fill-opacity=".48"/>'
	'<path d="M 7 -19 C 13 -26 25 -20 21 -13 C 19 -9 13 -10 11 -6 '
	'C 9 -2 4 -2 2 -7 C 0 -12 3 -16 7 -19 Z" fill-opacity=".66"/>'
	'<path d="M -20 8 C -14 2 -8 7 -10 13 C -12 18 -8 20 -4 17 '
	'C 0 14 5 18 3 22 C 1 26 -6 25 -9 22 C -13 19 -18 23 -23 19 '
	'C -27 16 -25 11 -20 8 Z" fill-opacity=".44"/>'
	'<ellipse cx="21" cy="6" rx="3.4" ry="2.2" fill-opacity=".74"/>'
	'<ellipse cx="13" cy="22" rx="2" ry="3.1" fill-opacity=".55"/>'
	'<path d="M 2 4 C 4 1 8 2 9 5 C 10 8 7 10 4 9 C 1 8 0 6 2 4 Z" '
		'fill-opacity=".34"/>'
)


#============================================
def gallery_organelle(kind: str, width: float, height: float, color: str) -> svg_tools.parts.SvgPart:
	"""Add schematic lysosome contents to the shared membrane part at either size."""
	part = svg_tools.organelles.parts.organelle(kind=kind, width=width, height=height, color=color)
	if kind == 'lysosome':
		contents = (f'<g transform="scale({width / 100} {height / 100})" fill="#660033" fill-opacity=".64" '
			f'data-role="lysosome-contents">{LYSOSOME_CONTENTS}</g>')
		return svg_tools.parts.SvgPart(part.fragment + contents, part.bounds, part.anchors)
	return part


#============================================
def gallery_nucleus() -> svg_tools.parts.SvgPart:
	"""Place representative interphase chromatin and one nucleolus inside the envelope."""
	envelope = svg_tools.organelles.parts.nucleus(width=130, height=115, color='#cbdcf0')
	group = svg_tools._xml.parse(envelope.fragment)
	group[0].attrib['stroke'] = 'none'
	outer_envelope = ('<path data-role="outer-nuclear-membrane" fill="none" stroke="#344651" '
		'stroke-width="1.8" d="M -61.15 -11 A 62.4 55.2 0 1 1 -61.15 11"/>')
	contents = (
		'<path data-role="chromatin" fill="#001966" fill-opacity=".12" '
		'd="M -42 -20 C -39 -28 -29 -32 -24 -27 C -20 -23 -27 -20 -28 -16 '
		'C -29 -12 -44 -12 -42 -20 Z M -38 18 C -33 14 -29 20 -22 20 '
		'C -15 20 -17 26 -24 29 C -29 31 -44 27 -38 18 Z M 19 25 '
		'C 21 19 26 24 32 19 C 36 16 42 20 40 25 C 37 33 17 33 19 25 Z"/>'
		'<path data-role="nucleolus" fill="#460a5c" fill-opacity=".35" '
		'd="M 1 -11 C 1 -19 8 -23 16 -22 C 24 -23 31 -16 30 -8 '
		'C 30 1 22 8 13 5 C 4 4 -1 -2 1 -11 Z"/>'
	)
	return svg_tools.parts.SvgPart(lxml.etree.tostring(group, encoding='unicode') + outer_envelope + contents,
		envelope.bounds, envelope.anchors)


#============================================
def er_nuclear_junction() -> svg_tools.parts.SvgPart:
	"""Continue the rough-ER lumen through the gap in the outer nuclear rim."""
	# Section the central turn just before the rounded shoulder. The rear rim and
	# the two edges of its visible wall meet the continuation at the same ruling.
	upper = 'M 934.31 213.23 C 938 215.45 950 205 960.85 199'
	lower = 'M 934.31 220.38 C 943 214.8 950 219 960.85 221'
	fragment = (
		'<g data-role="er-nuclear-junction" stroke="#344651" stroke-width="1.1" '
		'stroke-linecap="round" stroke-linejoin="round">'
		'<defs><linearGradient id="er-lumen" gradientUnits="userSpaceOnUse" '
		'x1="934.31" y1="0" x2="960.85" y2="0">'
		'<stop stop-color="#afb0c8"/><stop offset="1" stop-color="#cbdcf0"/>'
		'</linearGradient></defs>'
		f'<path d="{upper} Q 959.1 210 960.85 221 '
		'C 950 219 943 214.8 934.31 220.38 Z" fill="url(#er-lumen)" stroke="none"/>'
		f'<path d="{upper} C 950 208.5 938 215.46 934.31 217.80 Z" '
		'fill="#d8d3ef" stroke="none"/>'
		f'<path d="{upper}" fill="none"/>'
		'<path d="M 934.31 217.80 C 938 215.46 950 208.5 960.85 199" fill="none"/>'
		f'<path d="{lower}" fill="none"/></g>'
	)
	return svg_tools.parts.SvgPart(fragment, (933, 198, 962, 222), {})


#============================================
def main() -> None:
	"""Write a labeled organelle gallery and a cell composition."""
	move = svg_tools.parts.transform
	parts = []
	items = (
		('mitochondrion', 'Mitochondrion', '#f3c8b7'),
		('chloroplast', 'Chloroplast', '#cce5be'),
		('rough_er', 'Rough ER', '#d8d3ef'),
		('golgi', 'Golgi apparatus', '#f5dfb5'),
		('lysosome', 'Lysosome', '#e9c7d4'),
		('vesicle', 'Transport vesicle', '#d1e6eb'),
	)
	for index, (kind, title, color) in enumerate(items):
		x = 120 + (index % 3) * 260
		y = 110 + (index // 3) * 180
		width, height = ((190, 110) if index < 4 else (105, 105))
		parts.append(move(gallery_organelle(kind, width, height, color), x=x, y=y))
		parts.append(svg_tools.text.label(x, y + 75, title, size=20, color='#344651'))
	parts.append(move(svg_tools.cells.cell_envelope(kind='animal', width=440, height=340,
		color='#edf5f1'), x=1050, y=230))
	parts.append(move(gallery_nucleus(), x=1022, y=210))
	parts.append(move(gallery_organelle('rough_er', 100, 55, '#d8d3ef'), x=890, y=217))
	parts.append(er_nuclear_junction())
	for kind, x, y, width, height, color in (
		('mitochondrion', 940, 310, 90, 50, '#f3c8b7'),
		('golgi', 1115, 155, 100, 55, '#f5dfb5'),
		('lysosome', 1145, 245, 45, 45, '#e9c7d4'),
		('vesicle', 1095, 305, 35, 35, '#d1e6eb'),
	):
		parts.append(move(gallery_organelle(kind, width, height, color), x=x, y=y))
	parts.append(svg_tools.text.label(1050, 435, 'Composed animal cell', size=19, color='#344651'))
	output = pathlib.Path('_temp/svg_toolkit/organelles/organelles.svg')
	output.parent.mkdir(parents=True, exist_ok=True)
	svg_tools.drawing.write_svg(output, 1300, 465, 'Schematic organelles',
		'Six labeled organelles, including a chloroplast, are shown separately. '
		'Selected organelles are arranged in an animal cell with a nucleus and nucleolus. '
		'One rough-ER sheet visibly continues into the outer nuclear membrane.',
		''.join(part.fragment for part in parts))


if __name__ == '__main__':
	main()

#!/usr/bin/env python3
"""Draw organelle parts and a separately composed animal cell."""

import pathlib

import svg_tools.cells
import svg_tools.organelles.parts
import svg_tools.drawing
import svg_tools.parts
import svg_tools.text


LYSOSOME_CONTENTS = (
	'<path d="M -25 -20 C -27 -26 -16 -28 -13 -23 C -11 -20 -5 -18 -9 -13 '
	'C -13 -7 -24 -10 -25 -20 Z"/>'
	'<path d="M 4 -23 Q 2 -27 7 -29 Q 12 -33 14 -28 L 15 -23 '
	'Q 16 -19 10 -19 Z" fill-opacity=".48"/>'
	'<path d="M 16 -11 C 21 -17 32 -15 31 -7 C 31 -1 23 1 17 -3 '
	'C 14 -5 13 -7 16 -11 Z"/>'
	'<path d="M -27 -1 Q -24 -3 -21 3 Q -18 7 -14 7 Q -10 12 -15 15 '
	'C -25 17 -32 7 -27 -1 Z" fill-opacity=".48"/>'
	'<path d="M -6 -1 Q -4 -7 2 -6 Q 7 -5 9 1 Q 11 6 4 7 '
	'Q -4 10 -6 5 Z"/>'
	'<path d="M -9 16 C -7 12 -3 16 0 19 C 3 22 8 20 9 16 '
	'C 10 13 14 11 17 13 C 22 16 14 20 16 22 C 18 24 24 21 23 25 '
	'C 22 29 14 30 10 26 C 8 24 6 25 4 28 Q 1 32 -3 28 '
	'C -6 25 0 24 -3 21 Q -11 21 -9 16 Z"/>'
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
	return svg_tools.parts.SvgPart(envelope.fragment + contents, envelope.bounds, envelope.anchors)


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
	# The connection to the outer nuclear membrane lies outside this view.
	parts.append(move(gallery_organelle('rough_er', 100, 55, '#d8d3ef'), x=897, y=217))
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
		'The connection between rough ER and the outer nuclear membrane lies outside this view.',
		''.join(part.fragment for part in parts))


if __name__ == '__main__':
	main()

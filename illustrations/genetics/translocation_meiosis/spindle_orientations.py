#!/usr/bin/env python3
"""Show how the numbered LECT13D quadrivalent attaches to each spindle pole."""

import argparse
import cmath
import pathlib

from illustrations.genetics.translocation_meiosis import pairing_animation
from svg_tools import annotations, drawing


CENTER = 530 + 240j
INK = '#263B43'
POLES = ((-365, '#23634D', 'Pole A'), (365, '#684380', 'Pole B'))
PATTERNS = {
	'adjacent_1': ('12', '34'),
	'adjacent_2': ('13', '24'),
	'alternate': ('14', '23'),
}


#============================================
def spindle(pairs: dict[str, pairing_animation.Pair], pattern: str, *, vertical_axis: bool, namespace: str) -> str:
	"""Connect each numbered sister pair to the pole that pulls it at anaphase I."""
	left, right = PATTERNS[pattern]
	if sorted(left + right) != sorted(pairs):
		raise ValueError('Each centromere must connect to exactly one spindle pole')
	anchors = {name: pair.collar() - CENTER for name, pair in pairs.items()}
	chromosomes = ''.join(pair.draw(f'{namespace}-chromosome-{name}') for name, pair in pairs.items())
	body = (f'<g transform="translate({-CENTER.real:g} {-CENTER.imag:g})">'
		f'{chromosomes}</g>')

	fibers = ''
	collars = ''
	fiber_colors = {}
	poles = ''
	labels = ''
	for (x, color, label), names in zip(POLES, (left, right), strict=True):
		side = 1 if x > 0 else -1
		if vertical_axis:
			x = side*310
		for name in names:
			# Route fibers in a left-to-right frame, then turn the spindle back onto the fixed chromosomes.
			point = anchors[name]*-1j if vertical_axis else anchors[name]
			fiber_colors[name] = color
			vertical = 1 if point.imag > 0 else -1
			if vertical_axis:
				lift = 158 if side != (1 if point.real > 0 else -1) else 87
				near = complex(point.real + side*43, vertical*lift)
				far = complex(x-side*69, vertical*lift*.75)
			elif side != (1 if point.real > 0 else -1):
				# Separate the two crossing fibers in this projection so both collars stay visible.
				lane = point.imag + side * -77
				near = complex(point.real + side*63, lane)
				far = complex(x-side*118, lane)
			else:
				near = complex(point.real + side*95, point.imag*1.21)
				far = complex(x-side*118, point.imag*.64)
			d = (f'M {point.real:g} {point.imag:g} C {near.real:g} {near.imag:g} '
				f'{far.real:g} {far.imag:g} {x-side*22:g} {7*vertical:g}')
			fibers += f'<g id="{namespace}-fiber-{name}-pole-{label[-1].lower()}">'
			fibers += annotations.curved_connector(d, color='#FFFFFF', stroke_width=8).fragment
			fibers += annotations.curved_connector(d, color=color, stroke_width=4,
				head='filled', head_size=13).fragment
			fibers += '</g>'
			collars += f'<circle cx="{point.real:g}" cy="{point.imag:g}" r="4.5" fill="{color}"/>'
		for index in range(8):
			tip = x + cmath.rect(24, index*cmath.pi/4)
			poles += drawing.line(x, 0, tip.real, tip.imag, color=color, width=2.4)
		poles += f'<circle cx="{x}" cy="0" r="9" fill="{color}"/>'
		if vertical_axis:
			labels += drawing.text(104, x - 9, label, size=28, color=color)
			labels += drawing.text(104, x + 26, ' + '.join(names), size=35, color=INK)
		else:
			labels += drawing.text(x, 62, label, size=28, color=color)
			labels += drawing.text(x, 99, ' + '.join(names), size=35, color=INK)

	numbers = ''
	for name, point in anchors.items():
		# Keep the number clear of both the collar and the outgoing fibers.
		direction = 1 if point.imag > 0 else -1
		center = point + complex(38 if point.real > 0 else -38, 42*direction)
		numbers += f'<circle cx="{center.real:g}" cy="{center.imag:g}" r="17" fill="#FFFFFF"/>'
		numbers += drawing.text(center.real, center.imag + 8, name, size=34, color=fiber_colors[name])
	spindle_parts = fibers + collars + poles
	if vertical_axis:
		spindle_parts = f'<g transform="rotate(90)">{spindle_parts}</g>'
	return body + spindle_parts + labels + numbers


#============================================
def generate(output: pathlib.Path) -> None:
	"""Draw all three spindle patterns around the final quadrivalent pose."""
	output.mkdir(parents=True, exist_ok=True)
	pairs = pairing_animation.pose(25, '1324')
	if pairs['1'].colors[0] != pairs['3'].colors[0] or pairs['2'].colors[0] != pairs['4'].colors[0]:
		raise ValueError('Numbered chromosomes must retain their homologous centromeres')
	for name, title, vertical_axis in (('adjacent_1', 'Adjacent-1', False), ('adjacent_2', 'Adjacent-2', True)):
		body = spindle(pairs, name, vertical_axis=vertical_axis, namespace=name)
		left, right = PATTERNS[name]
		description = (f'Spindle fibers connect chromosomes {left[0]} and {left[1]} to pole A '
			f'and chromosomes {right[0]} and {right[1]} to pole B.')
		drawing.write_svg(output / f'spindle_{name}.drawn.svg', 880, 700, title, description,
			f'<g transform="translate(440 350)">{body}</g>')

	body = ''
	for x, vertical_axis, label in ((395, False, 'Starting axis from Adjacent-1'),
			(1205, True, 'Starting axis from Adjacent-2')):
		route = spindle(pairs, 'alternate', vertical_axis=vertical_axis, namespace=f'alternate-{x}')
		body += (f'<g transform="translate({x} 320) scale(.91)">{route}</g>'
			+ drawing.text(x, 653, label, size=34, color=INK))
	drawing.write_svg(output / 'spindle_alternate.drawn.svg', 1600, 675, 'Alternate segregation',
		'Two schematic views represent the two alternate routes in the exercise model. Both send '
		'derivative chromosomes 1 and 4 to pole A and wildtype chromosomes 2 and 3 to pole B.', body)


#============================================
def main() -> None:
	"""Parse the output directory and generate the spindle diagrams."""
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('-o', '--output-dir', type=pathlib.Path, required=True)
	generate(parser.parse_args().output_dir)


if __name__ == '__main__':
	main()

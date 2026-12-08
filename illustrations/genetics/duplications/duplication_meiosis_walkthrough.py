#!/usr/bin/env python3
"""Draw the BPQ example of unequal crossing over between tandem repeats."""

import argparse
import pathlib

from svg_tools import drawing
from svg_tools.chromosomes import renderer, topology


LOCI = 'ABCDEFGH'
SPACING = 100
LEFT_SIZE = 3
REPEAT_SIZE = 2
REPEAT_WIDTH = REPEAT_SIZE * SPACING
MARGIN = 62
GAP = 42
Y_TOP, Y_BOTTOM = 74, 211
INK = '#213547'
GUIDE = '#657B91'
EXCHANGE = '#A31B46'
PALETTE = {
	('upper', 'flank'): '#24578F',
	('upper', 'repeat'): '#4B7CAB',
	('lower', 'flank'): '#A64A19',
	('lower', 'repeat'): '#C58355',
}
GENE_PALETTE = {
	(source, locus): color
	for source in ('upper', 'lower')
	for loci, color in (('ABC', '#BFE3DC'), ('DE', '#FFFFCC'), ('FGH', '#E3CCBF'))
	for locus in loci
}


#============================================
def three_repeats(model: topology.Chromatid) -> topology.Chromatid:
	"""Expand DE into three adjacent copies while retaining the original flanks."""
	left, tail = topology.split(model, LEFT_SIZE / len(LOCI))
	repeat, right = topology.split(tail, REPEAT_WIDTH / tail.length)
	return topology.join(left, repeat, topology.copy(repeat, f'{model.id}-repeat-2'),
		topology.copy(repeat, f'{model.id}-repeat-3'), right)


#============================================
def rod(name: str, model: topology.Chromatid, x: float, y: float) -> str:
	"""Draw the material at one scale, including after the length changes."""
	return renderer.render_path(name, model, f'M {x:g} {y:g} H {x + model.length:g}',
		width=40, palette=PALETTE, gene_palette=GENE_PALETTE).fragment


#============================================
def labeled_rod(name: str, model: topology.Chromatid, x: float, y: float, caption: str) -> str:
	return drawing.text(x, y - 34, caption, size=32, color=INK, anchor='start') + rod(name, model, x, y)


#============================================
def main(output_dir: pathlib.Path) -> None:
	output_dir.mkdir(parents=True, exist_ok=True)
	base = topology.chromosome('upper', length=len(LOCI) * SPACING, centromere=2 / len(LOCI),
		genes={letter: (index + .5) / len(LOCI) for index, letter in enumerate(LOCI)},
		regions=((0, 'flank'), (LEFT_SIZE / len(LOCI), 'repeat'), ((LEFT_SIZE + REPEAT_SIZE) / len(LOCI), 'flank')))
	homolog = topology.homolog(base, 'lower', alleles={letter: letter.lower() for letter in LOCI})
	upper, lower = three_repeats(base), three_repeats(homolog)
	upper_cut = LEFT_SIZE * SPACING + REPEAT_WIDTH
	lower_cut = upper_cut + REPEAT_WIDTH
	upper_left, upper_right = topology.split(upper, upper_cut / upper.length)
	lower_left, lower_right = topology.split(lower, lower_cut / lower.length)
	products = topology.join(upper_left, lower_right), topology.join(lower_left, upper_right)
	topology.validate_conservation((upper, lower), products)
	if any(len(topology.project_centromeres(product)) != 1 for product in products):
		raise ValueError('Each unequal crossover product needs one centromere')

	x_top = MARGIN + REPEAT_WIDTH
	cut_x = x_top + upper_cut
	width = x_top + upper.length + GAP + MARGIN
	upper_row = labeled_rod('upper', upper, x_top, Y_TOP, 'Upper chromatid')
	ordered = upper_row + labeled_rod('lower', lower, x_top, Y_BOTTOM, 'Lower chromatid')
	aligned = upper_row + labeled_rod('lower', lower, MARGIN, Y_BOTTOM, 'Lower chromatid')
	line = drawing.line
	cut_y = (Y_TOP + Y_BOTTOM) / 2
	aligned += line(cut_x, Y_TOP + 22, cut_x, cut_y - 18, color=GUIDE, width=3, dash='6 5')
	aligned += line(cut_x, cut_y + 18, cut_x, Y_BOTTOM - 22, color=GUIDE, width=3, dash='6 5')
	aligned += line(cut_x - 13, cut_y - 13, cut_x + 13, cut_y + 13, color=EXCHANGE, width=6)
	aligned += line(cut_x - 13, cut_y + 13, cut_x + 13, cut_y - 13, color=EXCHANGE, width=6)

	left_end, right_start = cut_x - GAP, cut_x + GAP
	trace = line(left_end, Y_BOTTOM, right_start, Y_TOP, color=GUIDE, width=6, dash='10 8')
	trace += line(left_end, Y_TOP, right_start, Y_BOTTOM, color='#FFFFFF', width=14)
	trace += line(left_end, Y_TOP, right_start, Y_BOTTOM, color=INK, width=6)
	trace += labeled_rod('upper-left', upper_left, x_top - GAP, Y_TOP, 'Join 1 starts here')
	trace += rod('upper-right', upper_right, right_start, Y_TOP)
	trace += labeled_rod('lower-left', lower_left, MARGIN - GAP, Y_BOTTOM, 'Join 2 starts here')
	trace += rod('lower-right', lower_right, right_start, Y_BOTTOM)

	revealed = ''
	for index, (product, y) in enumerate(zip(products, (Y_TOP, Y_BOTTOM), strict=True), 1):
		copies = sum(region.region_id == 'repeat' for region in topology.project_regions(product))
		revealed += labeled_rod(f'product-{index}', product, MARGIN, y, f'{index}. {copies} copies of DE')
	for stage, description, body in (
		('orders', 'Both chromatids contain three consecutive copies of DE.', ordered),
		('aligned', 'The lower chromatid shifts left by one repeat. The X aligns the first upper boundary '
			'between copies with the second lower boundary between copies.', aligned),
		('joins', 'Join 1 connects upper left to lower right. Join 2 connects lower left to upper right.', trace),
		('products', 'Join 1 yields two copies of DE. Join 2 yields four copies. Each product keeps one centromere.',
			revealed),
	):
		drawing.write_svg(output_dir / f'duplication_bpq_{stage}.drawn.svg', width, 252,
			f'Unequal crossover, {stage}', description, body)


if __name__ == '__main__':
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('--output-dir', required=True, type=pathlib.Path)
	main(parser.parse_args().output_dir)

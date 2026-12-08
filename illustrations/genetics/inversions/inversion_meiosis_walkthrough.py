#!/usr/bin/env python3
"""Draw the 12-locus paracentric and pericentric practice cases."""

import argparse
import pathlib

from illustrations.genetics.inversions import inversion_alignments
from illustrations.genetics.inversions import inversion_loops
from svg_tools import drawing
from svg_tools.chromosomes import renderer, topology


LOCI = 'ABCDEFGHIJKL'
SPACING = 100
LENGTH = len(LOCI) * SPACING
INVERSION_START = 4 * SPACING
INVERSION_END = 8 * SPACING
X_LEFT = 80
Y_TOP, Y_BOTTOM = 74, 211
CUT = LENGTH // 2
BLUE = 'standard-loop'
RUST = 'inverted-loop'
PALETTE = inversion_loops.HOMOLOG_PALETTE
GENE_PALETTE = {
	(source, locus): color
	for source in (BLUE, RUST)
	for loci, color in (('ABCD', '#BFE3DC'), ('EFGH', '#FFFFCC'), ('IJKL', '#E3CCBF'))
	for locus in loci
}


#============================================
def parents(centromere_gap: int) -> tuple[topology.Chromatid, topology.Chromatid]:
	"""Place the centromere between the chosen loci and invert E through H."""
	genes = {locus: (index + .5) / len(LOCI) for index, locus in enumerate(LOCI)}
	centromere = centromere_gap / len(LOCI)
	standard = topology.chromosome(BLUE, length=LENGTH, centromere=centromere, genes=genes)
	homolog = topology.chromosome(RUST, length=LENGTH, centromere=centromere, genes=genes,
		regions=inversion_loops.inversion_regions(INVERSION_START / LENGTH, INVERSION_END / LENGTH))
	left, remainder = topology.split(homolog, INVERSION_START / LENGTH)
	interval, right = topology.split(remainder, (INVERSION_END - INVERSION_START) / remainder.length)
	return standard, topology.join(left, topology.reverse(interval), right)


#============================================
def rod(name: str, model: topology.Chromatid, x: float, y: float) -> str:
	"""Keep the same drawing scale on both intact chromatids and cut pieces."""
	x_end = x + model.length
	distance = 0
	textures = []
	for span in model.spans:
		stop = distance + span.length
		in_inverted_interval = span.source.id == RUST and INVERSION_START <= span.start < span.stop <= INVERSION_END
		color = PALETTE[span.source.id, 'inverted' if in_inverted_interval else 'body']
		first, last = (distance, stop) if span.orientation == 1 else (stop, distance)
		textures.append(renderer.DirectionalTexture(first, last, color))
		distance = stop
	return renderer.render_path(name, model, f'M {x:g} {y:g} H {x_end:g}', width=40,
		palette=PALETTE, gene_palette=GENE_PALETTE, directional_textures=tuple(textures)).fragment


#============================================
def rows(items: tuple[tuple[tuple[str, topology.Chromatid, float], ...], ...],
		labels: tuple[str, str]) -> str:
	"""Label each row at a fixed height so the artwork stays anchored on advance."""
	body = ''
	for y, pieces, caption in zip((Y_TOP, Y_BOTTOM), items, labels, strict=True):
		body += inversion_alignments.label(pieces[0][2], y - 34, caption, 32, anchor='start')
		for name, model, x in pieces:
			body += rod(name, model, x, y)
	return body


#============================================
def write_case(output_dir: pathlib.Path, kind: str, centromere_gap: int,
		product_labels: tuple[str, str]) -> None:
	"""Trace the same four chromosome pieces from the aligned view to the answers."""
	standard, inverted = parents(centromere_gap)
	flipped = topology.reverse(inverted)
	blue_left, blue_right = topology.split(standard, CUT / LENGTH)
	rust_left, rust_right = topology.split(flipped, CUT / LENGTH)
	first = topology.join(blue_left, rust_right)
	# The question bank reads both answer choices from their blue ends.
	second = topology.reverse(topology.join(rust_left, blue_right))
	topology.validate_conservation((standard, inverted), (first, second))

	before = rows(((('standard', standard, X_LEFT),), (('inverted', inverted, X_LEFT),)),
		('Standard chromatid', 'Inverted chromatid'))
	aligned = rows(((('standard', standard, X_LEFT),), (('flipped', flipped, X_LEFT),)),
		('Standard chromatid', 'Inverted, end for end'))
	line = drawing.line
	guides = ''.join(line(X_LEFT + (index + .5) * SPACING, Y_TOP + 25,
		X_LEFT + (index + .5) * SPACING, Y_BOTTOM - 30,
		color='#97AAB9', width=3, dash='7 6') for index in range(4, 8))
	cut_x, cut_y = X_LEFT + CUT, (Y_TOP + Y_BOTTOM) / 2
	crossover = (line(cut_x - 13, cut_y - 13, cut_x + 13, cut_y + 13,
		color=inversion_alignments.EXCHANGE, width=6)
		+ line(cut_x - 13, cut_y + 13, cut_x + 13, cut_y - 13,
		color=inversion_alignments.EXCHANGE, width=6))

	gap = 42
	left, right = cut_x - gap, cut_x + gap
	trace = line(left, Y_BOTTOM, right, Y_TOP, color=inversion_alignments.GUIDE, width=6, dash='10 8')
	trace += line(left, Y_TOP, right, Y_BOTTOM, color='#FFFFFF', width=14)
	trace += line(left, Y_TOP, right, Y_BOTTOM, color=inversion_alignments.INK, width=6)
	trace += rows((
		(('blue-left', blue_left, X_LEFT - gap), ('blue-right', blue_right, right)),
		(('rust-left', rust_left, X_LEFT - gap), ('rust-right', rust_right, right)),
	), ('Join 1 starts here', 'Join 2 starts here'))
	products = rows(((('product-one', first, X_LEFT),), (('product-two', second, X_LEFT),)),
		product_labels)

	for stage, description, body in (
		('orders', 'E through H is reversed in the lower chromatid.', before),
		('aligned', 'The inverted chromatid is turned end for end. The X is between F and G.',
			guides + aligned + crossover),
		('joins', 'The solid line connects upper left to lower right. The dashed line connects lower left to upper right.',
			trace),
		('products', 'Two direct crossover products, both displayed from their blue ends. ' + '. '.join(product_labels),
			products),
	):
		drawing.write_svg(output_dir / f'{kind}_bpq_{stage}.drawn.svg', 1360, 252,
			f'{kind.capitalize()} inversion, {stage}', description, body)


#============================================
def main(output_dir: pathlib.Path) -> None:
	output_dir.mkdir(parents=True, exist_ok=True)
	write_case(output_dir, 'paracentric', 2, ('1. Dicentric (2 centromeres)', '2. Acentric (0 centromeres)'))
	write_case(output_dir, 'pericentric', 5, ('1. Duplicates A-D, lacks I-L', '2. Duplicates I-L, lacks A-D'))


if __name__ == '__main__':
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('--output-dir', required=True, type=pathlib.Path)
	main(parser.parse_args().output_dir)

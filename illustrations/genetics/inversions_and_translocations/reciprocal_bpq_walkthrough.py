#!/usr/bin/env python3
"""Redraw BPQ translocation item ffd1_6f73 with the shared chromosome renderer."""

import argparse
import pathlib

from svg_tools import annotations, drawing
from svg_tools.chromosomes import renderer, topology
from illustrations.genetics.inversions_and_translocations.gene_label_styling import recolor_gene_labels


INK = '#263B43'
# Gene order, chromosome body, gene-card fill, and gene-label ink for each source region.
FRAGMENTS = {
	('one', 'left'): ('DEF', '#BC432C', '#FFD0C4', '#91262E'),
	('one', 'right'): ('GHIJKL', '#EAB62D', '#FFE39A', '#705000'),
	('two', 'left'): ('RST', '#245EA8', '#BDDBFA', '#194F86'),
	('two', 'right'): ('UVWX', '#209982', '#AFE6D8', '#005347'),
}
PALETTE = {region: body for region, (_, body, _, _) in FRAGMENTS.items()}
GENE_CARD_COLORS = {
	(chromosome, gene): card
	for (chromosome, _side), (genes, _body, card, _ink) in FRAGMENTS.items()
	for gene in genes
}
GENE_COLORS = {
	gene: ink for genes, _, _, ink in FRAGMENTS.values() for gene in genes
}


def row(name: str, label: str, pieces: tuple[topology.Chromatid, ...], x: float,
		y: float, *, gap: float = 0) -> str:
	"""Draw the letters and each fragment's original caps and cut ends."""
	body = drawing.text(x - 34, y + 9, label, size=30, color=INK)
	for index, piece in enumerate(pieces):
		end = x + piece.length
		part = renderer.render_path(f'{name}-{index}', piece, f'M {x:g} {y:g} H {end:g}',
			width=36, palette=PALETTE, gene_palette=GENE_CARD_COLORS, mark_cuts=True)
		body += recolor_gene_labels(part.fragment, GENE_COLORS)
		x = end + gap
	return body


def render(output: pathlib.Path) -> None:
	"""Keep the BPQ fragment colors, gene orders, telomeres, and answer order."""
	parents = []
	for name in ('one', 'two'):
		left = FRAGMENTS[name, 'left'][0]
		right = FRAGMENTS[name, 'right'][0]
		order = left + right
		cut = len(left) / len(order)
		model = topology.chromosome(name, length=72 * len(order),
			genes={gene: (index + .5) / len(order) for index, gene in enumerate(order)},
			regions=((0, 'left'), (cut, 'right')))
		parents.append(topology.split(model, cut))
	(left_one, right_one), (left_two, right_two) = parents
	turned_one = topology.reverse(right_one)
	turned_two = topology.reverse(left_two)
	# A puts a telomere at its join. Draw the two fragments with both ends visible.
	choices = {
		'A': (right_one, turned_two),
		'B': (topology.join(left_one, right_two),),
		'C': (topology.join(turned_one, right_two),),
		'D': (topology.join(turned_one, turned_two),),
		'E': (topology.join(left_one, turned_two),),
	}
	for first, second in (('B', 'D'), ('C', 'E')):
		topology.validate_conservation((*parents[0], *parents[1]), (*choices[first], *choices[second]))

	question = drawing.text(75, 42, 'Original chromosomes', size=35, color=INK, anchor='start')
	question += drawing.text(835, 42, 'Candidate products', size=35, color=INK, anchor='start')
	cut_pieces = ''
	for number, pieces in enumerate(parents, 1):
		y = 134 + 111 * (number - 1)
		question += row(f'original-{number}', str(number), (topology.join(*pieces),), 75, y)
		cut_x = 75 + pieces[0].length
		question += annotations.curved_connector(f'M {cut_x:g} {y-67} V {y-27}',
			color=INK, stroke_width=3, head='filled', head_size=10).fragment
		cut_pieces += row(f'cut-{number}', str(number), pieces, 64, 51 + 83 * (number - 1), gap=40)
	for index, (letter, pieces) in enumerate(choices.items()):
		question += row(f'choice-{letter}', letter, pieces, 835, 108 + 78 * index)
	answer = row('choice-A', 'A', choices['A'], 64, 50)
	answer += row('choice-D', 'D', choices['D'], 64, 140)

	output.mkdir(parents=True, exist_ok=True)
	drawing.write_svg(output / 'reciprocal_bpq_question.drawn.svg', 1594, 459,
		'BPQ reciprocal translocation question',
		'Chromosome 1 breaks at DEF | GHIJKL and chromosome 2 at RST | UVWX. '
		'Candidate products are A: GHIJKL-TSR, B: DEF-UVWX, C: LKJIHG-UVWX, '
		'D: LKJIHG-TSR, and E: DEF-TSR. Original telomeres are next to D, L, R, and X.', question)
	drawing.write_svg(output / 'reciprocal_bpq_pieces.drawn.svg', 779, 168,
		'Four cut pieces from the BPQ translocation',
		'The first chromosome splits into DEF and GHIJKL. The second splits into RST and UVWX. '
		'The gray caps stay next to D, L, R, and X.', cut_pieces)
	drawing.write_svg(output / 'reciprocal_bpq_answer.drawn.svg', 747, 180,
		'Compare products A and D from the BPQ translocation',
		'A puts the L telomere next to the T break. D uses the same two pieces, '
		'but turns the first so the G and T breaks meet and the gray caps face outward.', answer)


if __name__ == '__main__':
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('--output-dir', required=True, type=pathlib.Path)
	render(parser.parse_args().output_dir)

#!/usr/bin/env python3
"""Draw the two participating chromatids and follow their crossover products."""

import argparse
import pathlib

from illustrations.genetics.inversions import inversion_loops
import svg_tools.chromosomes.renderer
import svg_tools.chromosomes.topology
import svg_tools.drawing


INK = '#213547'
GUIDE = '#657B91'
EXCHANGE = '#A31B46'
LOCUS_COLORS = inversion_loops.LOCUS_COLORS


#============================================
def label(x: float, y: float, text: str, size: float = 29, *, anchor: str = 'middle') -> str:
	return svg_tools.drawing.text(x, y, text, size=size, color=INK, anchor=anchor)


#============================================
def exchange(x: float, y: float) -> str:
	"""Mark the interval where the two nonsisters exchange DNA."""
	line = svg_tools.drawing.line
	return (line(x-8, y-8, x+8, y+8, color=EXCHANGE, width=4)
		+ line(x+8, y-8, x-8, y+8, color=EXCHANGE, width=4))


#============================================
def write_synapsis(path: pathlib.Path) -> None:
	"""Open the B-D loop across the same long-armed poses as the next slide."""
	standard, inverted = inversion_loops.STANDARD_LOCI, inversion_loops.INVERTED_LOCI
	loci = (
		{'A': standard['A'], 'B': standard['B'], 'C': 600+77j, 'D': standard['C'], 'E': standard['D']},
		{'A': inverted['A'], 'D': inverted['C'], 'C': 600+123j, 'B': inverted['B'], 'E': inverted['D']},
	)
	body, _models = inversion_loops.paired_loop(pericentric=False, loci=loci)
	svg_tools.drawing.write_svg(path, 1200, 450, 'Homolog pairing with an inversion',
		'The standard ABCDE and inverted ADCBE chromatids form a broad loop. A and E pair along the arms. '
		'B, C, and D pair inside the loop and the lighter rust shade follows the inverted interval.', body, crop=True)


#============================================
def write_pairing(path: pathlib.Path, *, pericentric: bool = False, crossover: bool = True) -> None:
	"""Use the same paired poses as the standalone inversion figures."""
	body, _models = inversion_loops.paired_loop(pericentric=pericentric)
	if crossover:
		body += exchange(600, 100)
		body += svg_tools.drawing.line(606, 90, 633, 45, color=EXCHANGE, width=2)
		body += label(646, 46, 'Crossover site', anchor='start')
	position = 'inside' if pericentric else 'outside'
	detail = 'The crossover lies between B and C.' if crossover else 'No crossover occurs.'
	svg_tools.drawing.write_svg(path, 1200, 450, 'Pairing at matching loci in prophase I',
		f'One chromatid per homolog. A and D pair on the flanks; B and C pair in the loop. '
		f'Both centromere collars lie {position} the inverted interval. {detail}', body, crop=True)


#============================================
def straight_row(name: str, source: str, *, start: float, end: float, y: float,
		centromere: float, genes: dict[str, float], inverted_span: tuple[float, float] | None = None) -> str:
	"""Paint a straight pose with measured locus cards and an active centromere."""
	length = end - start
	regions = None
	if inverted_span is not None:
		first, last = inverted_span
		regions = inversion_loops.inversion_regions((first-start)/length, (last-start)/length)
	model = svg_tools.chromosomes.topology.chromosome(source, length=length,
		centromere=(centromere-start)/length,
		genes={allele: (x-start)/length for allele, x in genes.items()}, regions=regions)
	part = svg_tools.chromosomes.renderer.render_path(name, model, f'M {start} {y} H {end}',
		width=40, palette=inversion_loops.HOMOLOG_PALETTE,
		gene_palette={(source, allele): LOCUS_COLORS[allele.upper()] for allele in genes})
	return part.fragment


#============================================
def write_separated(path: pathlib.Path) -> None:
	"""Keep both parental locus orders after segregation without exchange."""
	start, end = 47, 1153
	body = ''
	for y, source, order, caption, inverted_span in (
		(95, 'standard-loop', 'ABCD', 'Standard order', None),
		(220, 'inverted-loop', 'ACBD', 'Inverted order', (289, 904)),
	):
		body += label(start, y - 35, caption, anchor='start')
		body += straight_row(source, source, start=start, end=end, y=y, centromere=232,
			genes=dict(zip(order, (117, 460, 725, 1083), strict=True)), inverted_span=inverted_span)
	svg_tools.drawing.write_svg(path, 1200, 257, 'Original gene orders after segregation',
		'The two chromatids retain their original locus order and one centromere apiece.', body)


#============================================
def write_spindle(path: pathlib.Path, *, pericentric: bool) -> None:
	"""Attach each recombinant to the pole corresponding to its centromere's homolog."""
	_, parents = inversion_loops.paired_loop(pericentric=pericentric)
	products = inversion_loops.crossover_products(*parents)
	poles = {'standard-loop': (56, 192), 'inverted-loop': (1144, 192)}
	line = svg_tools.drawing.line
	body = label(600, 34, 'Metaphase plate') + line(600, 50, 600, 350, color=GUIDE, dash='6 6')
	fibers, chromosomes, labels = '', '', ''
	# One drawing scale keeps the recombinant lengths comparable.
	scale = 820 / max(product.length for product in products)
	for index, (product, y) in enumerate(zip(products, (120, 264), strict=True)):
		length = product.length * scale
		start = (1200 - length) / 2
		if pericentric:
			site, = svg_tools.chromosomes.topology.project_centromeres(product)
			start += -135 if site.source_id == 'standard-loop' else 135
		part = inversion_loops.straight_chromatid(f'product-{index}', product, x=start, y=y,
			display_length=length)
		chromosomes += part.fragment
		sites = svg_tools.chromosomes.topology.project_centromeres(product)
		for number, site in enumerate(sites):
			ax, ay = part.anchors[f'centromere_{number}']
			px, py = poles[site.source_id]
			fibers += line(px, py, ax, ay, color=GUIDE, width=4)
		description = ('Dicentric: 2 centromeres', 'Acentric: 0 centromeres')[index]
		labels += label(start + length / 2, y + 56, '1 centromere' if pericentric else description)
	for px, py in poles.values():
		fibers += f'<circle cx="{px}" cy="{py}" r="9" fill="{GUIDE}"/>' + label(px, py+40, 'Pole', 25)
	name = 'Pericentric' if pericentric else 'Paracentric'
	detail = ('Each recombinant has one centromere and attaches toward its own pole.' if pericentric else
		'The dicentric chromatid has fibers to both poles. The acentric fragment has no attachments.')
	svg_tools.drawing.write_svg(path, 1200, 368, f'{name} crossover products at metaphase I',
		'Only the two recombinant chromatids are drawn. ' + detail, body + fibers + chromosomes + labels, crop=True)


#============================================
def write_exercise(path: pathlib.Path, *, second: bool = False) -> None:
	"""Keep locus partners in register across the two oppositely oriented chromatids."""
	line = svg_tools.drawing.line
	body = ''.join(line(x, 84, x, 227, color=GUIDE, dash='6 6') for x in (335, 580, 825))
	body += straight_row('upper', 'standard-loop', start=44, end=1116, y=84, centromere=118,
		genes=dict(zip('ABCDE', (212, 335, 580, 825, 1007), strict=True)))
	body += straight_row('lower', 'inverted-loop', start=84, end=1156, y=227, centromere=1082,
		genes=dict(zip('ebcda', (180, 335, 580, 825, 988), strict=True)), inverted_span=(258, 906))
	body += exchange(458, 146) + label(458, 183, 'First', 28)
	if second:
		body += exchange(702, 146) + label(702, 183, 'Second', 28)
	svg_tools.drawing.write_svg(path, 1200, 266, 'Two nonsister chromatids in the crossover exercise',
		'B pairs with b, C with c, and D with d. The first exchange lies between B and C. '
		+ ('The second lies between C and D.' if second else 'The two centromeres lie on opposite flanks.'),
		body, crop=True)


#============================================
def main(output_dir: pathlib.Path) -> None:
	output_dir.mkdir(parents=True, exist_ok=True)
	write_synapsis(output_dir / 'synapsis.drawn.svg')
	write_pairing(output_dir / 'paracentric_alignment.drawn.svg')
	write_pairing(output_dir / 'pericentric_alignment.drawn.svg', pericentric=True)
	write_pairing(output_dir / 'pairing_without_crossover.drawn.svg', crossover=False)
	write_separated(output_dir / 'separation_without_crossover.drawn.svg')
	write_spindle(output_dir / 'paracentric_spindle.drawn.svg', pericentric=False)
	write_spindle(output_dir / 'pericentric_spindle.drawn.svg', pericentric=True)
	write_exercise(output_dir / 'aligned_single_crossover.drawn.svg')
	write_exercise(output_dir / 'aligned_double_crossover.drawn.svg', second=True)


if __name__ == '__main__':
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('--output-dir', required=True, type=pathlib.Path)
	main(parser.parse_args().output_dir)

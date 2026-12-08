#!/usr/bin/env python3
"""Render the single-crossover review animation as an animated WebP."""

import collections.abc
import pathlib

import svg_tools.chromosomes.topology

from illustrations.genetics.chromosome_review import animation_layout
from illustrations.genetics.chromosome_review import make_chromosome_engine_mini2 as mini2


STEM = 'c22_single_crossover'
APPROACH_STEPS = 20
SEPARATION_STEPS = 20
CONTACT_FRAME = 1 + APPROACH_STEPS
Frame = animation_layout.Frame


#============================================
def frames() -> collections.abc.Iterator[Frame]:
	"""Bring two nonsister chromatids together, exchange tips, then separate them."""
	ab, wild, products = mini2.c22_products()
	parents = ab.first, ab.second, wild.first, wild.second
	svg_tools.chromosomes.topology.validate_conservation(parents, products)
	alleles = animation_layout.allele_order(products)
	if alleles != ('ab', 'a+', '+b', '++'):
		raise ValueError('C22 must produce one parental and one recombinant chromatid per homolog')

	# Before exchange the tips stay in their starting lanes. A broad bend brings the
	# breaks together without pinching the chromosome bodies or turning the caps.
	approach = ((392, 268), (438, 268), (473, 268), (503, 274.9), (530, 288.71),
		(555, 300.17), (577, 304), (600, 297.14), (621, 283.18), (641, 271.44),
		(657, 268), (671, 268), (685, 268))

	def strands(model: tuple[svg_tools.chromosomes.topology.Chromatid, ...], bend: float, *,
			crossed: bool) -> str:
		template = mini2.C22_BEND if crossed else approach
		inner = tuple((x, 268 + bend*(y-268)) for x, y in template)
		poses = (((392, 220), (705, 220)), inner, tuple((x, 608-y) for x, y in inner),
			((392, 388), (705, 388)))
		body = mini2.c22_exchange_bodies(model, poses)
		return f'<g transform="translate(140 189) scale(2.24) translate(-392 -220)">{body}</g>'

	yield animation_layout.stage('Start with two replicated homologs', strands(parents, 0, crossed=False)), 1000
	for t in animation_layout.steps(APPROACH_STEPS):
		scene = strands(parents, .48*t, crossed=False)
		caption = 'The two inner nonsister chromatids meet between the loci'
		yield animation_layout.stage(caption, scene), animation_layout.STEP_MS

	contact = '<circle cx="554.4" cy="377.2" r="25" fill="none" stroke="#996000" stroke-width="5"/>'
	yield animation_layout.stage('The nonsisters exchange tips',
		strands(products, 1, crossed=True) + contact), 950
	for t in animation_layout.steps(SEPARATION_STEPS):
		scene = strands(products, 1-t, crossed=True)
		caption = 'Follow the exchanged tips as the arms move apart'
		yield animation_layout.stage(caption, scene), animation_layout.STEP_MS

	key = ''
	for allele, model, y in zip(alleles, products, (189, 297, 458, 565), strict=True):
		key += animation_layout.label(897, y + 8, allele, 33, anchor='start', mono=True)
		kind = 'Recombinant' if model.junctions else 'Parental'
		key += animation_layout.label(973, y + 7, kind, 25, anchor='start')
	yield animation_layout.stage('Two parental and two recombinant chromatids',
		strands(products, 0, crossed=True) + key), 2250


#============================================
def generate(output: pathlib.Path, *, preview: bool = False) -> pathlib.Path:
	"""Write the C22 animation or a preview whose middle panel is the tip exchange."""
	return animation_layout.generate_clip(output, STEM, frames(), event_index=CONTACT_FRAME,
		preview=preview)


#============================================
def main() -> None:
	"""Run this recipe from the command line."""
	animation_layout.run_cli(__doc__, generate)


if __name__ == '__main__':
	main()

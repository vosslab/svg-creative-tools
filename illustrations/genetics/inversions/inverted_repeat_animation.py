#!/usr/bin/env python3
"""Draw how intrachromatid recombination between inverted repeats reverses a segment."""

import argparse
import collections.abc
import math
import pathlib

import svgpathtools

import svg_tools.animation
from svg_tools import drawing
from svg_tools.chromosomes import renderer, topology


NAME = 'inverted_repeat_recombination'
WIDTH, HEIGHT = 1320, 360
INK = '#213547'
EXCHANGE = '#932D53'
LEFT, RIGHT, MID_Y = 15, 1305, 310
LENGTH = RIGHT - LEFT
BODY_WIDTH = 46
GENE_ORDER = 'ABCXYZ'
FOLDED = svgpathtools.parse_path(
	'M 310 310 C 410 310 558 310 610 274 C 639 254 642 224 627 201 '
	'C 616 184 589 173 554 158 C 489 130 488 69 546 42 C 602 16 718 16 774 42 '
	'C 832 69 831 130 766 158 C 731 173 704 184 693 201 '
	'C 678 224 681 254 710 274 C 762 310 910 310 1010 310')
# Locate the matching bands on the two close, facing sides of the folded neck.
REPEAT = (FOLDED[0].length() + FOLDED[1].length(0, .65)) / FOLDED.length()
REPEAT_HALF_WIDTH = .037
PALETTE = {('chromatid', 'arm'): '#24578F', ('chromatid', 'repeat'): '#F7BA46',
	('chromatid', 'interval'): '#5A95C9'}
LOCUS_PALETTE = {('chromatid', allele): color for allele, color in
	zip(GENE_ORDER, ('#D1E3BF', '#BFE3DC', '#DDE8FA', '#DAD6F2', '#F5DFDA', '#E3BFD7'), strict=True)}
TITLE = 'Inversion by recombination between inverted repeats'
DESCRIPTION = ('Two gold repeats in opposite orientations flank A, B, C, X, Y, and Z. '
	'One chromatid folds to align the repeats. After exchange it opens back out with the '
	'gene order Z, Y, X, C, B, A. The flanking regions and centromere are preserved.')


#============================================
def models() -> tuple[topology.Chromatid, topology.Chromatid]:
	"""Keep both arms and both repeats when reversing the material between exchange points."""
	left, right = REPEAT, 1 - REPEAT
	genes = {allele: left + (index + 1)*(right - left)/(len(GENE_ORDER) + 1)
		for index, allele in enumerate(GENE_ORDER)}
	regions = ((0, 'arm'), (left - REPEAT_HALF_WIDTH, 'repeat'),
		(left + REPEAT_HALF_WIDTH, 'interval'), (right - REPEAT_HALF_WIDTH, 'repeat'),
		(right + REPEAT_HALF_WIDTH, 'arm'))
	before = topology.chromosome('chromatid', length=LENGTH, centromere=.12, genes=genes, regions=regions)
	head, rest = topology.split(before, left)
	middle, tip = topology.split(rest, (right - left)/(1 - left))
	after = topology.join(head, topology.reverse(middle), tip)
	topology.validate_conservation((before,), (after,))
	if ''.join(gene.allele for gene in topology.project_genes(after)) != GENE_ORDER[::-1]:
		raise ValueError('Recombination must reverse only the flanked gene order')
	return before, after


#============================================
def folding_pose(amount: float) -> svgpathtools.Path:
	"""Ease the chromatid into a broad loop while keeping the same centerline length."""
	pieces = []
	offset = LEFT
	for segment in FOLDED:
		span = LENGTH * segment.length() / FOLDED.length()
		flat_points = (complex(offset + span*index/3, MID_Y) for index in range(4))
		points = [flat + (bent - flat)*amount
			for flat, bent in zip(flat_points, segment.bpoints(), strict=True)]
		pieces.append(svgpathtools.CubicBezier(*points))
		offset += span
	pose = svgpathtools.Path(*pieces)
	return pose.scaled(LENGTH / pose.length(), origin=complex((LEFT + RIGHT)/2, MID_Y))


#============================================
def repeat_position(pose: svgpathtools.Path, fraction: float) -> tuple[complex, complex]:
	"""Locate a repeat by distance along the chromatid."""
	parameter = pose.ilength(pose.length()*fraction)
	return pose.point(parameter), pose.unit_tangent(parameter)


#============================================
def chromatid(name: str, model: topology.Chromatid, pose: svgpathtools.Path, *,
		inverted: bool = False) -> str:
	"""Apply the shared chromosome surfaces and chevrons to the current pose."""
	palette = PALETTE if not inverted else {**PALETTE, ('chromatid', 'interval'): '#9DD2FF'}
	first = (REPEAT - REPEAT_HALF_WIDTH)*LENGTH
	last = (REPEAT + REPEAT_HALF_WIDTH)*LENGTH
	repeat_fill = palette['chromatid', 'repeat']
	treads = (renderer.DirectionalTexture(first, last, repeat_fill),
		renderer.DirectionalTexture(LENGTH - first, LENGTH - last, repeat_fill))
	return renderer.render_path(name, model, pose.d(), width=BODY_WIDTH, palette=palette,
		gene_palette=LOCUS_PALETTE, directional_textures=treads).fragment


#============================================
def stage_label(y: int, text: str) -> str:
	return drawing.text(LEFT, y, text, size=36, color=INK, anchor='start')


#============================================
def flat_row(name: str, model: topology.Chromatid, y: int, *, inverted: bool = False) -> str:
	pose = svgpathtools.Path(svgpathtools.Line(complex(LEFT, y), complex(RIGHT, y)))
	return chromatid(name, model, pose, inverted=inverted)


#============================================
def exchange_marker(pose: svgpathtools.Path, radius: float = 14) -> str:
	"""Point to the exchange between the aligned arrows without hiding them."""
	left, _ = repeat_position(pose, REPEAT)
	right, _ = repeat_position(pose, 1 - REPEAT)
	p = (left + right)/2
	line = drawing.line
	return (f'<circle cx="{p.real:.3f}" cy="{p.imag:.3f}" r="{radius}" '
		f'fill="#FFFFFF" stroke="{EXCHANGE}" stroke-width="3"/>'
		+ line(p.real-5, p.imag-5, p.real+5, p.imag+5, color=EXCHANGE, width=3)
		+ line(p.real+5, p.imag-5, p.real-5, p.imag+5, color=EXCHANGE, width=3))


#============================================
def turn_loop(artwork: str, pivot: complex, angle: float) -> str:
	"""Turn the loop around the paired repeats while the flanking arms stay fixed."""
	x_scale = max(.025, abs(math.cos(angle)))
	slant = -.40*math.sin(angle)
	offset = pivot.real*(1 - x_scale) - pivot.imag*slant
	# Project the upper loop. The gold neck stays anchored to the flanks.
	return (f'<defs><g id="turn-chromatid">{artwork}</g><clipPath id="turn-loop">'
		f'<rect width="{WIDTH}" height="{pivot.imag:.3f}"/></clipPath>'
		f'<clipPath id="turn-flanks"><rect y="{pivot.imag:.3f}" width="{WIDTH}" '
		f'height="{HEIGHT}"/></clipPath></defs>'
		'<use href="#turn-chromatid" clip-path="url(#turn-flanks)"/>'
		f'<g transform="matrix({x_scale:.5f} 0 {slant:.5f} 1 {offset:.5f} 0)">'
		'<use href="#turn-chromatid" clip-path="url(#turn-loop)"/></g>')


#============================================
def poster() -> str:
	"""Make a static summary of the starting, exchange, and inverted structures."""
	before, after = models()
	top = stage_label(47, 'Before: inverted repeats flank the segment') + flat_row('before', before, 104)
	bottom = stage_label(489, 'After: the segment is reversed') + flat_row('after', after, 552, inverted=True)
	folded = folding_pose(1)
	fold = chromatid('folded', before, folded)
	exchange = stage_label(227, 'Exchange within the repeats')
	return f'{top}{exchange}<g transform="translate(0 105)">{fold + exchange_marker(folded)}</g>{bottom}'


#============================================
def frames() -> collections.abc.Iterator[tuple[str, int]]:
	"""Fold, turn through the exchange, then open the loop with the new order."""
	before, after = models()
	open_poses = [folding_pose(t*t*(3 - 2*t)) for t in (index/27 for index in range(27))]
	for index, pose in enumerate(open_poses):
		yield chromatid('folding', before, pose), 960 if index == 0 else 60
	folded = folding_pose(1)
	fold = chromatid('folded', before, folded)
	exchanged = chromatid('exchanged', after, folded, inverted=True)
	repeat_left, _ = repeat_position(folded, REPEAT)
	repeat_right, _ = repeat_position(folded, 1 - REPEAT)
	pivot = (repeat_left + repeat_right)/2
	turn_steps = 30
	yield fold, 60
	for step in range(1, turn_steps):
		progress = step/turn_steps
		angle = math.pi*progress*progress*(3 - 2*progress)
		# At edge-on the projected alleles cross over and the reverse order comes into view.
		artwork = fold if progress < .5 else exchanged
		yield turn_loop(artwork, pivot, angle), 60
	yield exchanged, 60
	for index, pose in reversed(list(enumerate(open_poses))):
		yield chromatid('opening', after, pose, inverted=True), 2100 if index == 0 else 60


#============================================
def generate(output: pathlib.Path) -> None:
	"""Write the edited overview and both copies of the animation."""
	output.mkdir(parents=True, exist_ok=True)
	drawing.write_svg(output / f'{NAME}.drawn.svg', WIDTH, 610, TITLE, DESCRIPTION, poster())
	svg_tools.animation.write_motion(output / NAME, frames(), width=WIDTH, height=HEIGHT)


#============================================
def main() -> None:
	"""Parse the output directory and generate the inversion artwork."""
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('-o', '--output-dir', type=pathlib.Path, required=True)
	generate(parser.parse_args().output_dir)


if __name__ == '__main__':
	main()

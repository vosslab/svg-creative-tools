#!/usr/bin/env python3
"""Render the Robertsonian-fusion review animation as an animated WebP."""

import collections.abc
import math
import pathlib

import svg_tools.chromosomes.renderer
import svg_tools.chromosomes.topology
import svg_tools.drawing as drawing
import svg_tools.palette
import svg_tools.parts

from illustrations.genetics.chromosome_review import animation_layout


STEM = 'c66_robertsonian_fusion'
TURN_STEPS = 13
ALIGN_STEPS = 10
PRODUCT_STEPS = 11
FADE_STEPS = 12
FUSION_FRAME = 3 + TURN_STEPS + ALIGN_STEPS + PRODUCT_STEPS
Frame = animation_layout.Frame


#============================================
def frames() -> collections.abc.Iterator[Frame]:
	"""Join two acrocentric long arms and show the usually lost short-arm product."""
	blue_cut, red_cut = 10/110, 5.6/51.6
	blue = svg_tools.chromosomes.topology.chromosome('A', length=110, centromere=blue_cut)
	red = svg_tools.chromosomes.topology.chromosome('B', length=51.6, centromere=red_cut)
	palette = {('A', 'body'): svg_tools.palette.shade('sky_blue', 'dark'),
		('B', 'body'): svg_tools.palette.shade('red', 'dark')}
	blue_short, blue_long = svg_tools.chromosomes.topology.split(blue, blue_cut)
	red_short, red_long = svg_tools.chromosomes.topology.split(red, red_cut)
	fused = svg_tools.chromosomes.topology.join(svg_tools.chromosomes.topology.reverse(blue_long), red_long)
	fused = svg_tools.chromosomes.topology.with_centromere_activity(fused, 'B.cen', active=False)
	short_product = svg_tools.chromosomes.topology.join(red_short,
		svg_tools.chromosomes.topology.reverse(blue_short))
	svg_tools.chromosomes.topology.validate_conservation((blue, red), (fused, short_product))
	if tuple(site.active for site in svg_tools.chromosomes.topology.project_centromeres(fused)) != (True, False):
		raise ValueError('C66 must retain two centromere sites with just one active')

	join_x, blue_y, red_y = 656, 244, 375
	blue_aligned, red_aligned, short_y = 286, 334, 468
	scale, width = 5, 31

	def rod(name: str, model: svg_tools.chromosomes.topology.Chromatid) -> svg_tools.parts.SvgPart:
		return svg_tools.chromosomes.renderer.render(name, model, points=((0, 0), (1, 0)),
			width=width, scale=scale, palette=palette)

	def pinned(part: svg_tools.parts.SvgPart, y: float, offset: float, angle: float = 0) -> str:
		"""Position the rod by its centromere or join."""
		radians = math.radians(angle)
		x = join_x - offset*math.cos(radians)
		start_y = y - offset*math.sin(radians)
		return svg_tools.parts.transform(part, x=x, y=start_y, rotation=angle).fragment

	blue_input = rod('blue-parent', svg_tools.chromosomes.topology.reverse(blue))
	red_input = rod('red-parent', svg_tools.chromosomes.topology.reverse(red))
	blue_offset, red_offset = blue_long.length*scale, red_long.length*scale

	def parents(top: float, bottom: float, red_angle: float) -> str:
		return pinned(blue_input, top, blue_offset) + pinned(red_input, bottom, red_offset, red_angle)

	yield animation_layout.stage('Start with two acrocentric chromosomes', parents(blue_y, red_y, 0)), 900
	for amount in animation_layout.steps(TURN_STEPS):
		scene = parents(blue_y, red_y, -180*amount)
		yield animation_layout.stage('Bring the centromere regions into alignment', scene), animation_layout.STEP_MS
	for amount in animation_layout.steps(ALIGN_STEPS):
		top = blue_y + (blue_aligned-blue_y)*amount
		bottom = red_y + (red_aligned-red_y)*amount
		scene = parents(top, bottom, -180)
		yield animation_layout.stage('Bring the centromere regions into alignment', scene), animation_layout.STEP_MS
	aligned = parents(blue_aligned, red_aligned, -180)
	yield animation_layout.stage('Both chromosomes are still intact', aligned), 600

	middle = (blue_aligned + red_aligned)/2
	marks = ''.join(drawing.line(join_x-13, middle-11*side, join_x+13, middle+11*side,
		color='#996000', width=4) for side in (-1, 1))
	yield animation_layout.stage('Exchange near the centromeres', aligned + marks), 560

	main_part, small_part = rod('fused', fused), rod('short-product', short_product)
	short_offset = red_short.length*scale
	delta = red_aligned - blue_aligned
	long_angle = math.degrees(math.asin(delta/(fused.length*scale)))
	short_angle = math.degrees(math.asin(-delta/(short_product.length*scale)))
	long_join = blue_aligned + delta*blue_offset/(fused.length*scale)
	short_join = red_aligned - delta*short_offset/(short_product.length*scale)
	# The joined products emerge together. Their first diagonals connect the original arm lanes.
	for amount in animation_layout.steps(PRODUCT_STEPS):
		main = pinned(main_part, long_join + (blue_y-long_join)*amount, blue_offset, long_angle*(1-amount))
		small = pinned(small_part, short_join + (short_y-short_join)*amount, short_offset, short_angle*(1-amount))
		yield animation_layout.stage('The exchange makes both products', main + small), animation_layout.STEP_MS

	main = pinned(main_part, blue_y, blue_offset)
	main += (animation_layout.label(join_x, blue_y-66, 'One active centromere', 27)
		+ drawing.line(join_x, blue_y-53, join_x, blue_y-24, color='#996000', width=4))
	small = pinned(small_part, short_y, short_offset)
	small += animation_layout.label(join_x, short_y+57, 'Short-arm product', 27)
	yield animation_layout.stage('Long arms join together, and short arms join together', main + small), 1350
	for amount in animation_layout.steps(FADE_STEPS):
		scene = main + f'<g opacity="{1-amount}">{small}</g>'
		yield animation_layout.stage('The short-arm product is usually lost', scene), animation_layout.STEP_MS
	yield animation_layout.stage('The fused chromosome remains', main), 2000


#============================================
def generate(output: pathlib.Path, *, preview: bool = False) -> pathlib.Path:
	"""Write the C66 animation or a preview whose middle panel shows both products."""
	return animation_layout.generate_clip(output, STEM, frames(), event_index=FUSION_FRAME,
		preview=preview)


#============================================
def main() -> None:
	"""Run this recipe from the command line."""
	animation_layout.run_cli(__doc__, generate)


if __name__ == '__main__':
	main()

#!/usr/bin/env python3
"""Place and group repeated chromosome parts; run from the repository root."""

import pathlib

import svg_tools.chromosomes.renderer
import svg_tools.drawing
import svg_tools.parts


#============================================
def main() -> None:
	segment = svg_tools.chromosomes.renderer.Segment('A', '#A8DADC', 80)
	model = svg_tools.chromosomes.renderer.Chromosome((segment, segment),
		(svg_tools.chromosomes.renderer.Centromere(1),))
	part = svg_tools.chromosomes.renderer.chromosome_part('chrom', model,
		thickness=30, orientation='vertical', labels=False)
	parts = [svg_tools.parts.transform(part, x=30), svg_tools.parts.transform(part, rotation=15)]
	parts = svg_tools.parts.align(parts, 'top', 5)
	parts = svg_tools.parts.distribute(parts, 'x', 30)
	combined = svg_tools.parts.group({'first': parts[0], 'second': parts[1]})
	output = pathlib.Path('_temp/placement.svg')
	output.parent.mkdir(exist_ok=True)
	svg_tools.drawing.write_svg(output, 205, 215, 'Chromosome placement',
		'Two matching teal chromosomes with pale centromeres, top-aligned side by side. '
		'One is upright and one is tilted.',
		combined.fragment)
	print(output)


if __name__ == '__main__':
	main()

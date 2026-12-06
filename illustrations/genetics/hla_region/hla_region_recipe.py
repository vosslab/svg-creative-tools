#!/usr/bin/env python3
"""Regenerate source-preserving shared-family chromosome figures.

Source facts are retained below; source illustrations are schematic, not measurements.
Nonchromosome labels, connectors, background and figure dimensions remain source-authored.
"""
import argparse
import pathlib
import lxml.etree
import svg_tools._xml
import svg_tools.chromosomes.renderer
import svg_tools.parts
import svg_tools.drawing

SOURCE_ARTWORK = pathlib.Path(__file__).parent / 'source_artwork'

FIGURES = [
	{
		'path': 'hla_region.drawn.svg',
		'template': 'hla_region.svg.in',
		'source': (
			'Source long arm left, centromere x752.5, short arm right. HLA interval x850-895; ClassII DP DQ DR then '
			'ClassI B C A. Preserve lower molecular track.'
		),
	},
]


def build(root: lxml.etree._Element, item: dict) -> None:
	# Source arm split and HLA interval positions are schematic, not genomic coordinates.
	start, end, centromere = 100.0, 1090.0, 752.5
	thickness = 75.0
	cap, collar = thickness*.61*.5, thickness*.61*.48
	boundaries = (start+cap, centromere-collar/2, centromere+collar/2, 850, 895, end-cap)
	model = svg_tools.chromosomes.renderer.Chromosome(
		tuple(
			svg_tools.chromosomes.renderer.Segment('', color, length)
			for color, length in (
				('#B6D8C8', boundaries[1] - boundaries[0]),
				('#B6D8C8', boundaries[3] - boundaries[2]),
				('#D95358', boundaries[4] - boundaries[3]),
				('#B6D8C8', boundaries[5] - boundaries[4]),
			)
		),
		(svg_tools.chromosomes.renderer.Centromere(1),),
	)
	part = svg_tools.chromosomes.renderer.chromosome_part('hla-chromosome-6', model, length=end-start,
		thickness=thickness, texture=False, labels=False)
	part = svg_tools.parts.transform(part, start, 85)
	next(e for e in root.iter() if e.get('data-slot')=='chromosome-6').append(svg_tools._xml.parse(part.fragment))


def main(output_dir: pathlib.Path) -> None:
	for item in FIGURES:
		root = svg_tools._xml.read(SOURCE_ARTWORK / item['template'])
		build(root, item)
		for element in root.iter():
			if not element.tag.startswith('{'):
				element.tag = '{http://www.w3.org/2000/svg}' + element.tag

		path = output_dir / item['path']
		path.parent.mkdir(parents=True, exist_ok=True)
		path.write_text(lxml.etree.tostring(svg_tools.drawing.svg_root(root), encoding='unicode'), encoding='utf-8')


if __name__ == '__main__':
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('--output-dir', type=pathlib.Path, required=True)
	main(parser.parse_args().output_dir)

#!/usr/bin/env python3
"""Rebuild unlinked PD and NPD chromatids from explicit centerline models."""

# Standard Library
import json
import argparse
import pathlib

# local repo modules
import lxml.etree
import svg_tools._xml
import svg_tools.chromosomes.renderer
import svg_tools.drawing

BASE = pathlib.Path(__file__).resolve().parent
DATA = BASE / 'history'
NS = 'http://www.w3.org/2000/svg'


def main(output_dir: pathlib.Path) -> None:
	"""Render each template slot with the shared chromosome body tool."""

	root = svg_tools._xml.read(DATA / 'unlinked_pd_npd.svg')
	models = json.loads((DATA / 'unlinked_pd_npd_models.json').read_text())
	for model in models:
		group = root.find(".//{%s}g[@id='%s']" % (NS, model['id']))
		chromosome = svg_tools.chromosomes.renderer.Chromosome((
			svg_tools.chromosomes.renderer.Segment(model['id'], model['color']),
		))
		part = svg_tools.chromosomes.renderer.chromosome_path_part(
			model['id'] + '-body', chromosome, model['path'], thickness=28, labels=False,
		)
		group.set('data-chromatid', 'true')
		group.append(svg_tools._xml.parse(part.fragment))
	output_dir.mkdir(parents=True, exist_ok=True)
	lxml.etree.ElementTree(svg_tools.drawing.svg_root(root)).write(
		output_dir / 'unlinked_pd_npd.drawn.svg', encoding='utf-8', xml_declaration=True,
	)


if __name__ == '__main__':
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('--output-dir', type=pathlib.Path, required=True)
	main(parser.parse_args().output_dir)

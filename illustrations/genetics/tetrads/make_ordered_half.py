#!/usr/bin/env python3
"""Rebuild the ordered-half crossover figure from its layout model."""
import json
import argparse
import pathlib

import lxml.etree
import svg_tools._xml
import svg_tools.chromosomes.renderer
import svg_tools.drawing


BASE = pathlib.Path(__file__).resolve().parent
ASSETS = BASE / 'ordered'
NS = 'http://www.w3.org/2000/svg'
TAG = '{' + NS + '}'



#============================================
def build_body(model: dict) -> lxml.etree._Element:
	"""Build one ordered chromatid with the shared straight-rod renderer.

	Args:
		model: Explicit color, size, and placement for one product.

	Returns:
		SVG group positioned at the source location.
	"""
	chromosome = svg_tools.chromosomes.renderer.Chromosome((
		svg_tools.chromosomes.renderer.Segment('', model['color'], model['length']),
	))
	layout = svg_tools.chromosomes.renderer.render_chromosome_layout(
		model['id'], chromosome, length=model['length'], thickness=model['thickness'],
		texture=False, labels=False,
	)
	wrapper = '<g xmlns="' + NS + '">' + layout.svg + '</g>'
	element = list(svg_tools._xml.parse(wrapper))[0]
	return element


#============================================
def main(output_dir: pathlib.Path) -> None:
	"""Render all modeled chromosome bodies into the durable figure template."""
	root = svg_tools._xml.read(ASSETS / 'ordered_half.svg')
	models = json.loads((ASSETS / 'ordered_half_models.json').read_text())
	by_id = {model['id']: model for model in models}
	for parent in list(root.iter()):
		for node in list(parent):
			body_id = node.get('data-chromosome-slot')
			if body_id:
				index = list(parent).index(node)
				parent.remove(node)
				parent.insert(index, build_body(by_id[body_id]))
	output_dir.mkdir(parents=True, exist_ok=True)
	lxml.etree.ElementTree(svg_tools.drawing.svg_root(root)).write(
		output_dir / 'ordered_half.svg', encoding='utf-8', xml_declaration=True)


if __name__ == '__main__':
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('--output-dir', type=pathlib.Path, required=True)
	main(parser.parse_args().output_dir)

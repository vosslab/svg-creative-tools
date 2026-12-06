#!/usr/bin/env python3
"""Rebuild the Morgan offspring composition using source chromosome colors."""
# Standard Library
import argparse
import json
import pathlib
# local repo modules
import lxml.etree
import svg_tools._xml
import svg_tools.chromosomes.renderer
import svg_tools.drawing


#============================================

def main(output_dir: pathlib.Path) -> None:
	"""Regenerate the source compositions."""
	here = pathlib.Path(__file__).resolve().parent
	source = json.loads((here / 'recombinant_sources.json').read_text())
	root = svg_tools._xml.read(here / source['artwork'])
	for parent in list(root.iter()):
		for child in list(parent):
			if 'data-shared-part' not in child.attrib:
				continue
			index = int(child.get('data-shared-part'))
			colors = source['parts'][index]
			if len(colors) == 1:
				regions = (
					svg_tools.chromosomes.renderer.Segment('', colors[0], 86),
					svg_tools.chromosomes.renderer.Segment('', colors[0], 86),
				)
			else:
				regions = (
					svg_tools.chromosomes.renderer.Segment('', colors[0], 86),
					svg_tools.chromosomes.renderer.Segment('', colors[0], 50.22),
					svg_tools.chromosomes.renderer.Segment('', colors[1], 35.78),
				)
			model = svg_tools.chromosomes.renderer.Chromosome(
				regions, centromeres=(svg_tools.chromosomes.renderer.Centromere(1),))
			part = svg_tools.chromosomes.renderer.chromosome_path_part(
				f'chromosome-{index}', model, 'M-86 0 H86', thickness=12, labels=False)
			parent.insert(list(parent).index(child), svg_tools._xml.parse(part.fragment))
			parent.remove(child)
	output = output_dir / 'morgan_recombinant_offspring.drawn.svg'
	output.parent.mkdir(parents=True, exist_ok=True)
	output.write_bytes(lxml.etree.tostring(svg_tools.drawing.svg_root(root), encoding='utf-8', xml_declaration=True))


if __name__ == '__main__':
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('--output-dir', type=pathlib.Path, required=True)
	main(parser.parse_args().output_dir)

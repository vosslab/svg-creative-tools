#!/usr/bin/env python3
"""Rebuild independent-assortment panels with shared chromosome parts."""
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
	sources = json.loads((here / 'assortment_sources.json').read_text())
	for name, source in sources.items():
		root = svg_tools._xml.read(here / source['artwork'])
		for parent in list(root.iter()):
			for child in list(parent):
				if 'data-shared-part' not in child.attrib:
					continue
				index = int(child.get('data-shared-part'))
				item = source['parts'][index]
				segments = (
					svg_tools.chromosomes.renderer.Segment(
						'', item['color'], item['center'] - item['top']),
					svg_tools.chromosomes.renderer.Segment(
						'', item['color'], item['bottom'] - item['center']),
				)
				model = svg_tools.chromosomes.renderer.Chromosome(
					segments, centromeres=(svg_tools.chromosomes.renderer.Centromere(1),))
				width = 7
				part = svg_tools.chromosomes.renderer.chromosome_part(f'chromosome-{index}', model,
					length=item['bottom']-item['top'], thickness=width,
					orientation='vertical', sisters=item['paired'], texture=False, labels=False)
				x = item['x'] - width * (1.1 if item['paired'] else .5)
				group = lxml.etree.Element(
					'g', {'transform': f"translate({x} {item['top']})"})
				group.append(svg_tools._xml.parse(part.fragment))
				parent.insert(list(parent).index(child), group)
				parent.remove(child)
		output = output_dir / name
		output.parent.mkdir(parents=True, exist_ok=True)
		output.write_bytes(lxml.etree.tostring(svg_tools.drawing.svg_root(root), encoding='utf-8', xml_declaration=True))


if __name__ == '__main__':
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('--output-dir', type=pathlib.Path, required=True)
	main(parser.parse_args().output_dir)

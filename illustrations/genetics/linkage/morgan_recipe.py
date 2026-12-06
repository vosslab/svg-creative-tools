#!/usr/bin/env python3
"""Rebuild Morgan rod panels using shared chromosome parts."""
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
	for name, source in json.loads((here / 'morgan_sources.json').read_text()).items():
		root = svg_tools._xml.read(here / source['artwork'])
		for parent in list(root.iter()):
			for child in list(parent):
				if 'data-shared-part' not in child.attrib:
					continue
				index = int(child.get('data-shared-part'))
				item = source['parts'][index]
				segments = tuple(
					svg_tools.chromosomes.renderer.Segment('', color, length)
					for color, length in zip(item['colors'], item['lengths'])
				)
				model = svg_tools.chromosomes.renderer.Chromosome(segments)
				part = svg_tools.chromosomes.renderer.chromosome_path_part(
					f'chromosome-{index}', model, item['path'],
					thickness=item['width'], labels=False)
				parent.insert(list(parent).index(child), svg_tools._xml.parse(part.fragment))
				parent.remove(child)
		output = output_dir / name
		output.parent.mkdir(parents=True, exist_ok=True)
		output.write_bytes(lxml.etree.tostring(svg_tools.drawing.svg_root(root), encoding='utf-8', xml_declaration=True))


if __name__ == '__main__':
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('--output-dir', type=pathlib.Path, required=True)
	main(parser.parse_args().output_dir)

#!/usr/bin/env python3
"""Rebuild the eight-cell double crossover composition."""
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
	source=json.loads((here/'double_sources.json').read_text())
	root=svg_tools._xml.read(here / source['artwork'])
	for parent in list(root.iter()):
		for child in list(parent):
			if 'data-shared-part' not in child.attrib:
				continue
			i=int(child.get('data-shared-part'))
			item=source['parts'][i]
			segments = tuple(
				svg_tools.chromosomes.renderer.Segment('', color, length)
				for color, length in item['regions']
			)
			centromeres = (
				() if item['center'] is None
				else (svg_tools.chromosomes.renderer.Centromere(item['center']),)
			)
			model = svg_tools.chromosomes.renderer.Chromosome(
				segments, centromeres=centromeres)
			part = svg_tools.chromosomes.renderer.chromosome_path_part(
				f'chromatid-{i}', model, item['path'], thickness=9.5, labels=False
			)
			parent.insert(list(parent).index(child),svg_tools._xml.parse(part.fragment))
			parent.remove(child)
	out = output_dir / 'double_crossover_meiosis.drawn.svg'
	out.parent.mkdir(parents=True, exist_ok=True)
	out.write_bytes(lxml.etree.tostring(svg_tools.drawing.svg_root(root),encoding='utf-8',xml_declaration=True))


if __name__ == '__main__':
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('--output-dir', type=pathlib.Path, required=True)
	main(parser.parse_args().output_dir)

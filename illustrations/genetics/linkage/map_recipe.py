#!/usr/bin/env python3
"""Rebuild the map-unit meioses and their source chromosome paths."""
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
	source=json.loads((here/'map_sources.json').read_text())
	root=svg_tools._xml.read(here / source['artwork'])
	for parent in list(root.iter()):
		for child in list(parent):
			if child.get('data-source-centromere') == 'true':
				x,y=float(child.get('cx')),float(child.get('cy'))
				segments = (
					svg_tools.chromosomes.renderer.Segment('', '#777777', 10),
					svg_tools.chromosomes.renderer.Segment('', '#777777', 10),
				)
				model = svg_tools.chromosomes.renderer.Chromosome(
					segments, centromeres=(svg_tools.chromosomes.renderer.Centromere(1),))
				part = svg_tools.chromosomes.renderer.chromosome_path_part(
					f'marker-{parent.get("id")}-{int(y)}', model,
					f'M{x-10} {y} H{x+10}', thickness=12, labels=False)
				marker = next(node for node in svg_tools._xml.parse(part.fragment)
					if '-centromere-' in node.get('id', ''))
				parent.insert(list(parent).index(child),marker)
				parent.remove(child)
				continue
			if 'data-shared-part' not in child.attrib:
				continue
			i=int(child.get('data-shared-part'))
			item=source['parts'][i]
			segments = tuple(
				svg_tools.chromosomes.renderer.Segment('', color, length)
				for color, length in item['regions']
			)
			model = svg_tools.chromosomes.renderer.Chromosome(segments)
			part = svg_tools.chromosomes.renderer.chromosome_path_part(
				f'chromatid-{i}', model, item['path'], thickness=12, labels=False)
			parent.insert(list(parent).index(child),svg_tools._xml.parse(part.fragment))
			parent.remove(child)
	out = output_dir / 'one_map_unit.drawn.svg'
	out.parent.mkdir(parents=True, exist_ok=True)
	out.write_bytes(lxml.etree.tostring(svg_tools.drawing.svg_root(root),encoding='utf-8',xml_declaration=True))


if __name__ == '__main__':
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('--output-dir', type=pathlib.Path, required=True)
	main(parser.parse_args().output_dir)

#!/usr/bin/env python3
"""Rebuild the two-chiasmata composition from source paths and shared parts."""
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
	source = json.loads((here / 'chiasmata_sources.json').read_text())
	root = svg_tools._xml.read(here / source['artwork'])
	markers = {}
	for parent in list(root.iter()):
		for child in list(parent):
			if 'data-shared-part' not in child.attrib:
				continue
			index = int(child.get('data-shared-part'))
			item = source['parts'][index]
			segments = (
				svg_tools.chromosomes.renderer.Segment('', item['color'], item['before']),
				svg_tools.chromosomes.renderer.Segment('', item['color'], item['after']),
			)
			centromeres = (svg_tools.chromosomes.renderer.Centromere(1),) if item['marker'] else ()
			model = svg_tools.chromosomes.renderer.Chromosome(segments, centromeres=centromeres)
			part = svg_tools.chromosomes.renderer.chromosome_path_part(
				f'chromatid-{index}', model, item['path'], thickness=23, labels=False)
			fragment = svg_tools._xml.parse(part.fragment)
			for node in list(fragment):
				if '-centromere-' in node.get('id', ''):
					if index in (0, 1):
						markers[index] = node
					fragment.remove(node)
			parent.insert(list(parent).index(child), fragment)
			parent.remove(child)
	for node in root.iter():
		if node.get('id') == 'teal-centromere':
			node.append(markers[0])
		if node.get('id') == 'blue-centromere':
			node.append(markers[1])
	output = output_dir / 'two_chiasmata.drawn.svg'
	output.parent.mkdir(parents=True, exist_ok=True)
	output.write_bytes(lxml.etree.tostring(svg_tools.drawing.svg_root(root), encoding='utf-8', xml_declaration=True))


if __name__ == '__main__':
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('--output-dir', type=pathlib.Path, required=True)
	main(parser.parse_args().output_dir)

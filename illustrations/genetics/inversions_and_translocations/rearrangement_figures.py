#!/usr/bin/env python3
"""Render inversions and translocations with shared chromosome geometry."""

import argparse
import base64
import json
import math
import pathlib
import shutil

import svgpathtools
import lxml.etree
import svg_tools._xml
import svg_tools.chromosomes
import svg_tools.chromosome_surface
import svg_tools.drawing
import svg_tools.parts


INK = '#263B43'
BLUE = '#2186AD'
ORANGE = '#D77536'
CENTROMERE = '#D8C8EE'
EXCHANGE = '#A13D5A'


#============================================
def label(x: int, y: int, text: str, size: int = 26) -> str:
	"""Return a centered editable label."""
	return svg_tools.drawing.text(x, y, text, size=size, color=INK)


#============================================
def marker(x: int, y: int, text: str, color: str) -> str:
	"""Draw one locus marker on a chromatid."""
	return (f'<circle cx="{x}" cy="{y}" r="17" fill="white" stroke="{color}" '
		f'stroke-width="3"/>' + label(x, y + 9, text, 21))


#============================================
def write_original_exercise(path: pathlib.Path) -> None:
	"""Draw an original crossover exercise with its answer space separated."""
	rows = ((150, BLUE, 'standard homolog', ('A', 'B', 'C', 'D', 'E')),
		(265, ORANGE, 'inverted homolog', ('A', 'D', 'C', 'B', 'E')))
	positions = (210, 350, 500, 650, 790)
	body = label(500, 44, 'Inversion crossover exercise', 34)
	body += label(500, 78, 'Trace one exchange within the inverted interval.', 23)
	for y, color, title, loci in rows:
		body += svg_tools.drawing.text(78, y + 8, title, size=23, color=INK, anchor='start')
		body += (f'<path d="M 175 {y} H 825" fill="none" stroke="{color}" '
			'stroke-width="28" stroke-linecap="round"/>')
		for x, locus in zip(positions, loci, strict=True):
			body += marker(x, y, locus, color)
		body += (f'<rect x="{positions[1]-21}" y="{y-21}" width="42" height="42" rx="5" '
			f'fill="{CENTROMERE}" stroke="{INK}" stroke-width="3"/>')
		body += label(positions[1], y + 9, 'C', 18)
	body += (f'<path d="M 425 128 l 34 34 M 459 128 l -34 34" stroke="{EXCHANGE}" '
		'stroke-width="5" stroke-linecap="round"/>')
	body += label(442, 118, 'exchange', 21)
	body += '<rect x="105" y="342" width="790" height="132" rx="14" fill="#EEF5F7"/>'
	body += label(500, 382, 'Record recombinant products', 27)
	body += svg_tools.drawing.text(160, 430, 'centromeres:', size=24, color=INK, anchor='start')
	body += svg_tools.drawing.text(500, 430, 'duplicated / deleted regions:', size=24, color=INK)
	svg_tools.drawing.write_svg(
		path, 1000, 500, 'Inversion crossover exercise',
		'Two homologous chromatids have opposite gene order in the inverted interval. '
		'The lower panel leaves room to record the products of one exchange.', body)


#============================================
def integrate_loci(root: lxml.etree._Element, source: dict) -> None:
	"""Replace exercise cards with small regions swept inside their fixed rods."""
	cards = []
	for parent in list(root.iter()):
		children = list(parent)
		for index, card in enumerate(children[:-1]):
			label = children[index+1]
			if (card.tag.endswith('rect') and label.tag.endswith('text')
				and card.get('width') == '34' and card.get('height') == '36'
				and card.get('fill') == 'white'):
				cards.append((parent, card, label))
	if len(cards) != 20:
		raise ValueError(f'Expected 20 fixed inversion loci, found {len(cards)}')
	for number, (parent, card, label) in enumerate(cards):
		part_number = number // 5
		data = source['parts'][part_number]
		path = svgpathtools.parse_path(data['path'])
		surface = svg_tools.chromosome_surface.Surface(path, data['thickness'])
		center_x, center_y = float(card.get('x'))+17, float(card.get('y'))+18
		# These four rods are straight, but retaining the centerline calculation keeps
		# the locus construction identical to curved chromatids.
		center = svg_tools.chromosome_surface.nearest_distance(surface.path, complex(center_x, center_y))
		parent.remove(card)
		parent.remove(label)
		gene = svg_tools.chromosomes.Segment(label.text or '', '#F3D788', 24)
		part = svg_tools.chromosomes.gene_locus_part(
			f'inversion-double-crossover-gene-{number}', surface, center, gene, cut_ends=data['cut_ends'])
		parent.append(svg_tools._xml.parse(part.fragment))


#============================================
def generate(source_path: pathlib.Path, output_root: pathlib.Path) -> None:
	"""Keep authored text/composition and replace source-data chromosome placeholders."""
	sources = json.loads(source_path.read_text())
	image_name = 'inversion_exercise_source.webp'
	image_uri = 'data:image/webp;base64,' + base64.b64encode(
		(source_path.parent / 'source_artwork' / image_name).read_bytes()).decode('ascii')
	for relative, source in sources.items():
		if relative.endswith('inversion_problem_829_exercise.svg'):
			path = output_root / relative
			path.parent.mkdir(parents=True, exist_ok=True)
			write_original_exercise(path)
			artwork = source_path.parent.parent / 'artwork'
			artwork.mkdir(parents=True, exist_ok=True)
			shutil.copyfile(path, artwork / 'inversion_exercise.drawn.svg')
			continue
		artwork = (source_path.parent / source['artwork']).read_text()
		root = svg_tools._xml.parse(artwork.replace('local-image:' + image_name, image_uri))
		if relative.endswith('inversion-double-crossover-problem.drawn.svg'):
			integrate_loci(root, source)
		position_effect_loci = ()
		if relative.endswith('position-effect-chromosomes.drawn.svg'):
			position_effect_loci = ((0, complex(192.5, 110)), (1, complex(667.5, 300)))
			for parent in list(root.iter()):
				children = list(parent)
				for card, label in zip(children, children[1:]):
					if (card.tag.endswith('rect') and label.tag.endswith('text')
						and card.get('fill') == '#812F46' and label.text == 'w+'):
						parent.remove(card)
						parent.remove(label)
		markers = {}
		for parent in list(root.iter()):
			for child in list(parent):
				if 'data-shared-part' not in child.attrib:
					continue
				index = int(child.attrib['data-shared-part'])
				data = source['parts'][index]
				thickness = 40 if position_effect_loci else data['thickness']
				centromeres = () if data['centromere_after'] is None else (
					svg_tools.chromosomes.Centromere(data['centromere_after']),)
				model = svg_tools.chromosomes.Chromosome(tuple(
					svg_tools.chromosomes.Segment(*segment) for segment in data['segments']),
					centromeres=centromeres)
				part = svg_tools.chromosomes.chromosome_path_part(f'migrated13bc-chromosome-{index}',
					model, data['path'], thickness=thickness,
					cut_ends=data['cut_ends'], labels=False)
				replacement = svg_tools._xml.parse(part.fragment)
				replacement.attrib['data-source-part'] = str(index)
				replacement.attrib['stroke'] = 'none'
				if 'centromere' in part.anchors:
					markers[index] = (replacement, part.anchors['centromere'], thickness)
				position = list(parent).index(child)
				parent.remove(child)
				parent.insert(position, replacement)
				for locus_index, source_center in position_effect_loci:
					if index != locus_index:
						continue
					surface = svg_tools.chromosome_surface.Surface(
						svgpathtools.parse_path(data['path']), thickness)
					center = svg_tools.chromosome_surface.nearest_distance(surface.path, source_center)
					gene = svg_tools.chromosomes.Segment('w+', '#812F46', 65)
					locus = svg_tools.chromosomes.gene_locus_part(
						f'migrated13bc-position-effect-gene-{index}', surface, center, gene,
						cut_ends=data['cut_ends'])
					replacement.append(svg_tools._xml.parse(locus.fragment))
		if relative.endswith('inversion-double-crossover-problem.drawn.svg'):
			for number, (first_index, second_index) in enumerate(((0, 1), (2, 3))):
				first, second = markers[first_index], markers[second_index]
				for item in (first[0], second[0]):
					for marker in list(item):
						if marker.get('data-layer') == 'centromere':
							item.remove(marker)
				x1, y1 = first[1]
				x2, y2 = second[1]
				thickness = first[2]
				belt = svg_tools.chromosomes.centromere_part(
					f'migrated13bc-sister-belt-{number}', thickness=thickness,
					across=math.hypot(x2-x1, y2-y1)+thickness*1.3)
				root.append(svg_tools._xml.parse(svg_tools.parts.transform(belt,
					x=(x1+x2)/2, y=(y1+y2)/2,
					rotation=math.degrees(math.atan2(y2-y1, x2-x1))-90).fragment))
		path = output_root / relative
		path.parent.mkdir(parents=True, exist_ok=True)
		svg_tools.drawing.remove_canvas_background(root)
		path.write_bytes(lxml.etree.tostring(svg_tools.drawing.svg_root(root), encoding='ascii', xml_declaration=True))


#============================================
def main(output_dir: pathlib.Path) -> None:
	here = pathlib.Path(__file__).resolve().parent
	generate(here / 'rearrangement_models.json', output_dir)


if __name__ == '__main__':
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('--output-dir', required=True, type=pathlib.Path)
	args = parser.parse_args()
	main(args.output_dir)

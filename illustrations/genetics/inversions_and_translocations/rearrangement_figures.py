#!/usr/bin/env python3
"""Render inversions and translocations with shared chromosome geometry."""

import argparse
import json
import math
import pathlib

import svgpathtools
import lxml.etree
import svg_tools._xml
import svg_tools.chromosomes
import svg_tools.chromosome_surface
import svg_tools.chromosome_topology as topology
import svg_tools.drawing
import svg_tools.parts
import svg_tools.text


INK = '#263B43'
BLUE = '#24578F'
ORANGE = '#A64A19'


#============================================
def label(x: int, y: int, text: str, size: int, *, bold: bool = False) -> str:
	"""Return an editable worksheet label."""
	return svg_tools.text.label(x, y, text, size=size, color=INK, bold=bold).fragment


#============================================
def write_inversion_testcross(path: pathlib.Path, *, exercise: bool) -> None:
	"""Draw the parent map, and add the testcross observations in the exercise."""
	left_x, length = 100, 840
	start, stop = .22, .78
	standard = topology.chromosome('standard', length=length, centromere=.18,
		genes=dict(zip('mnqrs', (.09, .31, .50, .69, .91), strict=True)))
	other = topology.homolog(standard, 'inverted',
		alleles={allele: allele.upper() for allele in 'mnqrs'})
	left, remainder = topology.split(other, start)
	middle, right = topology.split(remainder, (stop-start)/(1-start))
	inverted = topology.join(left, topology.reverse(middle), right)
	topology.validate_conservation((other,), (inverted,))

	title = 'Inversion testcross' if exercise else 'Marker order in an inversion heterozygote'
	body = label(520, 60, title, 38, bold=True)
	for y, heading, color, model in (
		(164, 'Standard homolog', BLUE, standard),
		(310, 'Inverted homolog', ORANGE, inverted),
	):
		body += label(520, y - 41, heading, 29, bold=True)
		source_id = model.spans[0].source.id
		body += svg_tools.chromosomes.render(
			source_id, model, points=((left_x, y), (left_x + length, y)), width=48,
			palette={(source_id, 'body'): color}, texture=False,
		).fragment
	start_x, stop_x = (left_x + length * fraction for fraction in (start, stop))
	body += (f'<path d="M {start_x} 356 v 17 H {stop_x} v -17" fill="none" '
		f'stroke="{INK}" stroke-width="3"/>')
	body += label(520, 408, 'Inverted interval', 28)
	description = ('The standard homolog carries m, n, q, r, s. The inversion reverses '
		'the order of R, Q, and N on the homolog with uppercase alleles.')
	height = 440
	if exercise:
		body += '<rect x="65" y="443" width="910" height="251" rx="16" fill="#EEF5F7"/>'
		body += label(520, 488, 'Cross to a tester homozygous for m n q r s.', 29, bold=True)
		body += label(520, 527, 'Gamete classes in M N Q R S marker-name order', 24)
		body += label(520, 564, 'Usual: MNQRS or mnqrs. Rare: MNqRS.', 27)
		body += label(520, 616, 'Which exchanges can account for the rare gamete?', 27)
		body += label(520, 658, 'Write its marker order. Is the chromosome inverted?', 27)
		description += (' The testcross reveals a rare gamete with the lowercase q allele '
			'and uppercase alleles at the other four loci.')
		height = 720
	svg_tools.drawing.write_svg(path, 1040, height, title, description, body)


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
	for relative, source in sources.items():
		if relative in {'inversion-problem-829.drawn.svg', 'inversion_problem_829_exercise.svg'}:
			path = output_root / relative
			path.parent.mkdir(parents=True, exist_ok=True)
			write_inversion_testcross(path, exercise=relative == 'inversion_problem_829_exercise.svg')
			continue
		artwork = (source_path.parent / source['artwork']).read_text()
		root = svg_tools._xml.parse(artwork)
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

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
CHROMATID_WIDTH = 52


#============================================
def label(x: int, y: int, text: str, size: int, *, bold: bool = False) -> str:
	"""Return an editable worksheet label."""
	return svg_tools.text.label(x, y, text, size=size, color=INK, bold=bold).fragment


#============================================
def paint_interval_tread(chromatid: lxml.etree._Element, start: tuple[float, float],
	end: tuple[float, float], color: str) -> None:
	"""Lay the directional texture under the shared sheen and locus bands."""
	dx, dy = end[0] - start[0], end[1] - start[1]
	angle = math.degrees(math.atan2(dy, dx))
	paint = chromatid.find('./g[@data-layer="body"]')
	sheen = paint.find('./g[@data-layer="sheen"]')
	tread = lxml.etree.Element('g', {'data-layer': 'directional-texture',
		'transform': f'translate({start[0]:.9g} {start[1]:.9g}) rotate({angle:g}) '
			f'translate(0 {-CHROMATID_WIDTH/2:g})'})
	# Replace the BPQ striations here while leaving the flanks and shared sheen intact.
	for fill in (color, 'url(#inversion-tread)'):
		lxml.etree.SubElement(tread, 'rect', {'width': f'{math.hypot(dx, dy):.9g}',
			'height': str(CHROMATID_WIDTH), 'fill': fill})
	paint.insert(paint.index(sheen), tread)


#============================================
def write_inversion_testcross(path: pathlib.Path, *, exercise: bool) -> None:
	"""Show the interval turning between standard and inverted marker orders."""
	left_x, length = 50, 840
	right_x = left_x + length
	center_x = left_x + length // 2
	start, stop = .22, .78
	start_x, stop_x = (left_x + length * fraction for fraction in (start, stop))
	standard_y, turn_y, inverted_y = 92, 273, 466
	# Pale fills from the shared palette identify loci across both homologs.
	loci = {'m': (.08, '#D1E3BF'), 'n': (.31, '#BFE3DC'), 'q': (.50, '#E3CCBF'),
		'r': (.69, '#E3BFD7'), 's': (.91, '#FFFFCC')}
	standard = topology.chromosome('standard', length=length, centromere=.16,
		genes={locus: position for locus, (position, _) in loci.items()},
		regions=((0, 'left'), (start, 'interval'), (stop, 'right')))
	other = topology.homolog(standard, 'inverted',
		alleles={locus: locus.upper() for locus in loci})
	left, remainder = topology.split(other, start)
	middle, right = topology.split(remainder, (stop - start) / (1 - start))
	inverted = topology.join(left, topology.reverse(middle), right)
	topology.validate_conservation((other,), (inverted,))

	# Show the same intact interval nearing the end of its turn, with its labels upright.
	tilt = math.radians(19)
	dx, dy = middle.length / 2 * math.cos(tilt), middle.length / 2 * math.sin(tilt)
	turn_start, turn_end = (center_x + dx, turn_y - dy), (center_x - dx, turn_y + dy)
	body = ('<defs><marker id="turn-arrow" markerWidth="9" markerHeight="9" refX="7.5" refY="4.5" '
		'orient="auto" markerUnits="userSpaceOnUse">'
		f'<path d="M 0 0 L 9 4.5 L 0 9 Z" fill="{INK}"/></marker>'
		f'<pattern id="inversion-tread" width="27" height="{CHROMATID_WIDTH}" patternUnits="userSpaceOnUse">'
		'<path d="M 1 0 H 6 L 22 26 6 52 H 1 L 17 26 Z" fill="#000000" fill-opacity=".14"/>'
		'<path d="M 6 0 H 9 L 25 26 9 52 H 6 L 22 26 Z" fill="#FFFFFF" fill-opacity=".15"/>'
		'</pattern></defs>')
	body += (f'<path d="M {start_x:g} 116 V 442 M {stop_x:g} 116 V 442" '
		'fill="none" stroke="#A8BDC8" stroke-width="2" stroke-dasharray="5 6"/>')
	base, reversed_fill = '#076DAD', '#3056BC'
	for name, model, first, last, interval_fill, tread in (
		('standard', standard, (left_x, standard_y), (right_x, standard_y), base,
			((start_x, standard_y), (stop_x, standard_y))),
		('turn-left', left, (left_x, turn_y), (start_x, turn_y), base, None),
		('turn-interval', middle, turn_start, turn_end, reversed_fill, (turn_start, turn_end)),
		('turn-right', right, (stop_x, turn_y), (right_x, turn_y), base, None),
		('inverted', inverted, (left_x, inverted_y), (right_x, inverted_y), reversed_fill,
			((stop_x, inverted_y), (start_x, inverted_y))),
	):
		source_id = model.spans[0].source.id
		region_palette = {(source_id, 'left'): base, (source_id, 'interval'): interval_fill,
			(source_id, 'right'): base}
		gene_palette = {(source_id, locus): color for locus, (_, color) in loci.items()}
		part = svg_tools.chromosomes.render_path(
			name, model, f'M {first[0]:.9g} {first[1]:.9g} L {last[0]:.9g} {last[1]:.9g}',
			width=CHROMATID_WIDTH, palette=region_palette, gene_palette=gene_palette,
		)
		chromatid = svg_tools._xml.parse(part.fragment)
		if tread is not None:
			paint_interval_tread(chromatid, *tread, interval_fill)
		body += lxml.etree.tostring(chromatid, encoding='unicode')
	body += (f'<path d="M 419 224 C 433 187 495 185 530 209" fill="none" stroke="{INK}" '
		'stroke-width="2.5" stroke-linecap="round" marker-end="url(#turn-arrow)"/>')
	for y, stage in ((39, 'Standard homolog'), (166, '180-degree turn'), (411, 'Inverted homolog')):
		body += label(center_x, y, stage, 30, bold=True)
	title = 'Inversion testcross' if exercise else 'Marker order in an inversion heterozygote'
	description = ('The standard homolog shows m, n, q, r, s. In the middle row, the other homolog has an interval '
		'turning end for end. The interval is tinted and its surface ridges point left in the inverted homolog, '
		'which reads M, R, Q, N, S. Matching loci keep the same colors. The centromere stays outside the interval.')
	svg_tools.drawing.write_svg(path, 940, 517, title, description, body)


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

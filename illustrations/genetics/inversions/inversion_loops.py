#!/usr/bin/env python3
"""Regenerate source-based inversion figures using shared chromosome geometry."""

import argparse
import json
import math
import pathlib

import svgpathtools
import lxml.etree
import svg_tools._xml
import svg_tools.chromosome_topology as topology
import svg_tools.chromosomes as chromosomes
import svg_tools.chromosome_surface
import svg_tools.drawing
import svg_tools.parts
import illustrations.genetics.inversions.inversion_alignments as alignments


HERE = pathlib.Path(__file__).resolve().parent
NS = 'http://www.w3.org/2000/svg'
LOOP_WIDTH = 34
LOCUS_COLORS = {'A': '#D1E3BF', 'B': '#BFE3DC', 'C': '#E3CCBF', 'D': '#FFFFCC'}



#============================================
def replace_markers(
	root: lxml.etree._Element, name: str,
) -> dict[str, tuple[lxml.etree._Element, lxml.etree._Element, float, float, float]]:
	"""Replace source centromere symbols at their recorded positions."""
	count = 0
	markers = {}
	for parent in list(root.iter()):
		for child in list(parent):
			ident = child.get('id', '')
			if child.tag.endswith('g') and 'centromere' in ident:
				first = next(iter(child))
				x, y = float(first.attrib['cx']), float(first.attrib['cy'])
				thickness, color = float(first.attrib['ry']) * 1.22, first.attrib['fill']
			elif child.tag.endswith('circle') and 'centromere' in ident:
				x, y = float(child.attrib['cx']), float(child.attrib['cy'])
				thickness, color = 32, '#8cafa1'
			elif child.get('data-marker-x') is not None:
				x, y = float(child.attrib['data-marker-x']), float(child.attrib['data-marker-y'])
				thickness, color = 49, child.attrib['fill']
			else:
				continue
			model = chromosomes.Chromosome((chromosomes.Segment('', color),
				chromosomes.Segment('', color)),
				centromeres=(chromosomes.Centromere(1),))
			part = chromosomes.chromosome_path_part(f'lect13b-{name}-marker-{count}', model,
				f'M {x-thickness/2} {y} L {x+thickness/2} {y}',
				thickness=thickness, cut_ends=True, labels=False)
			replacement = svg_tools._xml.parse(part.fragment)
			replacement.set('stroke', 'none')
			index = list(parent).index(child)
			parent.remove(child)
			parent.insert(index, replacement)
			markers[ident] = (parent, replacement, x, y, thickness)
			count += 1
	return markers


#============================================
def replace_sister_markers(
	name: str,
	markers: dict[str, tuple[lxml.etree._Element, lxml.etree._Element, float, float, float]],
	pairs: tuple[tuple[str, str], ...],
) -> None:
	"""Replace two source collars with one foreground belt for each known sister pair."""
	for number, (first_name, second_name) in enumerate(pairs):
		first = markers[first_name]
		second = markers[second_name]
		if first[0] is not second[0]:
			raise ValueError(f'Sister centromeres do not share a coordinate frame: {first_name}, {second_name}')
		for parent, replacement, *_ in (first, second):
			parent.remove(replacement)
		x1, y1, thickness = first[2:]
		x2, y2 = second[2:4]
		span = math.hypot(x2-x1, y2-y1) + thickness*1.3
		belt = chromosomes.centromere_part(f'lect13b-{name}-sister-belt-{number}',
			thickness=thickness, across=span)
		angle = math.degrees(math.atan2(y2-y1, x2-x1))-90
		# Marker coordinates are local to their shared parent.  In the anaphase
		# figures that parent is the scaled Stage A group, not the document root.
		first[0].append(svg_tools._xml.parse(svg_tools.parts.transform(belt,
			x=(x1+x2)/2, y=(y1+y2)/2, rotation=angle).fragment))


#============================================
def integrate_loci(root: lxml.etree._Element, name: str, source: dict) -> None:
	"""Replace cards with patches on their authored, fixed chromosome paths."""
	stage_a = [0]*4 + [1]*4 + [2]*4 + [4]*4
	stage_b = {
		'paracentric-anaphase': [6]*4 + [7]*4 + [8, 8, 9, 9] + [10, 10, 11, 11],
		'pericentric-anaphase': [6]*4 + [7, 7, 8, 8] + [9]*4 + [10, 10, 11, 11],
	}
	for parent in list(root.iter()):
		cards = []
		children = list(parent)
		for index, card in enumerate(children[:-1]):
			label = children[index+1]
			if (card.tag == f'{{{NS}}}rect' and label.tag == f'{{{NS}}}text'
				and card.get('width') == '28' and card.get('height') == '35'
				and card.get('fill') == 'white' and label.get('font-style') == 'italic'):
				cards.append((card, label))
		if not cards:
			continue
		part_numbers = stage_a if parent.get('id') == 'stage-a-pairing' or name == 'pericentric-pairing' else stage_b[name]
		if len(cards) != len(part_numbers):
			raise ValueError(f'{name} locus mapping has {len(cards)} labels, expected {len(part_numbers)}')
		surfaces = {number: svg_tools.chromosome_surface.Surface(
			svgpathtools.parse_path(source['parts'][number]['path']),
			source['parts'][number]['thickness']) for number in set(part_numbers)}
		for number, ((card, label), part_number) in enumerate(zip(cards, part_numbers)):
			parent.remove(card)
			parent.remove(label)
			surface = surfaces[part_number]
			point = complex(float(card.get('x'))+14, float(card.get('y'))+17.5)
			center = svg_tools.chromosome_surface.nearest_distance(surface.path, point)
			gene = chromosomes.Segment(label.text, '#F3D788', min(24, surface.length/6))
			part = chromosomes.gene_locus_part(
				f'{name}-part-{part_number}-gene-{number}', surface, center, gene,
				cut_ends=source['parts'][part_number]['cut'])
			parent.append(svg_tools._xml.parse(part.fragment))


#============================================
def render_source(name: str, source: dict) -> lxml.etree._Element:
	"""Build one source-preserving composition from its shell and body data."""
	root = svg_tools._xml.read(HERE / source['artwork'])
	for parent in list(root.iter()):
		for child in list(parent):
			if 'data-shared-part' not in child.attrib:
				continue
			index = int(child.get('data-shared-part'))
			data = source['parts'][index]
			path = svg_tools.chromosome_surface.smooth_centerline(svgpathtools.parse_path(data['path']))
			model = chromosomes.Chromosome((chromosomes.Segment('', data['color']),))
			part = chromosomes.chromosome_path_part(f'lect13b-{name}-{index}', model, path.d(),
				thickness=data['thickness'], cut_ends=data['cut'], labels=False)
			position = list(parent).index(child)
			# The crossing gutter must follow the same spine as its chromosome body.
			if position and parent[position-1].tag == f'{{{NS}}}path' and parent[position-1].get('stroke') == 'white':
				parent[position-1].set('d', path.d())
			parent.remove(child)
			replacement = svg_tools._xml.parse(part.fragment)
			replacement.set('stroke', 'none')
			parent.insert(position, replacement)
	if name in ('paracentric-anaphase', 'pericentric-pairing', 'pericentric-anaphase'):
		integrate_loci(root, name, source)
	markers = replace_markers(root, name)
	if name in ('paracentric-anaphase', 'pericentric-anaphase'):
		replace_sister_markers(name, markers, (
			('paired-orange-centromere', 'paired-ochre-centromere'),
			('paired-green-centromere', 'paired-blue-centromere'),
		))
	if name == 'pericentric-pairing':
		replace_sister_markers(name, markers, (
			('orange-centromere', 'ochre-centromere'),
			('green-centromere', 'blue-centromere'),
		))
		# Continuous chromatids establish the crossover order; separate overpass strokes
		# leave false white breaks at the starts of the lower loop.
		for parent in list(root.iter()):
			for child in list(parent):
				if child.get('id') in ('green-foreground-overpass', 'blue-foreground-overpass'):
					parent.remove(child)
	if name == 'inversion_loop_without_crossover':
		markers = [item for item in root if item.get('id', '').startswith(
			'lect13b-inversion_loop_without_crossover-marker-')]
		labels = []
		for chromatid in root:
			if chromatid.get('id', '').startswith('chromatid-'):
				for child in list(chromatid):
					if child.tag.endswith('text'):
						chromatid.remove(child)
						labels.append(child)
		for node in markers:
			root.remove(node)
		last = max(i for i, item in enumerate(root) if item.get('id', '').startswith('chromatid-'))
		for node in reversed(markers + labels):
			root.insert(last + 1, node)
	return root


#============================================
def _loop_chromatid(name: str, path_d: str, color: str, loci: dict[str, complex]
	) -> tuple[str, dict[str, tuple[float, float]]]:
	"""Render paired loci on one schematic pose, with the tread following material order."""
	pose = svg_tools.chromosome_surface.authored_centerline(path_d, closed=False)
	length = pose.length()
	genes = {locus: svg_tools.chromosome_surface.nearest_distance(pose, point)/length
		for locus, point in loci.items()}
	centromere = (215 - pose.start.real)/length
	model = topology.chromosome(name, length=length, centromere=centromere, genes=genes)
	start, stop = pose[0].length(), length - pose[-1].length()
	tread = chromosomes.DirectionalTexture(start, stop, color, phase=start)
	part = chromosomes.render_path(name, model, pose.d(), width=LOOP_WIDTH,
		palette={(name, 'body'): color}, gene_palette={(name, locus): fill for locus, fill in LOCUS_COLORS.items()},
		draw_centromeres=False, directional_textures=(tread,))
	position = part.anchors['centromere']
	fragment = part.fragment + alignments.site(*position, '*', color)
	return fragment, part.anchors


#============================================
def _loop_overpass(path_d: str) -> str:
	"""Continue the foreground arm across the small self-crossing at the base."""
	pose = svg_tools.chromosome_surface.authored_centerline(path_d, closed=False)
	start = sum(segment.length() for segment in pose[:-2]) - LOOP_WIDTH
	stop = pose.length() - pose[-1].length() + LOOP_WIDTH
	front = pose.cropped(pose.ilength(start), pose.ilength(stop))
	name = 'loop-overpass'
	length = front.length()
	model = topology.chromosome(name, length=length)
	tread = chromosomes.DirectionalTexture(0, length, alignments.ORANGE, phase=start)
	part = chromosomes.render_path(name, model, front.d(), width=LOOP_WIDTH,
		palette={(name, 'body'): alignments.ORANGE}, texture=False, directional_textures=(tread,))
	return ('<defs><clipPath id="loop-crossing"><rect x="502" y="345" width="196" height="76"/>'
		f'</clipPath></defs><g clip-path="url(#loop-crossing)">{part.fragment}</g>')


#============================================
def _paired_loop() -> str:
	"""Draw the homologs close along the flanks and around the arch."""
	standard_path = ('M 90 340 H 318 C 380 340 383 320 390 270 '
		'C 405 155 477 77 600 77 C 723 77 795 155 810 270 '
		'C 817 320 820 340 882 340 H 1110')
	inverted_path = ('M 90 393 H 429 C 513 393 650 381 711 330 '
		'C 744 302 769 282 760 230 C 747 157 694 123 600 123 '
		'C 506 123 453 157 440 230 C 431 282 456 302 489 330 '
		'C 550 381 687 393 771 393 H 1110')
	standard, standard_points = _loop_chromatid('standard-loop', standard_path, alignments.BLUE,
		{'A': 143+340j, 'B': 485+107j, 'C': 715+107j, 'D': 1057+340j})
	inverted, inverted_points = _loop_chromatid('inverted-loop', inverted_path, alignments.ORANGE,
		{'A': 143+393j, 'C': 701+141j, 'B': 499+141j, 'D': 1057+393j})
	guides = []
	for key in ('gene_A', 'gene_B', 'gene_C', 'gene_D', 'centromere'):
		x1, y1 = standard_points[key]
		x2, y2 = inverted_points[key]
		guides.append(alignments.guide(f'M {x1:g} {y1:g} L {x2:g} {y2:g}'))
	legend = alignments.stroke('M 143 462 h 43', alignments.BLUE, 10)
	legend += alignments.label(201, 471, 'Standard order', anchor='start')
	legend += alignments.stroke('M 493 462 h 43', alignments.ORANGE, 10)
	legend += alignments.label(551, 471, 'Inverted order', anchor='start')
	legend += alignments.site(900, 462, '*', alignments.BLUE)
	legend += alignments.label(926, 471, 'Centromere', anchor='start')
	return ''.join(guides) + standard + inverted + _loop_overpass(inverted_path) + legend


#============================================
def write_original_loop(path: pathlib.Path) -> None:
	"""Draw aligned loci in a loop and show two possible classes of crossover products."""
	description = ('One chromatid from each homolog stays aligned along the flanks and around the loop. '
		'Opposing surface ridges show the reversal between matching loci B and C. A single crossover '
		'inside the loop yields products with two and zero centromeres for a paracentric inversion, '
		'or one centromere apiece with reciprocal gains and losses for a pericentric inversion.')
	cards = '''
	<g font-family="Atkinson Hyperlegible Next" fill="#263B43">
		<rect x="82" y="518" width="500" height="320" rx="18" fill="#FFF1E9"/>
		<rect x="618" y="518" width="500" height="320" rx="18" fill="#EAF5F8"/>
		<text x="332" y="565" text-anchor="middle" font-size="32">Paracentric inversion</text>
		<text x="868" y="565" text-anchor="middle" font-size="32">Pericentric inversion</text>
		<text x="332" y="602" text-anchor="middle" font-size="25">Centromere outside the inversion</text>
		<text x="868" y="602" text-anchor="middle" font-size="25">Centromere inside the inversion</text>
		<g stroke-width="16" stroke-linecap="round" fill="none">
			<path d="M 159 642 H 332 M 230 735 H 332 M 716 642 H 868 M 750 735 H 868" stroke="#24578F"/>
			<path d="M 332 642 H 505 M 332 735 H 434 M 868 642 H 1020 M 868 735 H 986" stroke="#A64A19"/>
		</g>
		<path d="M 213 626 l 16 16 -16 16 -16 -16 Z M 451 626 l 16 16 -16 16 -16 -16 Z
			M 790 626 l 16 16 -16 16 -16 -16 Z M 943 719 l 16 16 -16 16 -16 -16 Z"
			fill="#61428B" stroke="white" stroke-width="3"/>
		<text x="332" y="690" text-anchor="middle" font-size="26">Dicentric: 2 centromeres</text>
		<text x="332" y="783" text-anchor="middle" font-size="26">Acentric: 0 centromeres</text>
		<text x="868" y="690" text-anchor="middle" font-size="26">1 centromere in each product</text>
		<text x="868" y="783" text-anchor="middle" font-size="26">Each has a gain and a loss</text>
	</g>'''
	svg_tools.drawing.write_svg(path, 1200, 875, 'Inversion pairing and crossover products',
		description, _paired_loop() + cards)


#============================================
def main(out: pathlib.Path) -> None:
	sources = json.loads((HERE / 'inversion_loop_models.json').read_text())
	out.mkdir(parents=True, exist_ok=True)
	for name, source in sources.items():
		if name == 'image_006':
			continue
		root = render_source(name, source)
		svg_tools.drawing.remove_canvas_background(root)
		(out / (name + '.drawn.svg')).write_bytes(
			lxml.etree.tostring(
				svg_tools.drawing.svg_root(root), encoding='ascii', xml_declaration=True,
			)
		)
	output = out / 'image_006_replacement.svg'
	write_original_loop(output)


if __name__ == '__main__':
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('--output-dir', required=True, type=pathlib.Path)
	args = parser.parse_args()
	main(args.output_dir)

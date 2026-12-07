#!/usr/bin/env python3
"""Regenerate source-based inversion figures using shared chromosome geometry."""

# Standard library
import json
import math
import argparse
import pathlib

# Third-party dependencies
import lxml.etree
import svgpathtools

# Local modules
import svg_tools._xml
import svg_tools.parts
import svg_tools.drawing
import svg_tools.chromosomes.surface
import svg_tools.chromosomes.renderer
import svg_tools.chromosomes.topology
import illustrations.genetics.inversions.inversion_alignments


HERE = pathlib.Path(__file__).resolve().parent
NS = 'http://www.w3.org/2000/svg'
LOOP_WIDTH = 34
LOCUS_COLORS = {'A': '#D1E3BF', 'B': '#BFE3DC', 'C': '#E3CCBF', 'D': '#FFFFCC'}
HOMOLOG_COLORS = {
	'standard-loop': illustrations.genetics.inversions.inversion_alignments.BLUE,
	'inverted-loop': illustrations.genetics.inversions.inversion_alignments.ORANGE,
}
HOMOLOG_PALETTE = {(name, 'body'): color for name, color in HOMOLOG_COLORS.items()}
LOCUS_PALETTE = {(name, locus): color for name in HOMOLOG_COLORS
	for locus, color in LOCUS_COLORS.items()}
STANDARD_LOOP_PATH = ('M 90 340 H 318 C 380 340 383 320 390 270 '
	'C 405 155 477 77 600 77 C 723 77 795 155 810 270 '
	'C 817 320 820 340 882 340 H 1110')
INVERTED_LOOP_PATH = ('M 90 393 H 429 C 513 393 650 381 711 330 '
	'C 744 302 769 282 760 230 C 747 157 694 123 600 123 '
	'C 506 123 453 157 440 230 C 431 282 456 302 489 330 '
	'C 550 381 687 393 771 393 H 1110')
# Leave room for full A/D cards, including where the nearest collar borders a terminal marker.
STANDARD_LOCI = {'A': 167+340j, 'B': 485+107j, 'C': 715+107j, 'D': 1033+340j}
INVERTED_LOCI = {'A': 167+393j, 'C': 701+141j, 'B': 499+141j, 'D': 1033+393j}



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
			model = svg_tools.chromosomes.renderer.Chromosome((svg_tools.chromosomes.renderer.Segment('', color),
				svg_tools.chromosomes.renderer.Segment('', color)),
				centromeres=(svg_tools.chromosomes.renderer.Centromere(1),))
			part = svg_tools.chromosomes.renderer.chromosome_path_part(f'lect13b-{name}-marker-{count}', model,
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
		belt = svg_tools.chromosomes.renderer.centromere_part(f'lect13b-{name}-sister-belt-{number}',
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
		surfaces = {number: svg_tools.chromosomes.surface.Surface(
			svgpathtools.parse_path(source['parts'][number]['path']),
			source['parts'][number]['thickness']) for number in set(part_numbers)}
		for number, ((card, label), part_number) in enumerate(zip(cards, part_numbers)):
			parent.remove(card)
			parent.remove(label)
			surface = surfaces[part_number]
			point = complex(float(card.get('x'))+14, float(card.get('y'))+17.5)
			center = svg_tools.chromosomes.surface.nearest_distance(surface.path, point)
			gene = svg_tools.chromosomes.renderer.Segment(label.text, '#F3D788', min(24, surface.length/6))
			part = svg_tools.chromosomes.renderer.gene_locus_part(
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
			path = svg_tools.chromosomes.surface.smooth_centerline(svgpathtools.parse_path(data['path']))
			model = svg_tools.chromosomes.renderer.Chromosome((svg_tools.chromosomes.renderer.Segment('', data['color']),))
			part = svg_tools.chromosomes.renderer.chromosome_path_part(f'lect13b-{name}-{index}', model, path.d(),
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
def _loop_chromatid(name: str, pose: svgpathtools.Path, loci: dict[str, complex], *,
	inverted: bool = False,
	centromere_point: complex | None = None,
	) -> tuple[svg_tools.chromosomes.topology.Chromatid, svg_tools.parts.SvgPart]:
	"""Render paired loci on one schematic pose, with the tread following material order."""
	topology = svg_tools.chromosomes.topology
	length = pose.length()
	start, stop = pose[0].length(), length - pose[-1].length()
	positions = {locus: svg_tools.chromosomes.surface.nearest_distance(pose, point)
		for locus, point in loci.items()}
	if inverted:
		# Map the positioned B and C back to their pre-inversion coordinates.
		for locus in ('B', 'C'):
			positions[locus] = start + stop - positions[locus]
	genes = {locus: position/length for locus, position in positions.items()}
	centromere = (254 - pose.start.real)/length
	if centromere_point is not None:
		centromere = svg_tools.chromosomes.surface.nearest_distance(pose, centromere_point)/length
		if inverted:
			centromere = (start + stop - centromere*length)/length
	model = topology.chromosome(name, length=length, centromere=centromere, genes=genes)
	if inverted:
		left, remainder = topology.split(model, start/length)
		interval, right = topology.split(remainder, (stop-start)/remainder.length)
		model = topology.join(left, topology.reverse(interval), right)
	# The two poses traverse the paired loci in opposite orders. Reversing the
	# inverted interval's texture makes the chevrons agree at each paired locus.
	tread_start, tread_stop = (stop, start) if inverted else (start, stop)
	tread = svg_tools.chromosomes.renderer.DirectionalTexture(
		tread_start, tread_stop, HOMOLOG_COLORS[name], phase=start)
	part = svg_tools.chromosomes.renderer.render_path(name, model, pose.d(), width=LOOP_WIDTH,
		palette=HOMOLOG_PALETTE, gene_palette=LOCUS_PALETTE, directional_textures=(tread,))
	return model, part


#============================================
def _loop_overpass(pose: svgpathtools.Path) -> str:
	"""Continue the foreground arm across the small self-crossing at the base."""
	main_start = pose[0].length()
	main_stop = pose.length() - pose[-1].length()
	start = sum(segment.length() for segment in pose[:-2]) - LOOP_WIDTH
	stop = main_stop + LOOP_WIDTH
	front = pose.cropped(pose.ilength(start), pose.ilength(stop))
	name = 'loop-overpass'
	length = front.length()
	model = svg_tools.chromosomes.topology.chromosome(name, length=length)
	color = HOMOLOG_COLORS['inverted-loop']
	# This is a cropped fragment of the inverted homolog. Its local phase is the
	# material-coordinate phase of the full loop translated into the crop.
	phase = main_start + main_stop - start - length
	tread = svg_tools.chromosomes.renderer.DirectionalTexture(length, 0, color, phase=phase)
	part = svg_tools.chromosomes.renderer.render_path(name, model, front.d(), width=LOOP_WIDTH,
		palette={(name, 'body'): color}, texture=False, directional_textures=(tread,))
	return ('<defs><clipPath id="loop-crossing"><rect x="502" y="345" width="196" height="76"/>'
		f'</clipPath></defs><g clip-path="url(#loop-crossing)">{part.fragment}</g>')


#============================================
def _write_straight_chromatid(out: pathlib.Path, name: str, title: str, description: str,
		model: svg_tools.chromosomes.topology.Chromatid) -> None:
	"""Follow each source span's direction when painting the chevrons."""
	# Loop paths have pose-dependent lengths. Use a common display length for four-locus drawings.
	display_length = 980
	scale = display_length / model.length
	textures = []
	start = 0.0
	for span in model.spans:
		stop = min(start + span.length * scale, display_length)
		first, last = (start, stop) if span.orientation == 1 else (stop, start)
		phase = (span.start if span.orientation == 1 else span.source.length - span.stop) * scale
		textures.append(svg_tools.chromosomes.renderer.DirectionalTexture(
			first, last, HOMOLOG_COLORS[span.source.id], phase=phase))
		start = stop
	end = 20 + display_length
	part = svg_tools.chromosomes.renderer.render_path(name, model, f'M 20 32 H {end}',
		width=LOOP_WIDTH, palette=HOMOLOG_PALETTE, gene_palette=LOCUS_PALETTE,
		texture=False, directional_textures=tuple(textures))
	svg_tools.drawing.write_svg(out / (name + '.drawn.svg'), end + 20, 64,
		title, description, part.fragment, crop=True)


#============================================
def _write_inversion_figures(out: pathlib.Path, *, pairing_name: str, pairing_title: str,
	pairing_description: str, guide_keys: tuple[str, ...], products: tuple[tuple[str, str, str], ...],
	standard_centromere: complex | None = None, inverted_centromere: complex | None = None) -> None:
	"""Draw paired homologs and their two reciprocal products as standalone assets."""
	topology = svg_tools.chromosomes.topology
	standard_pose = svg_tools.chromosomes.surface.authored_centerline(STANDARD_LOOP_PATH, closed=False)
	inverted_pose = svg_tools.chromosomes.surface.authored_centerline(INVERTED_LOOP_PATH, closed=False)
	standard_model, standard = _loop_chromatid('standard-loop', standard_pose, STANDARD_LOCI,
		centromere_point=standard_centromere)
	inverted_model, inverted = _loop_chromatid('inverted-loop', inverted_pose, INVERTED_LOCI,
		inverted=True, centromere_point=inverted_centromere)
	guides = []
	for key in guide_keys:
		x1, y1 = standard.anchors[key]
		x2, y2 = inverted.anchors[key]
		guides.append(illustrations.genetics.inversions.inversion_alignments.guide(
			f'M {x1:g} {y1:g} L {x2:g} {y2:g}'))
	pairing = ''.join(guides) + standard.fragment + inverted.fragment + _loop_overpass(inverted_pose)
	svg_tools.drawing.write_svg(out / pairing_name, 1200, 450, pairing_title, pairing_description, pairing, crop=True)
	# The apex is halfway along both symmetric poses, between the paired B and C loci.
	standard_left, standard_right = topology.split(standard_model, .5)
	inverted_left, inverted_right = topology.split(inverted_model, .5)
	recombinant_a = topology.join(standard_left, topology.reverse(inverted_left))
	recombinant_d = topology.join(topology.reverse(standard_right), inverted_right)
	topology.validate_conservation((standard_model, inverted_model), (recombinant_a, recombinant_d))
	for (name, title, description), model in zip(products, (recombinant_a, recombinant_d), strict=True):
		_write_straight_chromatid(out, name, title, description, model)


#============================================
def write_paracentric_figures(out: pathlib.Path) -> None:
	"""Draw the paracentric inversion set."""
	_write_inversion_figures(out,
		pairing_name='inversion_loops.drawn.svg', pairing_title='Paracentric inversion pairing',
		pairing_description='Blue and rust homologs align loci A through D. White zigzags mark the two boundaries of the '
			'inverted interval on the rust chromatid. Both centromere collars lie outside that interval.',
		guide_keys=('gene_A', 'gene_B', 'gene_C', 'gene_D', 'centromere'),
		products=(
			('paracentric_dicentric', 'Dicentric chromatid',
				'After a crossover between B and C, the two centromere-bearing arms are connected. '
				'Their loci read A, B, C, A from left to right.'),
			('paracentric_acentric', 'Acentric fragment',
				'After the same crossover, the other two arms form a fragment with no centromere. '
				'Their loci read D, C, B, D from left to right.'),
		))


#============================================
def write_pericentric_figures(out: pathlib.Path) -> None:
	"""Draw the pericentric inversion set."""
	_write_inversion_figures(out,
		pairing_name='pericentric_inversion_loop.drawn.svg', pairing_title='Pericentric inversion pairing',
		pairing_description='Blue and rust homologs align loci A through D. White zigzags mark the two boundaries of the '
			'inverted interval on the rust chromatid. Both centromere collars lie inside that interval.',
		guide_keys=('gene_A', 'centromere', 'gene_B', 'gene_C', 'gene_D'),
		products=(
			('pericentric_recombinant_a', 'Pericentric recombinant',
				'After a crossover between B and C, this recombinant retains one centromere and has two A loci. '
				'Its loci read A, B, C, A from left to right.'),
			('pericentric_recombinant_d', 'Pericentric recombinant',
				'After the same crossover, this recombinant retains one centromere and has two D loci. '
				'Its loci read D, C, B, D from left to right.'),
		), standard_centromere=400+220j, inverted_centromere=450+250j)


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
	write_paracentric_figures(out)
	write_pericentric_figures(out)


if __name__ == '__main__':
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('--output-dir', required=True, type=pathlib.Path)
	args = parser.parse_args()
	main(args.output_dir)

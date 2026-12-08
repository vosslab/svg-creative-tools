#!/usr/bin/env python3
"""Render chromosome diagrams showing meiosis with translocations."""
import argparse
import functools
import json
import pathlib
import re

import lxml.etree
import svgpathtools
from illustrations.genetics.inversions_and_translocations import rearrangement_figures
from illustrations.genetics.karyotypes import human_chromosome_2_fusion_recipe
import svg_tools._xml
import svg_tools.annotations
import svg_tools.chromosomes.renderer
import svg_tools.chromosomes.surface
import svg_tools.chromosomes.topology
import svg_tools.drawing
import svg_tools.palette
import svg_tools.text

HERE = pathlib.Path(__file__).resolve().parent
NS = '{http://www.w3.org/2000/svg}'

NAMES = ('normal_y_chromosome_strip', 'normal_chromosome_2_strip',
		'translocated_x_chromosome_strip', 'translocated_2_chromosome_strip',
		'normal_y_translocated_2_subset', 'translocated_x_normal_y_subset',
		'translocated_2_normal_2_subset', 'ruby_translocation_chromosome_set',
		'reciprocal_translocation_gamete_products')
COLORS = {'slate': '#7895a2', 'blue': '#367cb7', 'red': '#df5146'}
ANCESTRY = {'#246ab2': 'blue', '#bd333b': 'red'}
PAIRING_UNIT = 36


#============================================
@functools.cache
def _legacy_shells() -> dict[str, pathlib.Path]:
	"""Load frozen SVG shells on the first legacy recipe call."""
	shells = json.loads((HERE / 'chromosome_backdrops.json').read_text())
	return {name: HERE / path for name, path in shells.items()}


def write_svg(root: lxml.etree._Element, path: pathlib.Path) -> None:
	"""Write a source-derived SVG after removing only its canvas backdrop."""
	svg_tools.drawing.remove_canvas_background(root)
	lxml.etree.ElementTree(svg_tools.drawing.svg_root(root)).write(path, encoding='ascii', xml_declaration=True)


#============================================
def _rounded_elbow(start: complex, corner: complex, end: complex,
		radius: float) -> tuple[svgpathtools.Path, float]:
	"""Keep the arms straight up to the tangents of a local quarter-turn."""
	incoming = (corner-start) / abs(corner-start)
	outgoing = (end-corner) / abs(end-corner)
	entry, leave = corner-incoming*radius, corner+outgoing*radius
	sweep = (incoming.conjugate()*outgoing).imag > 0
	bend = svgpathtools.Arc(entry, complex(radius, radius), 0, False, sweep, leave)
	curve = svgpathtools.Path(svgpathtools.Line(start, entry), bend, svgpathtools.Line(leave, end))
	return curve, curve[0].length() + bend.length()/2


def paired_elbow(start: complex, corner: complex, end: complex, center_x: float, *,
		spread: bool) -> tuple[svgpathtools.Path, float, float]:
	"""Keep homologous tracks parallel through the paired pose."""
	if not spread:
		curve, cut = _rounded_elbow(start, corner, end, 15)
		return curve, cut, 0
	incoming = (corner-start) / abs(corner-start)
	outgoing = (end-corner) / abs(end-corner)
	dx, dy = -15*outgoing, 15*incoming
	radius = 28 - (corner.real-center_x)*outgoing.real
	curve, cut = _rounded_elbow(start+dx, corner+dx+dy, end+dy, radius)
	return curve, cut, dx.real


def reciprocal_segments(body: str, tip: str, unit: float) -> tuple[float, float, float]:
	"""Measure from the centromere-bearing end toward the exchanged tip."""
	order, cut = rearrangement_figures.TRANSLOCATION_OVERVIEW[ANCESTRY[body]]
	centromere = order.index('*') + .5
	_, tip_size = rearrangement_figures.TRANSLOCATION_OVERVIEW[ANCESTRY[tip]]
	return (len(order) - centromere)*unit, (centromere - cut)*unit, tip_size*unit


def aligned_pair_cuts(tracks: list[tuple[svgpathtools.Path, float]]) -> tuple[float, float]:
	"""Register matching loci across the sisters while retaining their separate bends."""
	(first, first_cut), (second, second_cut) = tracks
	stagger = ((second.start - first.start) / first.unit_tangent(0)).real + second_cut - first_cut
	return first_cut + stagger/2, second_cut - stagger/2


def reciprocal_track(curve: svgpathtools.Path, cut: float, body: str, tip: str
		) -> tuple[svgpathtools.Path, float, float]:
	"""Keep the pairing bend fixed while placing the ends and collar by DNA length."""
	before_collar, after_collar, distal = reciprocal_segments(body, tip, PAIRING_UNIT)
	proximal = before_collar + after_collar
	start = curve.start + (cut - proximal)*curve.unit_tangent(0)
	end = curve.end + (cut + distal - curve.length())*curve.unit_tangent(1)
	if len(curve) == 1:
		track = svgpathtools.Path(svgpathtools.Line(start, end))
	else:
		track = svgpathtools.Path(svgpathtools.Line(start, curve[0].end), *curve[1:-1],
			svgpathtools.Line(curve[-1].start, end))
	return track, proximal, before_collar


def pairing(output_dir: pathlib.Path) -> None:
	"""Draw long straight tracks that keep homologous arms next to each other."""
	shells = _legacy_shells()
	names = [name for name in shells if name.startswith('pairing-') or name == 'segregation-three-forms.drawn.svg']
	for name in sorted(names):
		root = svg_tools._xml.read(shells[name])
		svg_tools.drawing.remove_canvas_background(root)
		stage = int(name.removesuffix('.drawn.svg').split('-')[-1]) if name.startswith('pairing-stage-') else None
		compact_rows = stage is not None and stage <= 13
		row_scale = .46
		# Keep one viewport across each continuous sequence of poses.
		if stage is not None:
			if compact_rows:
				viewbox = (90, 64, 446, 190)
				connectors = root.findall(NS + 'path')
				if stage == 9:
					for connector, (color, y1, y2) in zip(connectors,
							(('#246ab2', 205, 275), ('#bd333b', 275, 205)), strict=True):
						_, _, distal = reciprocal_segments(color, color, PAIRING_UNIT)
						connector.set('d', f'M {265 - distal/2:g} {y1} L 265 {y2}')
				for connector in connectors:
					shift_x = 62 if stage == 13 else -6
					connector.set('transform', f'translate({shift_x} {90*(1-row_scale):g}) scale(1 {row_scale})')
			elif stage <= 16:
				viewbox = (65, 47, 891, 518)
			elif stage < 25:
				viewbox = (-14, -34, 820, 581)
			else:
				viewbox = (250, -40, 560, 560)
			left, top, width, height = viewbox
			root.set('width', str(width))
			root.set('height', str(height))
			root.set('viewBox', f'{left} {top} {width} {height}')
		for number, group in enumerate(list(root.iter(NS + 'g'))):
			ellipses = group.findall(NS + 'ellipse')
			paths = group.findall(NS + 'path')
			if not ellipses:
				continue
			if len(ellipses) != 1 or len(paths) not in (2, 4):
				raise ValueError(f'Unexpected chromosome structure in {name}')
			if compact_rows:
				group.set('transform', f'translate(224 {90+number*100*row_scale:g})')
			ellipse = ellipses[0]
			cx, cy = float(ellipse.attrib['cx']), float(ellipse.attrib['cy'])
			count = len(paths) // 2
			insert = list(group).index(paths[0])
			paired_arms = re.search(r'(?:^|-)chromosome-[1-4]$', group.get('id', '')) is not None
			chromatids = []
			tracks = []
			for sister in range(count):
				arms = paths[2*sister:2*sister+2]
				curves = [svgpathtools.parse_path(arm.attrib['d']) for arm in arms]
				if paired_arms:
					body, tip = (arm.attrib['stroke'] for arm in arms)
					curve, cut, shift = paired_elbow(curves[0].start, curves[0].end, curves[1].end, cx,
						spread=name != 'pairing-spindle.drawn.svg')
					if sister == 0:
						label_shift = shift
				else:
					body, tip = (arm.attrib['stroke'] for arm in reversed(arms))
					curve = svgpathtools.Path(svgpathtools.Line(curves[1].end, curves[0].start))
					cut = curves[1].length()
				tracks.append((curve, cut))
			cuts = aligned_pair_cuts(tracks) if paired_arms else tuple(cut for _, cut in tracks)
			for sister, ((curve, _), cut) in enumerate(zip(tracks, cuts, strict=True)):
				curve, cut, center = reciprocal_track(curve, cut, body, tip)
				if paired_arms and sister == 0:
					collar = curve.start + center*curve.unit_tangent(0)
					for number_label in group.findall(NS + 'text'):
						number_label.set('x', f'{float(number_label.get("x")) + label_shift:g}')
						number_label.set('y', f'{float(number_label.get("y")) + collar.imag - cy:g}')
				segments = (
					svg_tools.chromosomes.renderer.Segment('', body, center),
					svg_tools.chromosomes.renderer.Segment('', body, cut - center),
					svg_tools.chromosomes.renderer.Segment('', tip, curve.length() - cut),
				)
				model = svg_tools.chromosomes.renderer.Chromosome(
					segments, (svg_tools.chromosomes.renderer.Centromere(1),)
				)
				chromatids.append((model, curve.d()))
			# The event panel shows the two cuts just before the tips change color.
			junctions = (2,) if body != tip or (stage == 9 and number in (1, 2)) else ()
			thickness = 15 if compact_rows else float(paths[0].attrib['stroke-width'])
			if count == 2:
				part = svg_tools.chromosomes.renderer.sister_chromatid_parts(f'{name[:-10]}-{number}', tuple(chromatids),
					thickness=thickness, labels=False, junctions=junctions)
			else:
				part = svg_tools.chromosomes.renderer.chromosome_path_part(f'{name[:-10]}-{number}', *chromatids[0],
					thickness=thickness, labels=False, junctions=junctions)
			group.insert(insert, svg_tools._xml.parse(part.fragment))
			for node in paths + ellipses:
				group.remove(node)
		write_svg(root, output_dir / name)


def color(value: str) -> str:
	return COLORS[value.removeprefix('url(#').removesuffix(')')]


def ruby_figure(name: str) -> lxml.etree._Element:
	"""Render a source chromosome strip or the complete gamete reference."""
	root = svg_tools._xml.read(_legacy_shells()[f'{name}.drawn.svg'])
	# Neighboring strip canvases overlap; transparent backgrounds preserve their collars.
	svg_tools.drawing.remove_canvas_background(root)
	parents = {child: parent for parent in root.iter() for child in parent}
	for group in list(root.iter()):
		gid = group.get('id', '')
		is_reciprocal_chromosome = (
			name.startswith('reciprocal_')
			and gid.startswith('chromosome-')
			and group.tag == NS + 'g'
		)
		if not (gid.endswith('-rod') or is_reciprocal_chromosome):
			continue
		body = group.find(NS + 'rect')
		center = group.find(NS + 'circle')
		x, y, width, height = (float(body.get(key)) for key in ('x', 'y', 'width', 'height'))
		start, end = x + height/2, x + width - height/2
		centromere = float(center.get('cx'))
		initial = color(body.get('fill'))
		distal = group.find(NS + 'g/' + NS + 'rect')
		if distal is None:
			distal = next((node for node in group if node.get('id', '').endswith('-distal')), None)
		boundaries = [start, centromere]
		if distal is not None:
			boundaries.append(float(distal.get('x')))
		boundaries.append(end)
		colors = [initial] * (len(boundaries)-1)
		if distal is not None:
			colors[-1] = color(distal.get('fill'))
		junctions = (2,) if distal is not None else ()
		model = svg_tools.chromosomes.renderer.Chromosome(tuple(svg_tools.chromosomes.renderer.Segment('', c, b-a)
				for a, b, c in zip(boundaries, boundaries[1:], colors)), (svg_tools.chromosomes.renderer.Centromere(1),))
		path = f'M {start} {y+height/2} L {end} {y+height/2}'
		# These small repeated strips need room for readable two-letter loci.
		thickness = height if is_reciprocal_chromosome else 40
		part = svg_tools.chromosomes.renderer.chromosome_path_part(f'{name}-{group.get("id")}', model,
			path, thickness=thickness, labels=False, junctions=junctions)
		row_id = group.get('id')
		row_name = row_id.removesuffix('-rod')
		group.clear()
		group.set('id', row_id)
		group.append(svg_tools._xml.parse(part.fragment))
		row = parents[group]
		allele = row.find(f"{NS}text[@id='{row_name}-allele']")
		if allele is not None:
			label = ''.join(allele.itertext())
			row.remove(allele)
			surface = svg_tools.chromosomes.surface.Surface(
				svg_tools.chromosomes.renderer.svgpathtools.parse_path(path), thickness)
			center = svg_tools.chromosomes.surface.nearest_distance(
				surface.path, complex(float(allele.get('x')), y+height/2))
			gene = svg_tools.chromosomes.renderer.Segment(label, '#F3D788', 36)
			group.append(svg_tools._xml.parse(svg_tools.chromosomes.renderer.gene_locus_part(
				f'{name}-{row_name}-gene', surface, center, gene).fragment))
	if name.endswith('_strip') or name.endswith('_subset'):
		width, height = float(root.get('width')), float(root.get('height'))
		root.set('height', str(height+10))
		root.set('viewBox', f'0 -5 {width} {height+10}')
	return root


def ruby(output_dir: pathlib.Path) -> None:
	output_dir.mkdir(parents=True, exist_ok=True)
	for name in NAMES:
		write_svg(ruby_figure(name), output_dir / f'{name}.drawn.svg')

	for source_name, count in (('ruby-male', 4), ('gamete-products', 24)):
		convert_line_products(output_dir, source_name, count)


def convert_line_products(output_dir: pathlib.Path, source_name: str, count: int) -> None:
	root = svg_tools._xml.read(_legacy_shells()[f'{source_name}.drawn.svg'])
	for index in range(count):
		paths = [node for node in root if node.tag == NS + 'path'][:2]
		circle = next(node for node in root if node.tag == NS + 'circle')
		first = [float(v) for v in paths[0].get('d').replace('M', '').replace('L', '').split()]
		second = [float(v) for v in paths[1].get('d').replace('M', '').replace('L', '').split()]
		start, y, join = first[0], first[1], first[2]
		end, center = second[2], float(circle.get('cx'))
		colors = tuple(path.get('stroke') for path in paths)
		if source_name == 'gamete-products':
			body, tip = colors
			before_collar, after_collar, distal = reciprocal_segments(body, tip, 24.5)
			join = start + distal
			center = join + after_collar
			end = center + before_collar
			colors = (tip, body)
		bounds = sorted({start, center, join, end})
		model = svg_tools.chromosomes.renderer.Chromosome(
			tuple(
				svg_tools.chromosomes.renderer.Segment(
					'', colors[0 if a < join else 1], b - a
				)
				for a, b in zip(bounds, bounds[1:])
			),
			(svg_tools.chromosomes.renderer.Centromere(bounds.index(center)),),
		)
		junctions = (bounds.index(join),) if colors[0] != colors[1] else ()
		part = svg_tools.chromosomes.renderer.chromosome_path_part(f'{source_name}-{index}', model,
			f'M {start} {y} L {end} {y}', thickness=float(paths[0].get('stroke-width')),
			labels=False, junctions=junctions)
		position = list(root).index(paths[0])
		root.insert(position, svg_tools._xml.parse(part.fragment))
		for node in paths + [circle]:
			root.remove(node)
	write_svg(root, output_dir / f'{source_name}.drawn.svg')


def robertsonian_gametes() -> lxml.etree._Element:
	name = 'robertsonian_gamete_products'
	root = svg_tools._xml.read(_legacy_shells()[f'{name}.drawn.svg'])
	count = 0
	for group in list(root.iter(NS + 'g')):
		if group.get('data-chromosome') is None:
			continue
		arms = group.findall(NS + 'path')
		left = float(re.match(r'M(-?[\d.]+)', arms[0].get('d')).group(1))
		right = float(re.match(r'M(-?[\d.]+)', arms[1].get('d')).group(1))
		model = svg_tools.chromosomes.renderer.Chromosome(
			(
				svg_tools.chromosomes.renderer.Segment('', arms[0].get('fill'), -left),
				svg_tools.chromosomes.renderer.Segment('', arms[1].get('fill'), right),
			),
			(svg_tools.chromosomes.renderer.Centromere(1),),
		)
		part = svg_tools.chromosomes.renderer.chromosome_path_part(f'robertsonian-gamete-{count}', model,
					f'M {left} 0 L {right} 0', thickness=18, labels=False)
		count += 1
		for node in list(group):
			group.remove(node)
		group.append(svg_tools._xml.parse(part.fragment))
	if count != 18:
		raise ValueError(f'Expected 18 chromosomes, found {count}')
	return root


def metaphase(output_dir: pathlib.Path) -> None:
	name = 'robertsonian_metaphase_orientations'
	root = svg_tools._xml.read(_legacy_shells()[f'{name}.drawn.svg'])
	count = 0
	for group in list(root.iter(NS + 'g')):
		sisters = [child for child in group if child.get('data-sister') is not None]
		if not sisters:
			continue
		if len(sisters) != 2:
			raise ValueError(f'Expected sister pairs in {name}')
		chromatids = []
		for sister in sisters:
			match = re.fullmatch(r'translate\((-?[\d.]+) (-?[\d.]+)\)', sister.get('transform', ''))
			if match is None:
				raise ValueError(f'Expected translated sister in {name}')
			shift = complex(float(match.group(1)), float(match.group(2)))
			arms = sister.findall(NS + 'path')
			if len(arms) not in (1, 2):
				raise ValueError(f'Unexpected sister arms in {name}')
			curves = [svg_tools.chromosomes.renderer.svgpathtools.parse_path(arm.get('d')).translated(shift) for arm in arms]
			path = svg_tools.chromosomes.renderer.svgpathtools.Path(*(segment for curve in curves for segment in curve))
			model = svg_tools.chromosomes.renderer.Chromosome(
				tuple(
					svg_tools.chromosomes.renderer.Segment('', arm.get('stroke'), curve.length())
					for arm, curve in zip(arms, curves)
				),
				(svg_tools.chromosomes.renderer.Centromere(1),),
			)
			chromatids.append((model, path.d()))
		part = svg_tools.chromosomes.renderer.sister_chromatid_parts(f'robertsonian-metaphase-{count}', tuple(chromatids),
			thickness=14, labels=False)
		position = list(group).index(sisters[0])
		for sister in sisters:
			group.remove(sister)
		group.insert(position, svg_tools._xml.parse(part.fragment))
		count += len(sisters)
	if count != 18:
		raise ValueError(f'Expected 18 sister chromatids, found {count}')
	write_svg(root, output_dir / f'{name}.drawn.svg')


def fusion(output_dir: pathlib.Path) -> None:
	"""Draw both products of a schematic Robertsonian long-arm fusion."""
	ink = '#293e43'
	root = lxml.etree.Element(NS + 'svg', {'width': '1120', 'height': '742',
		'viewBox': '35 51 1120 742', 'font-family': 'Atkinson Hyperlegible Next',
		'fill': ink, 'role': 'img', 'aria-labelledby': 'title desc'})
	lxml.etree.SubElement(root, NS + 'title', {'id': 'title'}).text = 'Robertsonian centromeric fusion'
	lxml.etree.SubElement(root, NS + 'desc', {'id': 'desc'}).text = (
		'The long arms of two acrocentric chromosomes join near their centromeres. '
		'The main product has one active centromere in this model. '
		'The short arms form a separate product that is usually lost.')
	blue_cut, red_cut = 10/110, 5.6/51.6
	blue = svg_tools.chromosomes.topology.chromosome('A', length=110, centromere=blue_cut)
	red = svg_tools.chromosomes.topology.chromosome('B', length=51.6, centromere=red_cut)
	blue_short, blue_long = svg_tools.chromosomes.topology.split(blue, blue_cut)
	red_short, red_long = svg_tools.chromosomes.topology.split(red, red_cut)
	red_long = svg_tools.chromosomes.topology.with_centromere_activity(red_long, 'B.cen', active=False)
	long_product = svg_tools.chromosomes.topology.join(svg_tools.chromosomes.topology.reverse(blue_long), red_long)
	short_product = svg_tools.chromosomes.topology.join(blue_short, svg_tools.chromosomes.topology.reverse(red_short))
	palette = {('A', 'body'): svg_tools.palette.shade('sky_blue', 'dark'),
		('B', 'body'): svg_tools.palette.shade('red', 'dark')}
	specs = {
		'blue-input': (blue, [(132, 82), (143, 252), (138, 434), (149, 654)]),
		'red-input': (red, [(278, 82), (271, 194), (287, 344)]),
		'fused-product': (long_product, [(831, 624), (853, 404), (838, 233),
			(890, 129), (983, 103), (1071, 150), (1132, 227)]),
		'short-arm-product': (short_product, [(1000, 436), (1076, 436)]),
	}
	# ASVS 1.5.1: use the restricted parser on fragments from drawing helpers.
	for name, (model, points) in specs.items():
		part = svg_tools.chromosomes.renderer.render(f'fusion-{name}', model, points=points,
			width=30, scale=5.2, palette=palette)
		root.append(svg_tools._xml.parse(part.fragment))

	arrow = svg_tools.annotations.connector([(405, 323), (741, 323)], color=ink,
		stroke_width=4, head_size=25)
	root.append(svg_tools._xml.parse(arrow.fragment))
	labels = (
		(575, 230, 46, 'Centromeric'),
		(575, 282, 46, 'fusion'),
		(205, 708, 45, 'Normal'),
		(205, 761, 45, 'chromosomes'),
		(925, 708, 45, 'Robertsonian'),
		(925, 761, 45, 'translocation'),
		(1038, 493, 34, 'Short-arm'),
		(1038, 532, 34, 'product'),
	)
	for x, y, size, value in labels:
		label = svg_tools.text.label(x, y, value, size=size, color=ink)
		root.append(svg_tools._xml.parse(label.fragment))
	write_svg(root, output_dir / 'robertsonian_centromeric_fusion.drawn.svg')


def main(output_dir: pathlib.Path) -> None:
	output_dir.mkdir(parents=True, exist_ok=True)
	pairing(output_dir)
	ruby(output_dir)
	write_svg(robertsonian_gametes(), output_dir / 'robertsonian_gamete_products.drawn.svg')
	metaphase(output_dir)
	fusion(output_dir)
	human_chromosome_2_fusion_recipe.main(output_dir / 'human_chromosome_2_fusion.drawn.svg')
	rearrangement_figures.write_translocation_overview(output_dir / 'translocation_overview.drawn.svg')
	repeated = json.loads((HERE / 'repeated_rearrangement_models.json').read_text())
	for name in ('translocation-complements.drawn.svg', 'translocation-heterozygote.drawn.svg'):
		parts = []
		for row in repeated[name]['parts']:
			body, _, tip = (segment[1] for segment in row['segments'])
			before_collar, after_collar, distal = reciprocal_segments(body, tip, 1)
			parts.append({'segments': (('', tip, distal), ('', body, after_collar), ('', body, before_collar)),
				'centromere_after': 2})
		rearrangement_figures.write_translocation_complements(output_dir / name, parts)


if __name__ == '__main__':
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('--output-dir', required=True, type=pathlib.Path)
	args = parser.parse_args()
	main(args.output_dir)

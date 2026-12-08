#!/usr/bin/env python3
"""Render inversions and translocations with shared chromosome geometry."""

import argparse
import json
import math
import pathlib

import svgpathtools
import lxml.etree
import svg_tools._xml
import svg_tools.annotations
import svg_tools.chromosomes.renderer
import svg_tools.chromosomes.surface
import svg_tools.chromosomes.topology
import svg_tools.drawing
import svg_tools.parts
import svg_tools.text
from illustrations.genetics.inversions import inversion_loops
from illustrations.genetics.inversions_and_translocations.gene_label_styling import recolor_gene_labels


INK = '#263B43'
CHROMATID_WIDTH = 52
COMPARISON_LOCUS_COLORS = {**inversion_loops.LOCUS_COLORS, 'F': '#C0D5E2', 'G': '#E3D6BF'}
EXERCISE_GENE_COLORS = {
	**dict.fromkeys('ABCDEFG', '#194F86'),
	**dict.fromkeys('MNOPQRSTUV', '#91262E'),
}
EXERCISE_GENE_CARD_COLORS = {
	**{('blue', gene): '#C7DFFF' for gene in 'ABCDEFG'},
	**{('red', gene): '#FBD0D1' for gene in 'MNOPQRSTUV'},
}


#============================================
def label(x: int, y: int, text: str, size: int, *, bold: bool = False) -> str:
	"""Return an editable worksheet label."""
	return svg_tools.text.label(x, y, text, size=size, color=INK, bold=bold).fragment


#============================================
def exercise_heading(x: int, y: int, heading: str) -> str:
	"""Keep site names regular while rendering gene coordinates in source colors."""
	prefix = 'Centromeres at '
	if not heading.startswith(prefix):
		return svg_tools.drawing.text(x, y, heading, size=33, color=INK, anchor='start')
	first, second = heading.removeprefix(prefix).split(' and ')
	runs = [
		svg_tools.text.TextRun(prefix),
		svg_tools.text.TextRun(first, color=EXERCISE_GENE_COLORS[first[0]]),
		svg_tools.text.TextRun(' and '),
		svg_tools.text.TextRun(second, color=EXERCISE_GENE_COLORS[second[0]]),
	]
	part = svg_tools.text.styled_label(x, y, runs, size=33, color=INK, anchor='start')
	root = svg_tools._xml.parse(part.fragment)
	line = next(iter(root))
	for index in (1, 3):
		line[index].set('font-family', 'Atkinson Hyperlegible Mono')
	return lxml.etree.tostring(root, encoding='ascii', xml_declaration=False).decode('ascii')


#============================================
def write_inversion_testcross(path: pathlib.Path, *, exercise: bool,
		alleles: str = 'mnqrs', show_turn: bool = True) -> None:
	"""Show the interval turning between standard and inverted marker orders."""
	left_x, length = 50, 840
	right_x = left_x + length
	center_x = left_x + length // 2
	start, stop = .22, .78
	start_x, stop_x = (left_x + length * fraction for fraction in (start, stop))
	standard_y, turn_y, inverted_y = 92, 273, 466 if show_turn else 222
	# Pale fills from the shared palette identify loci across both homologs.
	loci = dict(zip(alleles, ((.08, '#D1E3BF'), (.31, '#BFE3DC'), (.50, '#E3CCBF'),
		(.69, '#E3BFD7'), (.91, '#FFFFCC')), strict=True))
	standard = svg_tools.chromosomes.topology.chromosome('standard', length=length, centromere=.16,
		genes={locus: position for locus, (position, _) in loci.items()},
		regions=((0, 'left'), (start, 'interval'), (stop, 'right')))
	other = svg_tools.chromosomes.topology.homolog(standard, 'inverted',
		alleles={locus: locus.upper() for locus in loci})
	left, remainder = svg_tools.chromosomes.topology.split(other, start)
	middle, right = svg_tools.chromosomes.topology.split(remainder, (stop - start) / (1 - start))
	inverted = svg_tools.chromosomes.topology.join(left, svg_tools.chromosomes.topology.reverse(middle), right)
	svg_tools.chromosomes.topology.validate_conservation((other,), (inverted,))

	# Show the same intact interval nearing the end of its turn, with its labels upright.
	tilt = math.radians(19)
	dx, dy = middle.length / 2 * math.cos(tilt), middle.length / 2 * math.sin(tilt)
	turn_start, turn_end = (center_x + dx, turn_y - dy), (center_x - dx, turn_y + dy)
	body = (f'<path d="M {start_x:g} 116 V {inverted_y - 24} M {stop_x:g} 116 V {inverted_y - 24}" '
		'fill="none" stroke="#A8BDC8" stroke-width="2" stroke-dasharray="5 6"/>')
	base, reversed_fill = '#076DAD', inversion_loops.INVERTED_BLUE
	Texture = svg_tools.chromosomes.renderer.DirectionalTexture
	left_distance, right_distance = start_x - left_x, stop_x - left_x
	for name, model, first, last, interval_fill, treads in (
		('standard', standard, (left_x, standard_y), (right_x, standard_y), base,
			(Texture(left_distance, right_distance, base),)),
		('turn-left', left, (left_x, turn_y), (start_x, turn_y), base, ()),
		('turn-interval', middle, turn_start, turn_end, reversed_fill,
			(Texture(0, math.dist(turn_start, turn_end), reversed_fill),)),
		('turn-right', right, (stop_x, turn_y), (right_x, turn_y), base, ()),
		('inverted', inverted, (left_x, inverted_y), (right_x, inverted_y), reversed_fill,
			(Texture(right_distance, left_distance, reversed_fill),)),
	):
		if not show_turn and name.startswith('turn-'):
			continue
		source_id = model.spans[0].source.id
		region_palette = {(source_id, 'left'): base, (source_id, 'interval'): interval_fill,
			(source_id, 'right'): base}
		gene_palette = {(source_id, locus): color for locus, (_, color) in loci.items()}
		part = svg_tools.chromosomes.renderer.render_path(
			name, model, f'M {first[0]} {first[1]} L {last[0]} {last[1]}',
			width=CHROMATID_WIDTH, palette=region_palette, gene_palette=gene_palette, directional_textures=treads,
		)
		body += part.fragment
	if show_turn:
		body += svg_tools.annotations.curved_connector('M 419 224 C 433 187 495 185 530 209',
			color=INK, stroke_width=2.5, head='filled', head_size=9).fragment
		body += label(center_x, 166, '180-degree turn', 30, bold=True)
	for y, stage in ((39, 'Standard homolog'), (inverted_y - 55, 'Inverted homolog')):
		body += label(center_x, y, stage, 30, bold=True)
	title = 'Inversion testcross' if exercise else 'Marker order in an inversion heterozygote'
	reversed_order = (alleles[0] + alleles[1:4][::-1] + alleles[4]).upper()
	description = (f'The standard homolog reads {", ".join(alleles)}. The inverted homolog reads '
		f'{", ".join(reversed_order)}. Matching loci keep the same colors. The centromere stays outside '
		'the reversed interval.')
	svg_tools.drawing.write_svg(path, 940, inverted_y + 51, title, description, body)


#============================================
def labeled_chromosome(name: str, order: str, unit: int, *,
		regions: tuple[tuple[float, str], ...] | None = None) -> svg_tools.chromosomes.topology.Chromatid:
	"""Set one space per gene or centromere in a schematic gene order."""
	size = len(order)
	return svg_tools.chromosomes.topology.chromosome(name, length=size * unit,
		centromere=(order.index('*') + .5) / size if '*' in order else None,
		genes={allele: (i + .5) / size for i, allele in enumerate(order) if allele != '*'}, regions=regions)


#============================================
def write_inversion_overview(path: pathlib.Path) -> None:
	"""Show the reversed interval at the same scale as the original order."""
	topology = svg_tools.chromosomes.topology
	renderer = svg_tools.chromosomes.renderer
	base = inversion_loops.HOMOLOG_COLORS['standard-loop']
	model = labeled_chromosome('one', 'ABCDE*FGH', 99, regions=inversion_loops.inversion_regions(1 / 9, 4 / 9))
	left, rest = topology.split(model, 1 / 9)
	interval, right = topology.split(rest, 3 / 8)
	inverted = topology.join(left, topology.reverse(interval), right)
	topology.validate_conservation((model,), (inverted,))
	gene_colors = {('one', gene): color for gene, color in
		zip('BCD', ('#BFE3DC', '#E3CCBF', '#FFFFCC'), strict=True)}
	body = ''
	for name, y, chromatid, start, stop, color in (
		('Before', 66, model, 99, 396, base), ('After', 216, inverted, 396, 99, inversion_loops.INVERTED_BLUE),
	):
		tread = renderer.DirectionalTexture(start, stop, color)
		part = renderer.render_path(name, chromatid, f'M 155 {y} H 1046',
			width=48, palette={('one', 'body'): base, ('one', 'inverted'): color}, gene_palette=gene_colors,
			directional_textures=(tread,))
		body += label(68, y + 10, name, 32, bold=True) + part.fragment
	body += svg_tools.annotations.curved_connector('M 600 103 V 173', color=INK,
		stroke_width=3, head='filled', head_size=10).fragment
	svg_tools.drawing.write_svg(path, 1080, 255, 'Inversion: gene order before and after',
		'The order A B C D E F G H becomes A D C B E F G H. The centromere remains between E and F.', body)


#============================================
def write_paracentric_homologs(path: pathlib.Path) -> None:
	"""Draw one chromatid per order for a C-E inversion outside the centromere."""
	topology = svg_tools.chromosomes.topology
	order = 'AB*CDEFG'
	standard = labeled_chromosome('standard-loop', order, 128)
	homolog = labeled_chromosome('inverted-loop', order, 128,
		regions=inversion_loops.inversion_regions(3 / 8, 6 / 8))
	left, rest = topology.split(homolog, 3 / 8)
	interval, right = topology.split(rest, 3 / 5)
	inverted = topology.join(left, topology.reverse(interval), right)
	topology.validate_conservation((homolog,), (inverted,))
	gene_colors = {(source, gene): color for source in inversion_loops.HOMOLOG_COLORS
		for gene, color in COMPARISON_LOCUS_COLORS.items()}
	body = ''
	for y, name, caption, model in (
		(85, 'standard', 'Standard order', standard), (211, 'inverted', 'Inverted order', inverted),
	):
		body += svg_tools.drawing.text(38, y - 35, caption, size=34, color=INK, anchor='start')
		body += svg_tools.chromosomes.renderer.render_path(name, model, f'M 38 {y} H 1062', width=44,
			palette=inversion_loops.HOMOLOG_PALETTE, gene_palette=gene_colors).fragment
	svg_tools.drawing.write_svg(path, 1100, 252, 'Standard and inverted gene orders',
		'The standard order is A B, centromere, C D E F G. The inverted order is A B, centromere, '
		'E D C F G. The pale C-E interval lies outside the centromere.', body)


#============================================
def write_inversion_gene_order_comparison(path: pathlib.Path) -> None:
	"""Show equal-length chromosomes and the two distinct inversion intervals."""
	topology = svg_tools.chromosomes.topology
	renderer = svg_tools.chromosomes.renderer
	unit = 144
	order = 'ABC*DEF'
	standard = labeled_chromosome('standard-loop', order, unit)
	gene_colors = {('standard-loop', gene): color for gene, color in COMPARISON_LOCUS_COLORS.items()}
	body = ''
	for row, (name, bounds) in enumerate((
		('Standard order', None), ('Pericentric inversion', (2, 5)), ('Paracentric inversion', (5.25, 6.75)),
	)):
		model, treads = standard, ()
		if bounds is not None:
			first, last = bounds
			marked = labeled_chromosome('standard-loop', order, unit,
				regions=inversion_loops.inversion_regions(first / 7, last / 7))
			left, rest = topology.split(marked, first / 7)
			interval, right = topology.split(rest, (last - first) / (7 - first))
			model = topology.join(left, topology.reverse(interval), right)
			topology.validate_conservation((marked,), (model,))
			treads = (renderer.DirectionalTexture(last * unit, first * unit, inversion_loops.INVERTED_BLUE),)
		y = 74 + row * 128
		body += svg_tools.drawing.text(42, y - 34, name, size=34, color=INK, anchor='start')
		body += renderer.render_path(f'comparison-{row}', model, f'M 42 {y} H 1050', width=40,
			palette=inversion_loops.HOMOLOG_PALETTE, gene_palette=gene_colors, directional_textures=treads).fragment
	svg_tools.drawing.write_svg(path, 1092, 365, 'Pericentric and paracentric inversion gene orders',
		'Standard A B C [centromere] D E F. Pericentric A B D [centromere] C E F. '
		'Paracentric A B C [centromere] D F E.', body)


#============================================
TRANSLOCATION_OVERVIEW = {
	'blue': ('ABCDE*FGH', 2),
	'red': ('MNOPQ*R', 3),
}


def write_translocation_overview(path: pathlib.Path) -> None:
	"""Draw all four chromosomes at one scale, including the exchanged tips."""
	topology = svg_tools.chromosomes.topology
	renderer = svg_tools.chromosomes.renderer
	blue_order, blue_cut = TRANSLOCATION_OVERVIEW['blue']
	red_order, red_cut = TRANSLOCATION_OVERVIEW['red']
	first = labeled_chromosome('blue', blue_order, 63)
	second = labeled_chromosome('red', red_order, 63)
	tip_a, arm_a = topology.split(first, blue_cut / len(blue_order))
	tip_b, arm_b = topology.split(second, red_cut / len(red_order))
	first_product, second_product = topology.join(tip_b, arm_a), topology.join(tip_a, arm_b)
	topology.validate_conservation((first, second), (first_product, second_product))
	palette = {('blue', 'body'): '#246AB2', ('red', 'body'): '#BD333B'}
	body = ''
	for index, (name, x, rows) in enumerate((
		('Before', 34, (first, second)), ('After', 746, (first_product, second_product)),
	)):
		body += label(x + 290, 47, name, 34, bold=True)
		for row, chromatid in enumerate(rows):
			y = 115 + row * 104
			part = renderer.render_path(f'chromosome-{index}-{row}', chromatid,
				f'M {x} {y} H {x + chromatid.length}', width=32, palette=palette)
			body += part.fragment
	body += svg_tools.annotations.curved_connector('M 632 165 H 710', color=INK,
		stroke_width=4, head='filled', head_size=12).fragment
	svg_tools.drawing.write_svg(path, 1405, 262, 'Translocation: gene order before and after',
		'Two nonhomologous chromosomes exchange the A-B and M-N-O tips. Each derivative retains one centromere.', body)


#============================================
def write_translocation_complements(path: pathlib.Path, parts: list[dict]) -> None:
	"""Fit the four rows to a wide slide or to each column of the three-way comparison."""
	renderer = svg_tools.chromosomes.renderer
	comparison = len(parts) == 12
	if comparison:
		width, height = 1080, 246
		column_width, length, thickness = 360, 322, 28
		first_y, row_pitch = 75, 46
		headings = ('A: Wildtype', 'B: Heterozygous', 'C: Homozygous')
	else:
		width, height = 1100, 314
		column_width, length, thickness = width, 1052, 48
		first_y, row_pitch = 44, 75
		headings = ()
	body = ''.join(label((column + .5)*column_width, 33, heading, 28, bold=True)
		for column, heading in enumerate(headings))
	longest = max(sum(segment[2] for segment in data['segments']) for data in parts)
	for index, data in enumerate(parts):
		column, row = divmod(index, 4)
		x = column*column_width + (column_width-length)/2
		y = first_y + row*row_pitch
		segments = tuple(renderer.Segment(*segment) for segment in data['segments'])
		span = length * sum(segment[2] for segment in data['segments']) / longest
		model = renderer.Chromosome(segments, (renderer.Centromere(data['centromere_after']),))
		junctions = tuple(i for i, (left, right) in enumerate(zip(segments, segments[1:]), 1)
			if left.color != right.color)
		body += renderer.chromosome_path_part(f'chromosome-{index}', model,
			f'M {x:g} {y:g} H {x+span:g}', thickness=thickness, labels=False, junctions=junctions).fragment
	if comparison:
		title = 'Wildtype, heterozygous, and homozygous translocation complements'
		description = 'Each column shows four chromosomes. Zero, two, or four carry exchanged tips, respectively.'
	else:
		title = 'Reciprocal translocation heterozygote'
		description = 'The top two chromosomes carry exchanged tips. The lower two are wildtype.'
	svg_tools.drawing.write_svg(path, width, height, title, description, body)


#============================================
def _exercise_pieces(first_site: int | None, second_site: int | None) -> tuple[
		tuple[svg_tools.chromosomes.topology.Chromatid, ...], ...]:
	"""Cut the two originals so each piece keeps one telomere and one broken end."""
	topology = svg_tools.chromosomes.topology
	sources = []
	for name, order, site in (('blue', 'ABCDEFG', first_site), ('red', 'MNOPQRSTUV', second_site)):
		size = len(order)
		sources.append(topology.chromosome(name, length=78 * size,
			centromere=site / size if site is not None else None,
			genes={allele: (i + .5) / size for i, allele in enumerate(order)}))
	blue, red = sources
	return (blue, red), topology.split(blue, 5 / 7), topology.split(red, 7 / 10)


#============================================
def _exercise_join_rows(blue: tuple[svg_tools.chromosomes.topology.Chromatid, ...],
		red: tuple[svg_tools.chromosomes.topology.Chromatid, ...],
		) -> tuple[tuple[tuple[svg_tools.chromosomes.topology.Chromatid, ...], ...], ...]:
	"""Arrange the pieces with their broken ends facing each join."""
	left_blue, right_blue = blue
	left_red, right_red = red
	reverse = svg_tools.chromosomes.topology.reverse
	return ((left_blue, right_red), (left_red, right_blue)), (
		(left_blue, reverse(left_red)), (reverse(right_blue), right_red))


#============================================
def _exercise_complement(first_site: int | None, second_site: int | None) -> tuple[
		tuple[svg_tools.chromosomes.topology.Chromatid, ...], ...]:
	"""Trace both possibilities from the same broken ends and centromeres."""
	topology = svg_tools.chromosomes.topology
	parents, blue, red = _exercise_pieces(first_site, second_site)
	pairs = tuple(tuple(topology.join(*row) for row in exchange) for exchange in _exercise_join_rows(blue, red))
	for pair in pairs:
		topology.validate_conservation(parents, pair)
	return (parents, *pairs)


#============================================
def write_translocation_exercise(output_dir: pathlib.Path) -> None:
	"""Draw the original, broken, turned, and joined pieces at one scale."""
	topology = svg_tools.chromosomes.topology
	renderer = svg_tools.chromosomes.renderer
	palette = {('blue', 'body'): '#246AB2', ('red', 'body'): '#BD333B'}
	parents, pair_1, pair_2 = _exercise_complement(None, None)
	_, blue, red = _exercise_pieces(None, None)
	join_1, join_2 = _exercise_join_rows(blue, red)
	_, blue_pq, red_pq = _exercise_pieces(3, 4)
	_, blue_tu, red_tu = _exercise_pieces(3, 8)
	joined_cases = (
		('parents', ('Original chromosomes',), (parents,)),
		('pair_1', ('Pair 1',), (pair_1,)),
		('pair_2', ('Pair 2',), (pair_2,)),
		('site_pq', ('Pair 1', 'Pair 2'), _exercise_complement(3, 4)[1:]),
		('site_tu', ('Pair 1', 'Pair 2'), _exercise_complement(3, 8)[1:]),
	)
	# Finished products have one continuous chromatid per row. The setup views show two cut pieces.
	cases = [(key, headings, tuple(tuple((chromatid,) for chromatid in pair) for pair in pairs))
		for key, headings, pairs in joined_cases]
	cases.extend((
		('pieces', ('Four cut pieces',), ((blue, red),)),
		('pair_1_joins', ('Cut ends facing',), (join_1,)),
		('pair_2_unturned', ('Pieces before turning',), (((blue[0], red[0]), (blue[1], red[1])),)),
		('pair_2_joins', ('Pieces after turning',), (join_2,)),
		('site_pq_pieces', ('Centromeres at C-D and P-Q',), ((blue_pq, red_pq),)),
		('site_tu_pieces', ('Centromeres at C-D and T-U',), ((blue_tu, red_tu),)),
	))
	for key, headings, sections in cases:
		body = ''
		descriptions = []
		section_height = 162
		for position, (heading, rows) in enumerate(zip(headings, sections, strict=True)):
			top = position * section_height
			body += exercise_heading(44, top + 33, heading)
			for row, fragments in enumerate(rows):
				x, y = 44, top + 73 + row * 52
				labels = []
				for index, fragment in enumerate(fragments):
					end = x + fragment.length
					part = renderer.render_path(f'chromatid-{position}-{row}-{index}', fragment,
						f'M {x:g} {y} H {end:g}', width=34, palette=palette,
						gene_palette=EXERCISE_GENE_CARD_COLORS, mark_cuts=True)
					body += recolor_gene_labels(part.fragment, EXERCISE_GENE_COLORS)
					x = end + 66
					order = ''.join(gene.allele for gene in topology.project_genes(fragment))
					centromeres = len(topology.project_centromeres(fragment))
					labels.append(f'{order} ({centromeres} centromeres)' if key.startswith('site_') else order)
				descriptions.append(f'{heading}: {" and ".join(labels)}')
		svg_tools.drawing.write_svg(output_dir / f'translocation_exercise_{key}.drawn.svg',
			1100, section_height * len(sections), 'Reciprocal translocation exercise', '; '.join(descriptions), body)


#============================================
def write_sparrow_figures(output_dir: pathlib.Path) -> None:
	"""Show the same chromosome models in the inversion and inheritance diagrams."""
	topology = svg_tools.chromosomes.topology
	renderer = svg_tools.chromosomes.renderer
	length = 850
	start, stop = 170, 595
	normal = topology.chromosome('2', length=length, centromere=.75,
		regions=inversion_loops.inversion_regions(start/length, stop/length))
	homolog = topology.homolog(normal, '2m')
	proximal, rest = topology.split(homolog, start/length)
	interval, distal = topology.split(rest, (stop-start)/rest.length)
	inverted = topology.join(proximal, topology.reverse(interval), distal)
	topology.validate_conservation((homolog,), (inverted,))
	# Match the chromosome colors in the sparrow morph comparison.
	tan, gray = '#B69E87', '#9CAFB4'
	palette = {('2', 'body'): tan, ('2', 'inverted'): tan,
		('2m', 'body'): gray, ('2m', 'inverted'): '#C7D0D2'}

	def draw_homolog(name: str, x: int, y: int, span: int, width: int, has_inversion: bool) -> str:
		model = inverted if has_inversion else normal
		low, high = start * span / length, stop * span / length
		first, last = (high, low) if has_inversion else (low, high)
		tread = renderer.DirectionalTexture(first, last, palette[model.spans[0].source.id, 'inverted'])
		return renderer.render_path(name, model, f'M {x} {y} H {x+span}',
			width=width, palette=palette, directional_textures=(tread,)).fragment

	body = ''
	for name, is_inverted, y, caption in (
		('standard-2', False, 94, 'Standard chromosome 2'),
		('inverted-2m', True, 222, 'Inverted chromosome 2m'),
	):
		body += svg_tools.drawing.text(40, y - 41, caption, size=37,
			color=INK, anchor='start')
		body += draw_homolog(name, 40, y, length, 44, is_inverted)
	svg_tools.drawing.write_svg(output_dir / 'sparrow-supergene.drawn.svg', 925, 263,
		'Sparrow chromosome 2 inversion',
		'Two schematic chromosome 2 homologs have the same length. The chevrons show the '
		'opposite direction of the inverted interval in 2m.', body)

	body = ''
	for name, is_inverted, x, top, caption in (
		('white-parent', True, 33, 31, 'White-striped parent (2 / 2m)'),
		('tan-parent', False, 528, 31, 'Tan-striped parent (2 / 2)'),
		('white-offspring', True, 33, 214, '50% white-striped (2 / 2m)'),
		('tan-offspring', False, 528, 214, '50% tan-striped (2 / 2)'),
	):
		body += svg_tools.drawing.text(x, top, caption, size=27, color=INK, anchor='start')
		body += draw_homolog(f'{name}-a', x, top + 35, 365, 25, False)
		body += draw_homolog(f'{name}-b', x, top + 78, 365, 25, is_inverted)
	body += label(461, 99, '×', 41)
	body += svg_tools.annotations.curved_connector('M 461 122 V 190', color=INK,
		stroke_width=3, head='filled', head_size=10).fragment
	svg_tools.drawing.write_svg(output_dir / 'sparrow-offspring.drawn.svg', 925, 322,
		'White-striped by tan-striped sparrow cross',
		'Half the offspring inherit 2 and 2m and are white-striped. The other half inherit '
		'two copies of chromosome 2 and are tan-striped.', body)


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
		surface = svg_tools.chromosomes.surface.Surface(path, data['thickness'])
		center_x, center_y = float(card.get('x'))+17, float(card.get('y'))+18
		# These four rods are straight, but retaining the centerline calculation keeps
		# the locus construction identical to curved chromatids.
		center = svg_tools.chromosomes.surface.nearest_distance(surface.path, complex(center_x, center_y))
		parent.remove(card)
		parent.remove(label)
		gene = svg_tools.chromosomes.renderer.Segment(label.text or '', '#F3D788', 24)
		part = svg_tools.chromosomes.renderer.gene_locus_part(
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
			write_inversion_testcross(path, exercise=relative == 'inversion_problem_829_exercise.svg',
				alleles='abcde', show_turn=False)
			continue
		if relative == 'inversion_overview.drawn.svg':
			write_inversion_overview(output_root / relative)
			continue
		if relative == 'paracentric_inversion_homozygote.drawn.svg':
			write_paracentric_homologs(output_root / relative)
			continue
		if relative == 'inversion_gene_order_comparison.drawn.svg':
			write_inversion_gene_order_comparison(output_root / relative)
			continue
		if relative == 'translocation_overview.drawn.svg':
			write_translocation_overview(output_root / relative)
			continue
		if relative in {'translocation-complements.drawn.svg', 'translocation-heterozygote.drawn.svg'}:
			write_translocation_complements(output_root / relative, source['parts'])
			continue
		if relative in {'sparrow-supergene.drawn.svg', 'sparrow-offspring.drawn.svg'}:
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
					svg_tools.chromosomes.renderer.Centromere(data['centromere_after']),)
				model = svg_tools.chromosomes.renderer.Chromosome(tuple(
					svg_tools.chromosomes.renderer.Segment(*segment) for segment in data['segments']),
					centromeres=centromeres)
				junctions = tuple(i for i, (left, right) in enumerate(zip(model.segments, model.segments[1:]), 1)
					if relative == 'balanced-four-gametes.drawn.svg' and left.color != right.color)
				part = svg_tools.chromosomes.renderer.chromosome_path_part(f'migrated13bc-chromosome-{index}',
					model, data['path'], thickness=thickness,
					cut_ends=data['cut_ends'], labels=False, junctions=junctions)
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
					surface = svg_tools.chromosomes.surface.Surface(
						svgpathtools.parse_path(data['path']), thickness)
					center = svg_tools.chromosomes.surface.nearest_distance(surface.path, source_center)
					gene = svg_tools.chromosomes.renderer.Segment('w+', '#812F46', 65)
					locus = svg_tools.chromosomes.renderer.gene_locus_part(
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
				belt = svg_tools.chromosomes.renderer.centromere_part(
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
	output_dir.mkdir(parents=True, exist_ok=True)
	generate(here / 'rearrangement_models.json', output_dir)
	write_sparrow_figures(output_dir)
	write_translocation_exercise(output_dir)


if __name__ == '__main__':
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('--output-dir', required=True, type=pathlib.Path)
	args = parser.parse_args()
	main(args.output_dir)

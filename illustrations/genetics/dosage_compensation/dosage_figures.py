#!/usr/bin/env python3
"""Render dosage compensation and X/Y pairing figures."""

import argparse
import pathlib
import shutil

import lxml.etree
import svg_tools._xml
import svg_tools.chromosomes.topology
import svg_tools.chromosomes.renderer
from svg_tools import drawing
import svg_tools.parts


SOURCE_ARTWORK = pathlib.Path(__file__).with_name('source_artwork')
NS = 'http://www.w3.org/2000/svg'


#============================================
def rod(name: str, x: float, y: float, width: float, length: float,
	color: str, tip: str | None = None, centromere: float | None = None) -> lxml.etree._Element:
	"""Place a shared chromatid with only source-depicted centromere anatomy."""
	if color == '#888':
		color = '#888888'
	regions = ((0, 'tip'), (70 / length, 'body')) if tip is not None else ((0, 'body'),)
	model = svg_tools.chromosomes.topology.chromosome(name, length=length, centromere=centromere, regions=regions)
	palette = {(name, 'body'): color}
	if tip is not None:
		palette[name, 'tip'] = tip
	part = svg_tools.chromosomes.renderer.render_path(f'{name}-body', model,
		f'M{x + width / 2} {y} V{y + length}', width=width, palette=palette, texture=False)
	group = svg_tools._xml.parse(part.fragment)
	group.set('data-lect12c-chromosome', 'true')
	return group


#============================================
def replace_rect(parent: lxml.etree._Element, element: lxml.etree._Element, name: str,
	centromere: float | None) -> None:
	"""Replace one chromosome rectangle, preserving its surrounding ordering."""
	color = element.attrib['fill']
	if color == '#888':
		color = '#888888'
	replacement = rod(name, float(element.attrib['x']), float(element.attrib['y']),
		float(element.attrib['width']), float(element.attrib['height']), color,
		centromere=centromere)
	index = list(parent).index(element)
	parent.remove(element)
	parent.insert(index, replacement)


#============================================
def refresh(path: pathlib.Path) -> None:
	"""Render a stable visual template's chromosome placeholders."""
	root = svg_tools._xml.read(path)
	name = path.stem.replace('.', '-')
	serial = 0
	centromere = None
	for parent in list(root.iter()):
		for child in list(parent):
			# Renderer-owned groups record their input to regenerate from the shared core.
			if 'data-lect12c-input' in child.attrib:
				values = child.attrib['data-lect12c-input'].split(',')
				x, y, width, length = map(float, values[:4])
				tip = values[5] if len(values) == 6 else None
				updated = rod(child.attrib['id'], x, y, width, length, values[4], tip, centromere)
				attributes = dict(child.attrib)
				# The placeholder's historical translation belonged to the old, local
				# renderer.  The shared renderer uses the absolute source coordinates.
				attributes.pop('transform', None)
				updated.attrib.update(attributes)
				index = list(parent).index(child)
				parent.remove(child)
				parent.insert(index, updated)
				continue
			if parent.attrib.get('data-lect12c-chromosome') == 'true':
				continue
			if parent is not root:
				continue
			if child.tag == f'{{{NS}}}rect' and 'rx' in child.attrib:
				# Panel borders and expression bars have no chromosome fill/radius pairing.
				if child.attrib.get('fill') in (None, 'none', 'white', '#ffffff'):
					continue
				serial += 1
				index = list(parent).index(child)
				replace_rect(parent, child, f'{name}-chromosome-{serial}', centromere)
				group = list(parent)[index]
				group.attrib['id'] = f'{name}-chromosome-{serial}'
				group.attrib['data-lect12c-input'] = ','.join(child.attrib[k]
					for k in ('x', 'y', 'width', 'height', 'fill'))
	# Summary highlight strokes belong to the replaced old rectangle silhouettes.
	if path.name == 'dosage_compensation_summary.drawn.svg':
		for parent in list(root.iter()):
			if parent.attrib.get('data-chromosome') in ('X', 'Y'):
				for child in list(parent):
					if child.tag == f'{{{NS}}}path':
						parent.remove(child)
	drawing.remove_canvas_background(root)
	lxml.etree.indent(root, space='  ')
	path.write_bytes(lxml.etree.tostring(drawing.svg_root(root),
		encoding='ascii', xml_declaration=True))


# C44--C46 are local implementations of the reviewed topology prototypes.  They
# Reuse editable chromosome models for the dosage and pairing figures.
INK = '#233345'
CONNECTOR = '#647681'


#============================================
def _label(x: float, y: float, value: str, size: float = 26, *, color: str = INK) -> str:
	return drawing.text(x, y, value, size=size, color=color)


#============================================
def _line(x1: float, y1: float, x2: float, y2: float) -> str:
	return drawing.line(x1, y1, x2, y2, color=CONNECTOR, width=2.8)


#============================================
def _write_dosage_details(summary_path: pathlib.Path, output_dir: pathlib.Path) -> None:
	"""Use the summary's chromosome states to show each mechanism at teaching size."""
	comparisons = {
		'worms': ('Worms halve expression from both Xs', 'XX hermaphrodite', 'XO male', 'Halve output',
			('1 + 1', '\u00bd + \u00bd', '1')),
		'flies': ('Fruit flies double expression from the male X', 'XY male', 'XX female', 'Double output',
			('1', '2', '1 + 1')),
		'mammals': ('Mammals inactivate one X', 'XX female', 'XY male', 'Silence one X',
			('2 active Xs', '1 active X', '1 active X')),
	}
	for panel in svg_tools._xml.read(summary_path).findall(f'{{{NS}}}g'):
		organism = panel.attrib['id']
		title, changing, reference, action, expression = comparisons[organism]
		for child in list(panel):
			if child.tag == f'{{{NS}}}rect' or (child.tag == f'{{{NS}}}text' and child.text != '='):
				panel.remove(child)
		panel.set('transform', 'translate(42 -30)')
		for case, (stage, genotype, activity) in enumerate(zip(
				('Without compensation', 'Compensated', 'Other sex'),
				(changing, changing, reference), expression, strict=True), start=1):
			group = panel.find(f'{{{NS}}}g[@id="{organism}-group-{case}"]')
			label = group.find(f'{{{NS}}}text')
			x = float(label.attrib['x'])
			label.text, sex = genotype.split(' ', maxsplit=1)
			label.set('font-size', '34')
			panel.append(svg_tools._xml.parse(_label(x, 76, stage, 23)))
			panel.append(svg_tools._xml.parse(_label(x, 519, sex, 25)))
			panel.append(svg_tools._xml.parse(_label(x, 565, activity, 34)))
		panel.append(svg_tools._xml.parse(_label(200, 247, action, 22)))
		if organism == 'mammals':
			panel.append(svg_tools._xml.parse(_label(207, 414, 'Barr body', 22)))
			panel.append(svg_tools._xml.parse(_line(254, 405, 270, 405)))
		description = f'{changing}: {expression[0]} becomes {expression[1]}, matching {reference}: {expression[2]}.'
		key = 'Active X chromosomes' if organism == 'mammals' else 'Relative X-linked expression'
		drawing.write_svg(output_dir / f'{organism}_dosage.drawn.svg', 684, 594, title,
			description, lxml.etree.tostring(panel, encoding='unicode') + _label(342, 582, key, 20))


#============================================
def _x_glyph(name: str, model: svg_tools.chromosomes.topology.Chromatid, x: float, y: float,
	palette: dict[tuple[str, str], str], *, expressed: bool) -> str:
	"""Show the same X material as an open rod or a compact Barr body."""
	if expressed:
		return svg_tools.chromosomes.renderer.render_path(name, model, f'M{x} {y - 24} V{y + 24}', width=13,
			palette=palette, texture=False, marker_size=(9, 15)).fragment
	segments = tuple(svg_tools.chromosomes.renderer.Segment('', palette[region.source_id, region.region_id],
		region.stop - region.start) for region in svg_tools.chromosomes.topology.project_regions(model))
	compact = svg_tools.chromosomes.renderer.condensed_chromosome_part(
		name, svg_tools.chromosomes.renderer.Chromosome(segments), radius=12
	)
	return svg_tools.parts.transform(compact, x=x, y=y).fragment


#============================================
def _cell(
	name: str,
	x: float,
	y: float,
	homologs: tuple[svg_tools.chromosomes.topology.Chromatid, svg_tools.chromosomes.topology.Chromatid],
	palette: dict[tuple[str, str], str],
	*,
	silent: str | None = None,
) -> str:
	"""Keep both copies and their identities through each cell lineage."""
	body = [f'<ellipse cx="{x}" cy="{y}" rx="48" ry="43" fill="#F3F6F8" '
		f'stroke="{CONNECTOR}" stroke-width="2.4"/>']
	for model, offset in zip(homologs, (-18, 18), strict=True):
		copy = svg_tools.chromosomes.topology.copy(model, f'{name}-{model.id}')
		body.append(_x_glyph(copy.id, copy, x + offset, y, palette, expressed=model.id != silent))
	return f'<g id="{name}">{"".join(body)}</g>'


#============================================
def _state_key(model: svg_tools.chromosomes.topology.Chromatid, palette: dict[tuple[str, str], str]) -> tuple[str, ...]:
	return (_x_glyph('active-key', model, 345, 604, palette, expressed=True),
		_label(415, 612, 'Active X', 23), _x_glyph('inactive-key', model, 505, 604, palette, expressed=False),
		_label(635, 612, 'Inactive X (Barr body)', 23))


#============================================
def _write_inactivation(output_dir: pathlib.Path) -> None:
	first = svg_tools.chromosomes.topology.chromosome('X1', length=48, centromere=.28)
	second = svg_tools.chromosomes.topology.homolog(first, 'X2')
	homologs = (first, second)
	palette = {('X1', 'body'): '#B74300', ('X2', 'body'): '#076DAD'}
	body = [_label(135, 72, 'Zygote'), _label(135, 207, 'Early cleavage'),
		_label(135, 235, 'Both X chromosomes active', 20), _label(129, 366, 'Random X inactivation', 24),
		_label(121, 514, 'Somatic descendants', 21), _cell('zygote', 636, 64, homologs, palette)]
	for index, (x, silent) in enumerate(zip((336, 536, 736, 936), ('X1', 'X2', 'X1', 'X2'), strict=True)):
		body.extend((_line(636, 108, x, 169), _cell(f'cleavage-{index}', x, 212, homologs, palette),
			_line(x, 256, x, 315), _cell(f'inactivation-{index}', x, 358, homologs, palette, silent=silent)))
		for offset in (-50, 50):
			body.extend((_line(x, 402, x + offset, 463),
				_cell(f'descendant-{index}-{offset}', x + offset, 506, homologs, palette, silent=silent)))
	body.extend(_state_key(first, palette))
	body.extend((_label(190, 613, 'X\u2081', color=palette['X1', 'body']),
		_label(253, 613, 'X\u2082', color=palette['X2', 'body'])))
	drawing.write_svg(output_dir / 'x_inactivation_lineages.drawn.svg', 1050, 648,
		'Random X inactivation is inherited within cell lineages',
		'Both X chromosomes are active at early cleavage. Each somatic descendant retains the inactive X of its lineage.',
		''.join(body))


#============================================
def _write_calico(output_dir: pathlib.Path) -> None:
	orange = svg_tools.chromosomes.topology.chromosome('X-orange', length=48, centromere=.5, genes={'O': .78})
	black = svg_tools.chromosomes.topology.homolog(orange, 'X-black', alleles={'O': 'o'})
	palette = {('X-orange', 'body'): '#DA8A35', ('X-black', 'body'): '#29292D'}
	body = [_label(300, 37, 'Early embryo'), _label(300, 68, 'Both X-linked fur-color alleles active', 23),
		_cell('embryo', 300, 129, (orange, black), palette), _line(279, 169, 145, 280),
		_line(321, 169, 455, 280), _label(300, 258, 'Random X inactivation', 22),
		_cell('black-fur', 145, 324, (orange, black), palette, silent='X-orange'),
		_cell('orange-fur', 455, 324, (orange, black), palette, silent='X-black'),
		_label(145, 407, 'Black fur', 33), _label(455, 407, 'Orange fur', 33, color='#A84400'),
		_label(145, 443, 'Black-allele X active', 23), _label(145, 472, 'Orange-allele X inactive', 23),
		_label(455, 443, 'Orange-allele X active', 23), _label(455, 472, 'Black-allele X inactive', 23),
		_label(300, 524, 'Two cell populations in the adult cat', 28)]
	drawing.write_svg(output_dir / 'calico_x_lineages.drawn.svg', 600, 549,
		'Orange and black fur alleles in X-inactivation lineages',
		'Each adult patch has two X chromosomes. The active orange allele gives orange fur '
		'and the active black allele gives black fur.',
		''.join(body))


#============================================
def _write_par_crossover(output_dir: pathlib.Path) -> None:
	"""Draw the paired X and Y tips while validating their reciprocal exchange."""
	par_length, exchanged = 68, 43
	first = svg_tools.chromosomes.topology.chromosome(
		'X', length=326, centromere=0.41, regions=((0, 'PAR'), (par_length / 326, 'body'))
	)
	second = svg_tools.chromosomes.topology.chromosome(
		'Y', length=216, centromere=0.44, regions=((0, 'PAR'), (par_length / 216, 'body'))
	)
	x_tip, x_body = svg_tools.chromosomes.topology.split(first, exchanged / first.length)
	y_tip, y_body = svg_tools.chromosomes.topology.split(second, exchanged / second.length)
	products = (svg_tools.chromosomes.topology.join(y_tip, x_body), svg_tools.chromosomes.topology.join(x_tip, y_body))
	svg_tools.chromosomes.topology.validate_conservation((first, second), products)
	for product, tip_origin in zip(products, ('Y', 'X'), strict=True):
		if product.spans[0].source.id != tip_origin or len(product.junctions) != 1:
			raise ValueError('PAR crossover must exchange exactly the paired short-arm tips')
	palette = {('X', 'PAR'): '#E8D8EC', ('Y', 'PAR'): '#E8D8EC',
		('X', 'body'): '#CFE9BB', ('Y', 'body'): '#CFE9BB'}
	body = []
	for model, x, label in zip((first, second), (177.5, 417.5), ('X', 'Y'), strict=True):
		body.extend(
			(
				svg_tools.chromosomes.renderer.render_path(
					f'paired-{label}',
					model,
					f'M{x} 100 v{model.length}',
					width=65,
					palette=palette,
					texture=False,
					marker_size=(29, 54),
				).fragment,
				_label(x, 65, label, 32),
			)
		)
	body.extend(('<path d="M175 127 C265 127 325 155 420 155 M175 155 C265 155 325 127 420 127" '
		'fill="none" stroke="#823A70" stroke-width="4"/>',
		f'<path d="M131 100 H120 v{par_length} H131" fill="none" stroke="#823A70" stroke-width="2.6"/>',
		_label(325, 565, 'Crossover between pseudoautosomal regions', 25)))
	drawing.write_svg(output_dir / 'pseudoautosomal_crossover.drawn.svg', 650, 600,
		'X and Y exchange tips within a pseudoautosomal region',
		'X and Y pair at homologous tips on their short arms. The crossed lines mark a '
		'reciprocal crossover within the pseudoautosomal region.',
		''.join(body))


#============================================
def main(output_dir: pathlib.Path) -> None:
	"""Render dosage compensation figures from the editable source artwork."""
	output_dir.mkdir(parents=True, exist_ok=True)
	output = output_dir / 'dosage_compensation_summary.drawn.svg'
	shutil.copyfile(SOURCE_ARTWORK / output.name, output)
	refresh(output)
	_write_dosage_details(output, output_dir)
	_write_inactivation(output_dir)
	_write_calico(output_dir)
	_write_par_crossover(output_dir)


if __name__ == '__main__':
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('--output-dir', required=True, type=pathlib.Path)
	args = parser.parse_args()
	main(args.output_dir)

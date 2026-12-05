"""Draw original, sorting-focused chromosome panels for the teaching recipes."""

import pathlib

import svg_tools.chromosome_topology as topology
import svg_tools.chromosomes
import svg_tools.drawing
import svg_tools.parts


INK = '#344651'
TEAL = '#2587A6'
ORANGE = '#C86C3C'
CELL = '#F3F8F7'
CELL_STROKE = '#9ABAC2'
SPINDLE = '#93AFC0'


#============================================
def label(x: float, y: float, value: str, size: float, *, bold: bool = False,
	anchor: str = 'middle') -> str:
	"""Return an editable, high-legibility SVG label."""
	weight = ' font-weight="bold"' if bold else ''
	return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Atkinson Hyperlegible Next" '
		f'font-size="{size}" fill="{INK}"{weight}>{value}</text>')


#============================================
def frame(x: float, y: float, width: float, height: float, title: str, subtitle: str) -> str:
	"""Draw one self-contained panel with its own title and reading cue."""
	panel_id = title.lower().replace(' ', '-').replace('+', 'and')
	return (f'<g id="{panel_id}"><rect x="{x}" y="{y}" width="{width}" height="{height}" rx="24" '
		f'fill="#FFFFFF" stroke="#D4E3E7" stroke-width="3"/>{label(x + 28, y + 42, title, 30, bold=True, anchor="start")}'
		f'{label(x + 28, y + 76, subtitle, 20, anchor="start")}</g>')


#============================================
def cell(x: float, y: float, width: float, height: float, name: str) -> str:
	"""Draw an understated cell boundary around the chromosome geometry."""
	return (f'<g id="{name}"><rect x="{x}" y="{y}" width="{width}" height="{height}" '
		f'rx="{height / 2}" fill="{CELL}" stroke="{CELL_STROKE}" stroke-width="3"/></g>')


#============================================
def nucleus(x: float, y: float, radius: float, name: str) -> str:
	"""Draw a nuclear envelope only where it is biologically present."""
	return (f'<circle id="{name}" cx="{x}" cy="{y}" r="{radius}" fill="#FFFFFF" '
		f'stroke="#B7CAD2" stroke-width="3"/>')


#============================================
def fibers(left: tuple[float, float], right: tuple[float, float],
	left_targets: tuple[tuple[float, float], ...], right_targets: tuple[tuple[float, float], ...],
	name: str) -> str:
	"""Draw only the pole attachments supplied by the biological stage."""
	body = f'<g id="{name}" fill="none" stroke="{SPINDLE}" stroke-width="3" stroke-linecap="round">'
	for target in left_targets:
		body += f'<path d="M {left[0]} {left[1]} L {target[0]} {target[1]}"/>'
	for target in right_targets:
		body += f'<path d="M {right[0]} {right[1]} L {target[0]} {target[1]}"/>'
	body += f'<circle cx="{left[0]}" cy="{left[1]}" r="10" fill="{SPINDLE}" stroke="none"/>'
	body += f'<circle cx="{right[0]}" cy="{right[1]}" r="10" fill="{SPINDLE}" stroke="none"/></g>'
	return body


#============================================
def chromosome_models() -> tuple[
	topology.Chromatid, topology.Chromatid, topology.SisterPair, topology.SisterPair, dict[tuple[str, str], str],
]:
	"""Return one labelled homolog pair and their replicated sister pairs."""
	teal = topology.chromosome('teal-homolog', length=100, centromere=.5)
	orange = topology.homolog(teal, 'orange-homolog')
	return teal, orange, topology.replicate(teal), topology.replicate(orange), {
		('teal-homolog', 'body'): TEAL, ('orange-homolog', 'body'): ORANGE,
	}


#============================================
def render(name: str, model: topology.Chromatid | topology.SisterPair,
	start: tuple[float, float], end: tuple[float, float],
	palette: dict[tuple[str, str], str], *, width: float = 18) -> svg_tools.parts.SvgPart:
	"""Render shared editable chromosome geometry, retaining centromere anchors."""
	return svg_tools.chromosomes.render(name, model, points=(start, end), width=width,
		palette=palette, texture=False)


#============================================
def part(item: svg_tools.parts.SvgPart) -> str:
	"""Extract the serialised SVG fragment from a shared drawing part."""
	return item.fragment


#============================================
def mitosis_body() -> str:
	"""Return a four-stage mitosis schematic using one homolog pair throughout."""
	teal, orange, teal_pair, orange_pair, palette = chromosome_models()
	body = label(600, 48, 'Mitosis sorts sister chromatids into matching cells', 36, bold=True)
	body += label(600, 80, 'One teal and one orange homolog are followed through every panel.', 21)
	for x, y, title, subtitle in ((45, 120, 'Prophase', 'Duplicated chromosomes condense'),
		(630, 120, 'Metaphase', 'Centromeres share one plate'),
		(45, 515, 'Anaphase', 'Sisters move to opposite poles'),
		(630, 515, 'Telophase + cytokinesis', 'Nuclei reform; cells divide')):
		body += frame(x, y, 525, 350, title, subtitle)
	body += cell(98, 215, 420, 190, 'mitosis-prophase-cell') + nucleus(308, 310, 73, 'mitosis-prophase-nucleus')
	body += part(render('mitosis-prophase-teal', teal_pair, (252, 267), (252, 353), palette))
	body += part(render('mitosis-prophase-orange', orange_pair, (363, 267), (363, 353), palette))
	body += label(308, 438, 'Each chromosome has two sister chromatids.', 18)
	body += cell(683, 215, 420, 190, 'mitosis-metaphase-cell')
	body += '<path d="M 893 238 V 382" stroke="#738E9B" stroke-width="2" stroke-dasharray="7 7"/>'
	meta_teal = render('mitosis-metaphase-teal', teal_pair, (843, 270), (943, 270), palette)
	meta_orange = render('mitosis-metaphase-orange', orange_pair, (843, 350), (943, 350), palette)
	body += fibers((715, 310), (1070, 310), (meta_teal.anchors['centromere'], meta_orange.anchors['centromere']),
		(meta_teal.anchors['centromere'], meta_orange.anchors['centromere']), 'mitosis-metaphase-fibers')
	body += part(meta_teal) + part(meta_orange) + label(893, 438, 'dashed line = metaphase plate', 18)
	body += cell(98, 610, 420, 190, 'mitosis-anaphase-cell')
	left_teal = render('mitosis-anaphase-left-teal', teal, (198, 665), (198, 745), palette)
	left_orange = render('mitosis-anaphase-left-orange', orange, (270, 665), (270, 745), palette)
	right_teal = render('mitosis-anaphase-right-teal', teal, (347, 665), (347, 745), palette)
	right_orange = render('mitosis-anaphase-right-orange', orange, (419, 665), (419, 745), palette)
	body += fibers((126, 705), (490, 705), (left_teal.anchors['centromere'], left_orange.anchors['centromere']),
		(right_teal.anchors['centromere'], right_orange.anchors['centromere']), 'mitosis-anaphase-fibers')
	body += ''.join(part(item) for item in (left_teal, left_orange, right_teal, right_orange))
	body += label(308, 833, 'Each pole receives one copy of each chromosome.', 18)
	body += cell(684, 610, 185, 190, 'mitosis-daughter-left-cell')
	body += cell(917, 610, 185, 190, 'mitosis-daughter-right-cell')
	for x, suffix in ((776, 'left'), (1009, 'right')):
		body += nucleus(x, 705, 62, f'mitosis-daughter-{suffix}-nucleus')
		body += part(render(f'mitosis-daughter-{suffix}-teal', teal, (x - 22, 670), (x - 22, 740), palette, width=15))
		body += part(render(f'mitosis-daughter-{suffix}-orange', orange, (x + 22, 670), (x + 22, 740), palette, width=15))
	body += label(893, 833, 'Two matching daughter cells', 18)
	return body


#============================================
def meiosis_body() -> str:
	"""Return a six-stage, two-column sorting schematic of meiosis."""
	teal, orange, teal_pair, orange_pair, palette = chromosome_models()
	body = label(600, 48, 'Meiosis sorts one homolog pair into four haploid products', 35, bold=True)
	body += label(600, 80, 'Teal and orange are one homolog pair. This figure focuses on chromosome sorting.', 20)
	for x, y, title, subtitle in ((45, 120, 'Prophase I', 'Homologs pair'),
		(630, 120, 'Metaphase I', 'Homologs face opposite poles'),
		(45, 555, 'After meiosis I', 'One homolog per cell; sisters stay joined'),
		(630, 555, 'Metaphase II', 'Sister chromatids prepare to separate'),
		(45, 990, 'Anaphase II', 'Sisters separate in each cell'),
		(630, 990, 'Four products', 'Each product is haploid')):
		body += frame(x, y, 525, 385, title, subtitle)
	body += cell(110, 225, 395, 195, 'meiosis-prophase-one-cell')
	body += part(render('meiosis-prophase-one-teal', teal_pair, (250, 268), (250, 372), palette))
	body += part(render('meiosis-prophase-one-orange', orange_pair, (364, 268), (364, 372), palette))
	body += label(308, 454, 'Homologs are adjacent; sister pairs are still intact.', 18)
	body += cell(695, 225, 395, 195, 'meiosis-metaphase-one-cell')
	meta_teal = render('meiosis-metaphase-one-teal', teal_pair, (793, 323), (865, 323), palette)
	meta_orange = render('meiosis-metaphase-one-orange', orange_pair, (920, 323), (992, 323), palette)
	body += '<path d="M 893 248 V 398" stroke="#738E9B" stroke-width="2" stroke-dasharray="7 7"/>'
	body += fibers((725, 323), (1060, 323), (meta_teal.anchors['centromere'],),
		(meta_orange.anchors['centromere'],), 'meiosis-metaphase-one-fibers')
	body += part(meta_teal) + part(meta_orange) + label(893, 454, 'Each homolog attaches to its own pole.', 18)
	for x, model, color_name in ((173, teal_pair, 'teal'), (392, orange_pair, 'orange')):
		body += cell(x - 76, 670, 152, 170, f'meiosis-one-{color_name}-cell')
		body += part(render(f'meiosis-one-{color_name}-pair', model, (x, 710), (x, 800), palette))
	body += label(308, 873, 'Chromosome number is halved; no DNA replication follows.', 18)
	for x, model, color_name in ((755, teal_pair, 'teal'), (1030, orange_pair, 'orange')):
		body += cell(x - 92, 670, 184, 170, f'meiosis-two-{color_name}-cell')
		model_part = render(f'meiosis-two-{color_name}-pair', model, (x - 42, 754), (x + 42, 754), palette)
		center = (model_part.anchors['centromere'],)
		body += fibers((x - 72, 754), (x + 72, 754), center, center, f'meiosis-two-{color_name}-fibers')
		body += part(model_part)
	body += label(893, 873, 'The two cells divide independently.', 18)
	for x, model, color_name in ((173, teal, 'teal'), (392, orange, 'orange')):
		body += cell(x - 76, 1105, 152, 170, f'anaphase-two-{color_name}-cell')
		left = render(f'anaphase-two-{color_name}-left', model, (x - 43, 1143), (x - 43, 1228), palette, width=14)
		right = render(f'anaphase-two-{color_name}-right', model, (x + 43, 1143), (x + 43, 1228), palette, width=14)
		body += fibers((x - 63, 1185), (x + 63, 1185), (left.anchors['centromere'],),
			(right.anchors['centromere'],), f'anaphase-two-{color_name}-fibers')
		body += part(left) + part(right)
	body += label(308, 1308, 'Each original sister pair sends one chromatid to each pole.', 18)
	for x, model, suffix in ((720, teal, 'one'), (838, teal, 'two'), (956, orange, 'three'), (1074, orange, 'four')):
		body += cell(x - 47, 1140, 94, 135, f'meiosis-product-{suffix}')
		body += part(render(f'meiosis-product-{suffix}-chromatid', model, (x, 1167), (x, 1248), palette, width=13))
	body += label(893, 1308, 'Four products: two teal and two orange in this example.', 18)
	body += label(600, 1438, 'This panel follows chromosome sorting. See the crossover figure for exchange.', 18)
	return body


#============================================
def write_mitosis(path: pathlib.Path) -> None:
	"""Write the original mitosis panel to the requested path."""
	svg_tools.drawing.write_svg(path, 1200, 880, 'Mitosis chromosome sorting',
		'Four panels follow one homolog pair through prophase, metaphase, anaphase, and telophase with cytokinesis.',
		mitosis_body())


#============================================
def write_meiosis(path: pathlib.Path) -> None:
	"""Write the original meiosis panel to the requested path."""
	svg_tools.drawing.write_svg(path, 1200, 1475, 'Meiosis chromosome sorting',
		'Six panels follow one homolog pair through meiosis I and meiosis II to four haploid products. '
		'The crossover figure shows an exchange.', meiosis_body())

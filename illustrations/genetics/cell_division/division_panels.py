"""Draw independent chromosome-sorting stages for teaching layouts."""

import pathlib

import svg_tools.annotations
import svg_tools.chromosome_topology as topology
import svg_tools.chromosomes
import svg_tools.drawing
import svg_tools.parts
import svg_tools.text


INK = '#344651'
TEAL = '#2587A6'
ORANGE = '#C86C3C'
CELL = '#F3F8F7'
CELL_STROKE = '#9ABAC2'
SPINDLE = '#93AFC0'
STAGE_WIDTH, STAGE_HEIGHT = 500, 320


def cell(x: float, y: float, width: float, height: float, name: str) -> str:
	"""Draw an understated cell boundary where it is biologically useful."""
	return (f'<rect id="{name}" x="{x}" y="{y}" width="{width}" height="{height}" '
		f'rx="{height / 2}" fill="{CELL}" stroke="{CELL_STROKE}" stroke-width="3"/>')


def nucleus(x: float, y: float, radius: float, name: str) -> str:
	"""Draw a nuclear envelope only where it is biologically present."""
	return (f'<circle id="{name}" cx="{x}" cy="{y}" r="{radius}" fill="#FFFFFF" '
		f'stroke="#B7CAD2" stroke-width="3"/>')


def fibers(left: tuple[float, float], right: tuple[float, float],
	left_targets: tuple[tuple[float, float], ...], right_targets: tuple[tuple[float, float], ...], name: str) -> str:
	"""Draw spindle attachments supplied by the biological stage."""
	body = f'<g id="{name}" fill="none" stroke="{SPINDLE}" stroke-width="3" stroke-linecap="round">'
	for target in left_targets:
		body += f'<path d="M {left[0]} {left[1]} L {target[0]} {target[1]}"/>'
	for target in right_targets:
		body += f'<path d="M {right[0]} {right[1]} L {target[0]} {target[1]}"/>'
	return (body + f'<circle cx="{left[0]}" cy="{left[1]}" r="10" fill="{SPINDLE}" stroke="none"/>'
		f'<circle cx="{right[0]}" cy="{right[1]}" r="10" fill="{SPINDLE}" stroke="none"/></g>')


def callout(x: float, y: float, text: str, target: tuple[float, float],
	*other_targets: tuple[float, float]) -> str:
	"""Point from a measured label bubble to one or more features."""
	size = 24
	left, _, right, _ = svg_tools.text.measure_text(text, size=size, bold=True)
	bubble = svg_tools.annotations.box([svg_tools.text.TextRun(text, bold=True)],
		(right - left)*1.23 + 8, 38, '#FFFFFF', font_size=size, stroke=INK, stroke_width=1.6)
	bubble = svg_tools.parts.transform(bubble, x=x, y=y)
	left, top, right, bottom = bubble.bounds
	if left < 0 or top < 0 or right > STAGE_WIDTH or bottom > STAGE_HEIGHT:
		raise ValueError(f'Callout {text!r} extends outside the stage')
	arrows = []
	for point in (target, *other_targets):
		edge = bubble.anchors['bottom' if point[1] > y else 'top']
		arrow = svg_tools.annotations.connector([edge, point], color='#526E76', stroke_width=2.2, head_size=8)
		arrows.append(arrow.fragment)
	fragment = ''.join(arrows) + bubble.fragment
	return fragment


def chromosome_models() -> tuple[
	topology.Chromatid, topology.Chromatid, topology.SisterPair, topology.SisterPair, dict[tuple[str, str], str],
]:
	"""Return one homolog pair and their replicated sister pairs."""
	teal = topology.chromosome('teal-homolog', length=100, centromere=.5)
	orange = topology.homolog(teal, 'orange-homolog')
	return teal, orange, topology.replicate(teal), topology.replicate(orange), {
		('teal-homolog', 'body'): TEAL, ('orange-homolog', 'body'): ORANGE,
	}


def render(name: str, model: topology.Chromatid | topology.SisterPair, start: tuple[float, float],
	end: tuple[float, float], palette: dict[tuple[str, str], str], *, width: float = 18) -> svg_tools.parts.SvgPart:
	"""Render shared editable chromosome geometry, retaining centromere anchors."""
	return svg_tools.chromosomes.render(name, model, points=(start, end), width=width,
		palette=palette, texture=False)


def part(item: svg_tools.parts.SvgPart) -> str:
	"""Extract serialized SVG markup from a shared drawing part."""
	return item.fragment


def write_stage(path: pathlib.Path, title: str, description: str, body: str) -> pathlib.Path:
	"""Write standalone stage artwork and its accessibility metadata."""
	svg_tools.drawing.write_svg(path, STAGE_WIDTH, STAGE_HEIGHT, title, description, body)
	return path


def mitosis_prophase(path: pathlib.Path) -> pathlib.Path:
	"""Write condensed replicated homologs inside a dissolving nucleus."""
	_, _, teal_pair, orange_pair, palette = chromosome_models()
	body = cell(45, 48, 410, 208, 'prophase-cell') + nucleus(250, 152, 90, 'prophase-nucleus')
	teal = render('prophase-teal', teal_pair, (204, 105), (204, 199), palette)
	orange = render('prophase-orange', orange_pair, (296, 105), (296, 199), palette)
	body += part(teal) + part(orange)
	body += callout(250, 24, 'nuclear envelope', (250, 62))
	body += callout(204, 292, 'sister chromatids', teal.anchors['first.end'], teal.anchors['second.end'])
	return write_stage(path, 'Mitosis prophase',
		'Two replicated homologs condense within a dissolving nucleus.', body)


def mitosis_metaphase(path: pathlib.Path) -> pathlib.Path:
	"""Write replicated chromosomes aligned at one metaphase plate."""
	_, _, teal_pair, orange_pair, palette = chromosome_models()
	body = cell(40, 48, 420, 208, 'metaphase-cell')
	body += '<path d="M 250 72 V 232" stroke="#738E9B" stroke-width="2" stroke-dasharray="7 7"/>'
	left, right = (72, 152), (428, 152)
	blue = render('metaphase-teal', teal_pair, (205, 120), (295, 120), palette)
	orange_part = render('metaphase-orange', orange_pair, (205, 184), (295, 184), palette)
	body += fibers(left, right, (blue.anchors['centromere'], orange_part.anchors['centromere']),
		(blue.anchors['centromere'], orange_part.anchors['centromere']), 'metaphase-spindle')
	body += part(blue) + part(orange_part)
	body += callout(92, 24, 'spindle pole', left)
	body += callout(250, 292, 'metaphase plate', (250, 230))
	return write_stage(path, 'Mitosis metaphase',
		'Replicated chromosomes align at one metaphase plate, attached to opposite spindle poles.', body)


def mitosis_anaphase(path: pathlib.Path) -> pathlib.Path:
	"""Write sister chromatids moving to opposite poles."""
	teal, orange, _, _, palette = chromosome_models()
	body = cell(40, 48, 420, 208, 'anaphase-cell')
	parts = tuple(render(name, model, start, end, palette, width=16) for name, model, start, end in (
		('anaphase-left-teal', teal, (160, 108), (160, 196)),
		('anaphase-left-orange', orange, (220, 108), (220, 196)),
		('anaphase-right-teal', teal, (280, 108), (280, 196)),
		('anaphase-right-orange', orange, (340, 108), (340, 196)),
	))
	body += fibers((72, 152), (428, 152), tuple(item.anchors['centromere'] for item in parts[:2]),
		tuple(item.anchors['centromere'] for item in parts[2:]), 'anaphase-spindle')
	body += ''.join(part(item) for item in parts)
	body += callout(116, 24, 'spindle fibers', (120, 152))
	body += callout(160, 292, 'daughter chromosome', parts[0].anchors['end'])
	return write_stage(path, 'Mitosis anaphase',
		'Each former sister chromatid moves toward an opposite spindle pole.', body)


def mitosis_telophase(path: pathlib.Path) -> pathlib.Path:
	"""Write two daughter nuclei with matching chromosome sets."""
	teal, orange, _, _, palette = chromosome_models()
	body = cell(45, 55, 175, 195, 'left-daughter-cell') + cell(280, 55, 175, 195, 'right-daughter-cell')
	for x, name in ((132, 'left'), (368, 'right')):
		body += nucleus(x, 152, 61, f'{name}-daughter-nucleus')
		body += part(render(f'{name}-daughter-teal', teal, (x - 22, 113), (x - 22, 190), palette, width=15))
		body += part(render(f'{name}-daughter-orange', orange, (x + 22, 113), (x + 22, 190), palette, width=15))
	body += callout(132, 24, 'daughter nucleus', (132, 91))
	body += callout(368, 292, 'daughter cell', (368, 250))
	return write_stage(path, 'Mitosis telophase and cytokinesis',
		'Each daughter nucleus receives the same one-teal, one-orange chromosome set.', body)


def meiosis_prophase_i(path: pathlib.Path) -> pathlib.Path:
	"""Write one homolog pair with sisters still joined."""
	_, _, teal_pair, orange_pair, palette = chromosome_models()
	body = cell(45, 48, 410, 208, 'prophase-one-cell')
	teal = render('prophase-one-teal', teal_pair, (196, 105), (196, 199), palette)
	orange = render('prophase-one-orange', orange_pair, (305, 105), (305, 199), palette)
	body += part(teal) + part(orange)
	body += callout(250, 24, 'homologs', teal.anchors['start'], orange.anchors['start'])
	body += callout(196, 292, 'sister chromatids', teal.anchors['first.end'], teal.anchors['second.end'])
	return write_stage(path, 'Meiosis prophase I',
		'One teal and one orange homolog pair while each still has two sister chromatids.', body)


def meiosis_metaphase_i(path: pathlib.Path) -> pathlib.Path:
	"""Write homologs oriented toward opposite poles in one cell."""
	_, _, teal_pair, orange_pair, palette = chromosome_models()
	body = cell(40, 48, 420, 208, 'metaphase-one-cell')
	body += '<path d="M 250 72 V 232" stroke="#738E9B" stroke-width="2" stroke-dasharray="7 7"/>'
	blue = render('metaphase-one-teal', teal_pair, (148, 120), (220, 120), palette)
	orange_part = render('metaphase-one-orange', orange_pair, (280, 184), (352, 184), palette)
	body += fibers((72, 152), (428, 152), (blue.anchors['centromere'],),
		(orange_part.anchors['centromere'],), 'metaphase-one-spindle')
	body += part(blue) + part(orange_part)
	body += callout(184, 24, 'one homolog', blue.anchors['centromere'])
	body += callout(250, 292, 'metaphase plate', (250, 230))
	return write_stage(path, 'Meiosis metaphase I',
		'Paired homologs attach toward opposite spindle poles while sister chromatids remain together.', body)


def meiosis_after_i(path: pathlib.Path) -> pathlib.Path:
	"""Write the two haploid cells made by homolog separation."""
	_, _, teal_pair, orange_pair, palette = chromosome_models()
	body = cell(55, 55, 160, 195, 'after-one-teal-cell') + cell(285, 55, 160, 195, 'after-one-orange-cell')
	teal = render('after-one-teal', teal_pair, (135, 106), (135, 200), palette)
	orange = render('after-one-orange', orange_pair, (365, 106), (365, 200), palette)
	body += part(teal) + part(orange)
	body += callout(365, 24, 'haploid cell', (365, 55))
	body += callout(135, 292, 'joined sisters', teal.anchors['centromere'])
	return write_stage(path, 'After meiosis I',
		'Each haploid cell has one homolog whose sister chromatids remain joined.', body)


def meiosis_metaphase_ii(path: pathlib.Path) -> pathlib.Path:
	"""Write two cells aligning sister pairs for the second division."""
	_, _, teal_pair, orange_pair, palette = chromosome_models()
	body = cell(40, 55, 185, 195, 'metaphase-two-teal-cell') + cell(275, 55, 185, 195, 'metaphase-two-orange-cell')
	for x, model, name in ((132, teal_pair, 'teal'), (368, orange_pair, 'orange')):
		body += svg_tools.drawing.line(x, 81, x, 223, color='#738E9B', width=2, dash='7 7')
		item = render(f'metaphase-two-{name}', model, (x - 42, 152), (x + 42, 152), palette)
		body += fibers((x - 68, 152), (x + 68, 152), (item.anchors['centromere'],),
			(item.anchors['centromere'],), f'metaphase-two-{name}-spindle') + part(item)
	body += callout(368, 24, 'sister pair', (368, 133))
	body += callout(132, 292, 'metaphase plate', (132, 223))
	return write_stage(path, 'Meiosis metaphase II',
		'Each haploid cell aligns its sister chromatids independently for the second division.', body)


def meiosis_anaphase_ii(path: pathlib.Path) -> pathlib.Path:
	"""Write sister chromatids separating in both haploid cells."""
	teal, orange, _, _, palette = chromosome_models()
	body = cell(40, 55, 185, 195, 'anaphase-two-teal-cell') + cell(275, 55, 185, 195, 'anaphase-two-orange-cell')
	for x, model, name in ((132, teal, 'teal'), (368, orange, 'orange')):
		left = render(f'anaphase-two-{name}-left', model, (x - 43, 108), (x - 43, 196), palette, width=14)
		right = render(f'anaphase-two-{name}-right', model, (x + 43, 108), (x + 43, 196), palette, width=14)
		body += fibers((x - 64, 152), (x + 64, 152), (left.anchors['centromere'],),
			(right.anchors['centromere'],), f'anaphase-two-{name}-spindle') + part(left) + part(right)
	body += callout(132, 24, 'separated sisters', (89, 108), (175, 108))
	body += callout(408, 292, 'spindle pole', (432, 152))
	return write_stage(path, 'Meiosis anaphase II',
		'Sister chromatids move to opposite poles within both haploid cells.', body)


def meiosis_products(path: pathlib.Path) -> pathlib.Path:
	"""Write four haploid products with one chromatid each."""
	teal, orange, _, _, palette = chromosome_models()
	body = ''
	for x, model, name in ((90, teal, 'one'), (195, teal, 'two'), (305, orange, 'three'), (410, orange, 'four')):
		body += cell(x - 42, 58, 84, 190, f'product-{name}-cell')
		body += part(render(f'product-{name}', model, (x, 108), (x, 200), palette, width=14))
	body += callout(120, 24, 'haploid product', (90, 58))
	body += callout(195, 292, 'one chromatid', (195, 186))
	return write_stage(path, 'Meiosis products',
		'Four haploid products each contain one chromatid in this no-crossover sorting example.', body)


def write_mitosis_stages(output_dir: pathlib.Path) -> tuple[pathlib.Path, ...]:
	"""Write mitosis stages in biological order for a page or slide owner to arrange."""
	output_dir.mkdir(parents=True, exist_ok=True)
	builders = (('prophase.drawn.svg', mitosis_prophase), ('metaphase.drawn.svg', mitosis_metaphase),
		('anaphase.drawn.svg', mitosis_anaphase), ('telophase.drawn.svg', mitosis_telophase))
	return tuple(builder(output_dir / name) for name, builder in builders)


def write_meiosis_stages(output_dir: pathlib.Path) -> tuple[pathlib.Path, ...]:
	"""Write meiosis stages in biological order for a page or slide owner to arrange."""
	output_dir.mkdir(parents=True, exist_ok=True)
	builders = (('prophase_i.drawn.svg', meiosis_prophase_i), ('metaphase_i.drawn.svg', meiosis_metaphase_i),
		('after_meiosis_i.drawn.svg', meiosis_after_i), ('metaphase_ii.drawn.svg', meiosis_metaphase_ii),
		('anaphase_ii.drawn.svg', meiosis_anaphase_ii), ('products.drawn.svg', meiosis_products))
	return tuple(builder(output_dir / name) for name, builder in builders)

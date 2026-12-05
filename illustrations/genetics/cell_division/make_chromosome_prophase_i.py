#!/usr/bin/env python3
"""Draw an original five-stage prophase I teaching schematic."""
import argparse
import pathlib

import lxml.etree
import svg_tools._xml
import svg_tools.chromosome_topology as topology
import svg_tools.chromosomes
import svg_tools.drawing


INK = '#263B43'
BLUE = '#167C9A'
ORANGE = '#C86A35'
CELL = '#F2F7F7'
FRAME = '#D5E4E5'
WIDTH = 1100
HEIGHT = 1560


#============================================
def label(x: float, y: float, value: str, size: float, *, bold: bool = False,
	anchor: str = 'middle') -> str:
	"""Return an editable Atkinson Hyperlegible label."""
	weight = ' font-weight="700"' if bold else ''
	return (
		f'<text x="{x:g}" y="{y:g}" text-anchor="{anchor}" '
		f'font-family="Atkinson Hyperlegible Next, sans-serif" font-size="{size:g}" '
		f'fill="{INK}"{weight}>{value}</text>'
	)


#============================================
def panel(y: float, stage: str, number: int) -> str:
	"""Make a numbered panel with an intentionally calm cell boundary."""
	return (
		f'<g id="{stage.lower()}-stage">'
		f'<rect x="42" y="{y:g}" width="1016" height="282" rx="30" fill="#FFFFFF" '
		f'stroke="{FRAME}" stroke-width="3"/>'
		f'<circle cx="84" cy="{y + 43:g}" r="21" fill="{INK}"/>'
		f'<text x="84" y="{y + 51:g}" text-anchor="middle" '
		f'font-family="Atkinson Hyperlegible Next, sans-serif" font-size="22" fill="white">{number}</text>'
		+ label(123, y + 51, stage, 31, bold=True, anchor='start')
		+ f'<rect x="76" y="{y + 101:g}" width="948" height="145" rx="72" fill="{CELL}" '
		f'stroke="#A8C4CA" stroke-width="2"/>'
		'</g>'
	)


#============================================
def palette_for(*models: topology.Chromatid) -> dict[tuple[str, str], str]:
	"""Return the source-region colors used by a set of chromosome models."""
	colors = {}
	for model in models:
		for span in model.spans:
			colors[(span.source.id, 'body')] = BLUE if span.source.id == 'blue' else ORANGE
	return colors


#============================================
def draw_sisters(name: str, pair: topology.SisterPair, points: tuple[tuple[float, float], ...],
	*, thickness: float = 14) -> str:
	"""Render one duplicated homolog on a planned, editable centerline."""
	return svg_tools.chromosomes.render(
		name, pair, points=points, width=thickness, palette=palette_for(pair.first),
		texture=False,
	).fragment


#============================================
def draw_chromatid(name: str, model: topology.Chromatid,
	points: tuple[tuple[float, float], ...], *, thickness: float = 13) -> str:
	"""Render a single chromatid, retaining source provenance at an exchange."""
	return svg_tools.chromosomes.render(
		name, model, points=points, width=thickness, palette=palette_for(model),
		texture=False,
	).fragment


#============================================
def draw_chromatid_path(name: str, model: topology.Chromatid, path_d: str,
	*, thickness: float = 13) -> str:
	"""Render a chromatid on the exact authored path used by this teaching pose."""
	return svg_tools.chromosomes.render_path(
		name, model, path_d, width=thickness, palette=palette_for(model), texture=False,
	).fragment


#============================================
def recombinants(blue: topology.Chromatid,
	orange: topology.Chromatid) -> tuple[topology.Chromatid, topology.Chromatid]:
	"""Exchange distal material between two nonsister chromatids after their centromeres."""
	blue_left, blue_right = topology.split(blue, .62)
	orange_left, orange_right = topology.split(orange, .62)
	blue_orange = topology.join(blue_left, orange_right)
	orange_blue = topology.join(orange_left, blue_right)
	topology.validate_conservation((blue, orange), (blue_orange, orange_blue))
	return blue_orange, orange_blue


#============================================
def build(output: pathlib.Path, *, stage_slice: str = 'all') -> None:
	"""Write the standalone figure to *output*."""
	if stage_slice not in {'all', 'early', 'late'}:
		raise ValueError("stage_slice must be 'all', 'early', or 'late'")
	blue = topology.chromosome('blue', length=150, centromere=.48)
	orange = topology.homolog(blue, 'orange')
	blue_pair = topology.replicate(blue)
	orange_pair = topology.replicate(orange)
	blue_orange, orange_blue = recombinants(blue_pair.first, orange_pair.first)

	body = '<g id="key">'
	body += '<path d="M 80 113 H 112" stroke="#167C9A" stroke-width="13" stroke-linecap="round"/>'
	body += label(123, 119, 'one homolog', 17, anchor='start')
	body += '<path d="M 324 113 H 356" stroke="#C86A35" stroke-width="13" stroke-linecap="round"/>'
	body += label(367, 119, 'other homolog', 17, anchor='start')
	body += '<rect x="612" y="103" width="25" height="18" rx="7" fill="#E5EFF2" stroke="#263B43" stroke-width="1"/>'
	body += label(648, 119, 'centromere', 17, anchor='start')
	body += label(1018, 119, 'paired strands = sisters', 17, anchor='end')
	body += '</g>'

	stages = ((150, 'Leptotene'), (450, 'Zygotene'), (750, 'Pachytene'),
		(1050, 'Diplotene'), (1350, 'Diakinesis'))
	for number, (y, stage) in enumerate(stages, start=1):
		body += panel(y, stage, number)

	# Leptotene: long, independently condensed duplicated homologs.
	body += '<g id="leptotene-chromosomes">'
	body += draw_chromatid_path('leptotene-blue-first', blue_pair.first,
		'M 354 373 C 330 334, 336 305, 357 274', thickness=12)
	body += draw_chromatid_path('leptotene-blue-second', blue_pair.second,
		'M 371 373 C 347 334, 353 305, 374 274', thickness=12)
	body += draw_chromatid_path('leptotene-orange-first', orange_pair.first,
		'M 699 373 C 723 334, 717 305, 696 274', thickness=12)
	body += draw_chromatid_path('leptotene-orange-second', orange_pair.second,
		'M 716 373 C 740 334, 734 305, 713 274', thickness=12)
	body += '</g>'

	# Zygotene: tips approach first, while lower regions remain separate.
	body += '<g id="zygotene-synapsis">'
	body += (
		'<path d="M 534 569 C 544 562, 556 562, 566 569" fill="none" '
		'stroke="#BFD2D5" stroke-width="15" stroke-linecap="round"/>'
	)
	body += draw_chromatid_path('zygotene-blue-first', blue_pair.first,
		'M 397 673 C 432 631, 480 590, 543 569', thickness=13)
	body += draw_chromatid_path('zygotene-blue-second', blue_pair.second,
		'M 414 677 C 449 636, 493 599, 551 577', thickness=13)
	body += draw_chromatid_path('zygotene-orange-first', orange_pair.first,
		'M 703 673 C 668 631, 620 590, 557 569', thickness=13)
	body += draw_chromatid_path('zygotene-orange-second', orange_pair.second,
		'M 686 677 C 651 636, 607 599, 549 577', thickness=13)
	body += '</g>'

	# Pachytene: four chromatids, with a material-conserving exchange in the two inner chromatids.
	body += '<g id="pachytene-tetrad">'
	body += (
		'<path d="M 488 964 C 508 933, 508 892, 488 864" fill="none" stroke="#B9CCD0" '
		'stroke-width="46" stroke-linecap="round"/>'
	)
	body += draw_chromatid_path('pachytene-blue-outer', blue_pair.second,
		'M 455 966 C 451 930, 451 900, 455 866')
	body += draw_chromatid_path('pachytene-blue-orange', blue_orange,
		'M 488 966 C 492 930, 492 900, 488 866')
	body += draw_chromatid_path('pachytene-orange-blue', orange_blue,
		'M 522 966 C 518 930, 518 900, 522 866')
	body += draw_chromatid_path('pachytene-orange-outer', orange_pair.second,
		'M 555 966 C 559 930, 559 900, 555 866')
	body += '<path d="M 490 906 C 501 891, 509 891, 520 906" fill="none" stroke="#FFFFFF" stroke-width="5"/>'
	body += label(715, 873, 'synaptonemal', 16, anchor='start')
	body += label(715, 893, 'complex (simplified)', 16, anchor='start')
	body += '<path d="M 680 918 H 545" stroke="#526E76" stroke-width="2" marker-end="url(#prophase-arrow)"/>'
	body += label(715, 924, 'exchange between', 16, anchor='start')
	body += label(715, 944, 'nonsister chromatids', 16, anchor='start')
	body += '</g>'

	# Diplotene: homologs pull apart but are physically retained at the exchange point.
	body += '<g id="diplotene-chiasma">'
	body += draw_chromatid_path('diplotene-blue-outer', blue_pair.second,
		'M 362 1277 C 406 1235, 432 1206, 468 1178', thickness=15)
	body += draw_chromatid_path('diplotene-blue-orange', blue_orange,
		'M 396 1278 C 448 1236, 496 1228, 585 1188', thickness=15)
	body += draw_chromatid_path('diplotene-orange-blue', orange_blue,
		'M 704 1278 C 652 1236, 604 1228, 515 1188', thickness=15)
	body += draw_chromatid_path('diplotene-orange-outer', orange_pair.second,
		'M 738 1277 C 694 1235, 668 1206, 632 1178', thickness=15)
	body += '<circle cx="550" cy="1212" r="15" fill="none" stroke="#76538D" stroke-width="5"/>'
	body += '<path d="M 690 1212 H 568" stroke="#526E76" stroke-width="2" marker-end="url(#prophase-arrow)"/>'
	body += label(714, 1220, 'chiasma', 18, anchor='start')
	body += '</g>'

	# Diakinesis: shorter, thicker sister pairs still linked at a single visible chiasma.
	body += '<g id="diakinesis-bivalent">'
	body += draw_chromatid_path('diakinesis-blue-outer', blue_pair.second,
		'M 401 1582 C 450 1550, 476 1514, 510 1486', thickness=20)
	body += draw_chromatid_path('diakinesis-blue-orange', blue_orange,
		'M 440 1585 C 484 1557, 520 1549, 575 1510', thickness=20)
	body += draw_chromatid_path('diakinesis-orange-blue', orange_blue,
		'M 660 1585 C 616 1557, 580 1549, 525 1510', thickness=20)
	body += draw_chromatid_path('diakinesis-orange-outer', orange_pair.second,
		'M 699 1582 C 650 1550, 624 1514, 590 1486', thickness=20)
	body += '<circle cx="550" cy="1536" r="15" fill="none" stroke="#76538D" stroke-width="5"/>'
	body += '</g>'

	body += ('<defs><marker id="prophase-arrow" markerWidth="9" markerHeight="9" refX="7" refY="4.5" '
		'orient="auto"><path d="M 0 0 L 8 4.5 L 0 9 Z" fill="#526E76"/></marker></defs>')
	description = (
		'Original teaching schematic of one replicated homolog pair across leptotene, zygotene, '
		'pachytene, diplotene, and diakinesis. Teal and orange distinguish homologs; paired '
		'strands show sisters; pale collars show centromeres and purple rings show chiasmata.'
	)
	if stage_slice == 'all':
		body = f'<g transform="translate(0 -95)">{body}</g>'
	svg_tools.drawing.write_svg(output, WIDTH, HEIGHT, 'Five substages of prophase I', description, body)
	if stage_slice != 'all':
		write_stage_slice(output, stage_slice)


#============================================
def write_stage_slice(output: pathlib.Path, stage_slice: str) -> None:
	"""Keep either early or late stage pair in a compact review-ready SVG."""
	selected = {'early': ('leptotene', 'zygotene'), 'late': ('diplotene', 'diakinesis')}[stage_slice]
	stage_names = {'early': 'leptotene and zygotene', 'late': 'diplotene and diakinesis'}
	root = svg_tools._xml.read(output)
	for child in list(root):
		identifier = child.get('id', '')
		stage = identifier.split('-', 1)[0]
		if stage in {'leptotene', 'zygotene', 'pachytene', 'diplotene', 'diakinesis'} and stage not in selected:
			root.remove(child)
	shift = 0 if stage_slice == 'early' else -900
	for child in root:
		if child.get('id', '').split('-', 1)[0] in selected:
			child.set('transform', f'translate(0 {shift})')
	root.set('height', '655')
	root.set('viewBox', '0 95 1100 655')
	root.find('{http://www.w3.org/2000/svg}title').text = f'Prophase I {stage_slice} substages'
	root.find('{http://www.w3.org/2000/svg}desc').text = (
		f'Original teaching schematic of the prophase I substages {stage_names[stage_slice]}. '
		'Teal and orange distinguish homologs; paired strands show sisters.'
	)
	output.write_bytes(lxml.etree.tostring(svg_tools.drawing.svg_root(root), encoding='ascii'))


#============================================
def main() -> None:
	"""Parse the output location and render the figure."""
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('--output-dir', type=pathlib.Path, required=True)
	parser.add_argument('--stages', choices=('all', 'early', 'late'), default='all')
	args = parser.parse_args()
	args.output_dir.mkdir(parents=True, exist_ok=True)
	build(args.output_dir / 'prophase_i.drawn.svg', stage_slice=args.stages)


if __name__ == '__main__':
	main()

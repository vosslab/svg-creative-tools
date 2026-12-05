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
HEIGHT = 1660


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
def panel(y: float, stage: str, subtitle: str, number: int) -> str:
	"""Make a numbered panel with an intentionally calm cell boundary."""
	return (
		f'<g id="{stage.lower()}-stage">'
		f'<rect x="42" y="{y:g}" width="1016" height="282" rx="30" fill="#FFFFFF" '
		f'stroke="{FRAME}" stroke-width="3"/>'
		f'<circle cx="84" cy="{y + 43:g}" r="21" fill="{INK}"/>'
		f'<text x="84" y="{y + 51:g}" text-anchor="middle" '
		f'font-family="Atkinson Hyperlegible Next, sans-serif" font-size="22" fill="white">{number}</text>'
		+ label(123, y + 51, stage, 31, bold=True, anchor='start')
		+ label(123, y + 80, subtitle, 19, anchor='start')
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
def recombinants(blue: topology.Chromatid, orange: topology.Chromatid) -> tuple[topology.Chromatid, topology.Chromatid]:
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

	body = '<rect width="1100" height="1660" fill="#FFFFFF"/>'
	body += label(550, 54, 'Prophase I: one homolog pair becomes a connected bivalent', 34, bold=True)
	body += label(550, 84, 'Sister chromatids were made before meiosis. This is a simplified, not-to-scale teaching diagram.', 19)
	body += '<g id="key">'
	body += '<path d="M 80 113 H 112" stroke="#167C9A" stroke-width="13" stroke-linecap="round"/>'
	body += label(123, 119, 'one homolog', 17, anchor='start')
	body += '<path d="M 324 113 H 356" stroke="#C86A35" stroke-width="13" stroke-linecap="round"/>'
	body += label(367, 119, 'other homolog', 17, anchor='start')
	body += '<rect x="612" y="103" width="25" height="18" rx="7" fill="#E5EFF2" stroke="#263B43" stroke-width="1"/>'
	body += label(648, 119, 'centromere', 17, anchor='start')
	body += label(1018, 119, 'paired strands = sisters', 17, anchor='end')
	body += '</g>'

	stages = (
		(150, 'Leptotene', 'Chromosomes condense; homologs are not yet paired.'),
		(450, 'Zygotene', 'Synapsis begins; this schematic starts at a paired tip and spreads like a zipper.'),
		(750, 'Pachytene', 'Synapsis is complete; one nonsister exchange is shown.'),
		(1050, 'Diplotene', 'Synapsis ends; homologs remain held at a chiasma.'),
		(1350, 'Diakinesis', 'Maximum condensation; the chiasma persists before division I.'),
	)
	for number, (y, stage, subtitle) in enumerate(stages, start=1):
		body += panel(y, stage, subtitle, number)

	# Leptotene: long, independently condensed duplicated homologs.
	body += '<g id="leptotene-chromosomes">'
	body += draw_sisters('leptotene-blue', blue_pair, ((365, 376), (345, 330), (365, 279)), thickness=12)
	body += draw_sisters('leptotene-orange', orange_pair, ((708, 376), (730, 330), (708, 279)), thickness=12)
	body += label(536, 420, 'duplicated homologs remain separate', 17)
	body += '</g>'

	# Zygotene: tips approach first, while lower regions remain separate.
	body += '<g id="zygotene-synapsis">'
	body += '<path d="M 535 548 C 542 541, 551 541, 558 548" fill="none" stroke="#BFD2D5" stroke-width="15" stroke-linecap="round"/>'
	body += draw_sisters('zygotene-blue', blue_pair, ((403, 676), (445, 620), (535, 548)), thickness=13)
	body += draw_sisters('zygotene-orange', orange_pair, ((690, 676), (648, 620), (558, 548)), thickness=13)
	body += label(550, 720, 'paired at the tips', 17)
	body += '</g>'

	# Pachytene: four chromatids, with a material-conserving exchange in the two inner chromatids.
	body += '<g id="pachytene-tetrad">'
	body += '<path d="M 486 969 C 510 926, 510 874, 486 830" fill="none" stroke="#B9CCD0" stroke-width="46" stroke-linecap="round"/>'
	body += draw_chromatid('pachytene-blue-outer', blue_pair.second, ((451, 970), (447, 900), (451, 830)))
	body += draw_chromatid('pachytene-blue-orange', blue_orange, ((486, 970), (490, 900), (486, 830)))
	body += draw_chromatid('pachytene-orange-blue', orange_blue, ((520, 970), (516, 900), (520, 830)))
	body += draw_chromatid('pachytene-orange-outer', orange_pair.second, ((555, 970), (559, 900), (555, 830)))
	body += '<path d="M 488 907 C 500 892, 507 892, 518 907" fill="none" stroke="#FFFFFF" stroke-width="5"/>'
	body += label(715, 873, 'synaptonemal', 16, anchor='start')
	body += label(715, 893, 'complex (simplified)', 16, anchor='start')
	body += '<path d="M 680 918 H 545" stroke="#526E76" stroke-width="2" marker-end="url(#prophase-arrow)"/>'
	body += label(715, 924, 'exchange between', 16, anchor='start')
	body += label(715, 944, 'nonsister chromatids', 16, anchor='start')
	body += '</g>'

	# Diplotene: homologs pull apart but are physically retained at the exchange point.
	body += '<g id="diplotene-chiasma">'
	body += draw_chromatid('diplotene-blue-outer', blue_pair.second, ((362, 1277), (410, 1226), (468, 1178)), thickness=15)
	body += draw_chromatid('diplotene-blue-orange', blue_orange, ((396, 1278), (452, 1234), (550, 1205)), thickness=15)
	body += draw_chromatid('diplotene-orange-blue', orange_blue, ((704, 1278), (648, 1234), (550, 1205)), thickness=15)
	body += draw_chromatid('diplotene-orange-outer', orange_pair.second, ((738, 1277), (690, 1226), (632, 1178)), thickness=15)
	body += '<circle cx="550" cy="1205" r="13" fill="none" stroke="#76538D" stroke-width="5"/>'
	body += '<path d="M 680 1205 H 567" stroke="#526E76" stroke-width="2" marker-end="url(#prophase-arrow)"/>'
	body += label(704, 1213, 'chiasma', 18, anchor='start')
	body += label(704, 1234, 'retains the bivalent', 16, anchor='start')
	body += '</g>'

	# Diakinesis: shorter, thicker sister pairs still linked at a single visible chiasma.
	body += '<g id="diakinesis-bivalent">'
	body += draw_chromatid('diakinesis-blue-outer', blue_pair.second, ((401, 1582), (460, 1547), (510, 1486)), thickness=20)
	body += draw_chromatid('diakinesis-blue-orange', blue_orange, ((440, 1585), (492, 1550), (550, 1528)), thickness=20)
	body += draw_chromatid('diakinesis-orange-blue', orange_blue, ((660, 1585), (608, 1550), (550, 1528)), thickness=20)
	body += draw_chromatid('diakinesis-orange-outer', orange_pair.second, ((699, 1582), (640, 1547), (590, 1486)), thickness=20)
	body += '<circle cx="550" cy="1528" r="14" fill="none" stroke="#76538D" stroke-width="5"/>'
	body += label(550, 1620, 'condensed bivalent, still connected at one chiasma', 17)
	body += '</g>'

	body += ('<defs><marker id="prophase-arrow" markerWidth="9" markerHeight="9" refX="7" refY="4.5" '
		'orient="auto"><path d="M 0 0 L 8 4.5 L 0 9 Z" fill="#526E76"/></marker></defs>')
	description = (
		'Original teaching schematic of one replicated homolog pair across leptotene, zygotene, '
		'pachytene, diplotene, and diakinesis. Teal and orange distinguish homologs; paired '
		'strands show sisters; pale collars show centromeres and purple rings show chiasmata.'
	)
	svg_tools.drawing.write_svg(output, WIDTH, HEIGHT, 'Five substages of prophase I', description, body)
	if stage_slice != 'all':
		write_stage_slice(output, stage_slice)


#============================================
def write_stage_slice(output: pathlib.Path, stage_slice: str) -> None:
	"""Keep either early or late stage pair in a compact review-ready SVG."""
	selected = {'early': ('leptotene', 'zygotene'), 'late': ('diplotene', 'diakinesis')}[stage_slice]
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
	root.set('height', '768')
	root.set('viewBox', '0 0 1100 768')
	root.find('{http://www.w3.org/2000/svg}title').text = f'Prophase I {stage_slice} substages'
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

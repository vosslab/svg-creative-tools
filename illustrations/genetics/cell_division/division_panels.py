"""Draw original chromosome-sorting panels for the mitosis and meiosis recipes."""

import pathlib

import svg_tools.drawing


INK = '#344651'
TEAL = '#2587A6'
ORANGE = '#C86C3C'
CELL = '#F3F8F7'
CELL_STROKE = '#9ABAC2'
SPINDLE = '#93AFC0'
CENTROMERE = '#E5EFF2'


#============================================
def label(x: float, y: float, value: str, size: float, *, bold: bool = False,
	anchor: str = 'middle') -> str:
	"""Return an editable Atkinson label for a panel."""
	weight = ' font-weight="bold"' if bold else ''
	result = (
		f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Atkinson Hyperlegible Next" '
		f'font-size="{size}" fill="{INK}"{weight}>{value}</text>'
	)
	return result


#============================================
def frame(x: float, y: float, width: float, height: float, title: str,
	subtitle: str) -> str:
	"""Draw one spacious teaching panel with an independent reading order."""
	body = f'<g id="{title.lower().replace(" ", "-")}">'
	body += f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="24" fill="#FFFFFF" '
	body += f'stroke="#D4E3E7" stroke-width="3"/>'
	body += label(x + 28, y + 42, title, 28, bold=True, anchor='start')
	body += label(x + 28, y + 74, subtitle, 18, anchor='start')
	body += '</g>'
	return body


#============================================
def cell(x: float, y: float, width: float, height: float, name: str) -> str:
	"""Draw a pale cell boundary whose contents remain visually dominant."""
	body = f'<g id="{name}">'
	body += f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="{height/2}" '
	body += f'fill="{CELL}" stroke="{CELL_STROKE}" stroke-width="3"/>'
	body += '</g>'
	return body


#============================================
def spindle(left: float, right: float, cy: float, targets: tuple[tuple[float, float], ...],
	name: str) -> str:
	"""Draw an explicit bipolar spindle with poles and chromosome attachments."""
	body = f'<g id="{name}" fill="none" stroke="{SPINDLE}" stroke-width="3" stroke-linecap="round">'
	for x, y in targets:
		body += f'<path d="M {left} {cy} L {x} {y} M {right} {cy} L {x} {y}"/>'
	body += f'<circle cx="{left}" cy="{cy}" r="10" fill="{SPINDLE}" stroke="none"/>'
	body += f'<circle cx="{right}" cy="{cy}" r="10" fill="{SPINDLE}" stroke="none"/>'
	body += '</g>'
	return body


#============================================
def sisters(x: float, y: float, color: str, name: str, *, length: float = 92,
	rotation: float = 0) -> str:
	"""Draw an original sister-chromatid pair with one shared pale centromere."""
	top = y-length/2
	body = f'<g id="{name}" transform="rotate({rotation} {x} {y})">'
	for offset in (-9, 9):
		body += f'<rect x="{x+offset-6}" y="{top}" width="12" height="{length}" rx="6" '
		body += f'fill="{color}" stroke="{INK}" stroke-width="2"/>'
	body += f'<rect x="{x-23}" y="{y-8}" width="46" height="16" rx="7" '
	body += f'fill="{CENTROMERE}" stroke="{INK}" stroke-width="2"/>'
	body += '</g>'
	return body


#============================================
def chromatid(x: float, y: float, color: str, name: str, *, length: float = 78,
	rotation: float = 0) -> str:
	"""Draw one post-separation chromatid using the same visual vocabulary."""
	top = y-length/2
	body = f'<g id="{name}" transform="rotate({rotation} {x} {y})">'
	body += f'<rect x="{x-7}" y="{top}" width="14" height="{length}" rx="7" '
	body += f'fill="{color}" stroke="{INK}" stroke-width="2"/>'
	body += f'<rect x="{x-15}" y="{y-7}" width="30" height="14" rx="6" '
	body += f'fill="{CENTROMERE}" stroke="{INK}" stroke-width="2"/>'
	body += '</g>'
	return body


#============================================
def legend(x: float, y: float) -> str:
	"""State the colour and line conventions without relying on colour alone."""
	body = '<g id="legend">'
	body += sisters(x, y, TEAL, 'legend-teal', length=42)
	body += label(x + 42, y + 6, 'one homolog', 17, anchor='start')
	body += sisters(x + 240, y, ORANGE, 'legend-orange', length=42)
	body += label(x + 282, y + 6, 'other homolog', 17, anchor='start')
	body += label(x + 510, y + 6, 'paired bars = sister chromatids', 17, anchor='start')
	body += '</g>'
	return body


#============================================
def mitosis_body() -> str:
	"""Return a four-stage original schematic of mitotic chromosome sorting."""
	body = label(600, 48, 'Mitosis sorts identical sister chromatids', 34, bold=True)
	body += label(600, 78, 'Start with two duplicated chromosome types. End with two matching daughter cells.', 20)
	body += legend(120, 118)
	panels = (
		(45, 165, 'Prophase', 'Chromosomes condense'),
		(630, 165, 'Metaphase', 'Sisters align at the plate'),
		(45, 530, 'Anaphase', 'Sister chromatids separate'),
		(630, 530, 'Cytokinesis', 'Two matching daughter cells'),
	)
	for x, y, title, subtitle in panels:
		body += frame(x, y, 525, 325, title, subtitle)
	body += cell(100, 255, 415, 170, 'prophase-cell')
	body += '<circle cx="307" cy="340" r="66" fill="none" stroke="#B7CAD2" stroke-width="3" stroke-dasharray="8 7"/>'
	body += sisters(245, 330, TEAL, 'prophase-teal', length=95, rotation=-28)
	body += sisters(365, 350, ORANGE, 'prophase-orange', length=82, rotation=25)
	body += label(307, 455, 'Nuclear envelope is still visible', 17)
	body += cell(685, 255, 415, 170, 'metaphase-cell')
	body += spindle(720, 1065, 340, ((860, 307), (890, 373)), 'metaphase-spindle')
	body += '<path d="M 875 270 V 410" stroke="#738E9B" stroke-width="2" stroke-dasharray="7 7"/>'
	body += sisters(860, 307, TEAL, 'metaphase-teal')
	body += sisters(890, 373, ORANGE, 'metaphase-orange')
	body += label(875, 455, 'Metaphase plate', 17)
	body += cell(100, 620, 415, 170, 'anaphase-cell')
	body += spindle(125, 490, 705, ((230, 670), (255, 740), (360, 670), (385, 740)), 'anaphase-spindle')
	body += chromatid(230, 670, TEAL, 'anaphase-teal-left')
	body += chromatid(255, 740, ORANGE, 'anaphase-orange-left')
	body += chromatid(360, 670, TEAL, 'anaphase-teal-right')
	body += chromatid(385, 740, ORANGE, 'anaphase-orange-right')
	body += label(307, 820, 'Each pole receives one copy of every chromosome', 17)
	body += cell(685, 620, 180, 170, 'daughter-left')
	body += cell(890, 620, 180, 170, 'daughter-right')
	for x, suffix in ((755, 'left'), (960, 'right')):
		body += f'<circle cx="{x}" cy="705" r="53" fill="#FFFFFF" stroke="#B7CAD2" stroke-width="3"/>'
		body += chromatid(x - 20, 705, TEAL, f'daughter-teal-{suffix}', length=68)
		body += chromatid(x + 20, 705, ORANGE, f'daughter-orange-{suffix}', length=68)
	body += label(875, 820, 'Chromosome number is conserved', 17)
	return body


#============================================
def meiosis_body() -> str:
	"""Return a two-division schematic that foregrounds reduction then separation."""
	body = label(840, 46, 'Meiosis makes four haploid products after one replication', 34, bold=True)
	body += label(840, 76, 'Homologs separate in division I. Sister chromatids separate in division II.', 20)
	body += legend(105, 116)
	panels = (
		(40, 165, 'Prophase I', 'Homologs pair and exchange segments'),
		(580, 165, 'Metaphase I', 'Homolog pairs align together'),
		(1120, 165, 'Anaphase I', 'Homologs move apart'),
		(40, 535, 'After meiosis I', 'Two haploid cells, sisters still joined'),
		(580, 535, 'Metaphase II', 'Chromosomes align separately'),
		(1120, 535, 'After meiosis II', 'Four haploid products'),
	)
	for x, y, title, subtitle in panels:
		body += frame(x, y, 500, 320, title, subtitle)
	body += cell(90, 255, 400, 165, 'prophase-one-cell')
	body += sisters(245, 336, TEAL, 'prophase-one-teal', length=112, rotation=-25)
	body += sisters(330, 336, ORANGE, 'prophase-one-orange', length=112, rotation=25)
	body += '<circle cx="288" cy="336" r="10" fill="#FFFFFF" stroke="#7A4B8A" stroke-width="3"/>'
	body += label(288, 452, 'Crossing over mixes chromatids', 16)
	body += cell(630, 255, 400, 165, 'metaphase-one-cell')
	body += spindle(655, 1005, 338, ((800, 305), (860, 371)), 'metaphase-one-spindle')
	body += '<path d="M 830 270 V 405" stroke="#738E9B" stroke-width="2" stroke-dasharray="7 7"/>'
	body += sisters(800, 305, TEAL, 'metaphase-one-teal', length=96)
	body += sisters(860, 371, ORANGE, 'metaphase-one-orange', length=96)
	body += label(830, 452, 'Each pair is a tetrad', 16)
	body += cell(1170, 255, 400, 165, 'anaphase-one-cell')
	body += spindle(1195, 1545, 338, ((1320, 330), (1420, 330)), 'anaphase-one-spindle')
	body += sisters(1320, 330, TEAL, 'anaphase-one-teal', length=96)
	body += sisters(1420, 330, ORANGE, 'anaphase-one-orange', length=96)
	body += label(1370, 452, 'Homologs separate. Sisters remain joined.', 16)
	for x, suffix in ((150, 'left'), (350, 'right')):
		body += cell(x, 625, 150, 135, f'meiosis-one-{suffix}')
		body += sisters(x + 75, 692, TEAL if suffix == 'left' else ORANGE,
			f'meiosis-one-sisters-{suffix}', length=78)
	body += label(290, 792, 'n chromosomes per cell', 16)
	for x, color, suffix in ((675, TEAL, 'left'), (925, ORANGE, 'right')):
		body += cell(x, 625, 130, 135, f'metaphase-two-{suffix}')
		body += spindle(x + 18, x + 112, 692, ((x + 65, 692),), f'metaphase-two-spindle-{suffix}')
		body += sisters(x + 65, 692, color, f'metaphase-two-sisters-{suffix}', length=76)
	body += label(830, 792, 'Sisters align in each cell', 16)
	products = ((1185, 650, TEAL), (1325, 650, TEAL), (1455, 650, ORANGE), (1575, 650, ORANGE))
	for index, (x, y, color) in enumerate(products):
		body += cell(x - 52, y - 62, 104, 124, f'product-{index + 1}')
		body += chromatid(x, y, color, f'product-chromatid-{index + 1}', length=60)
	body += label(1370, 792, 'Four haploid products', 16)
	return body


#============================================
def write_mitosis(path: pathlib.Path) -> None:
	"""Write the original mitosis panel to the requested path."""
	svg_tools.drawing.write_svg(path, 1200, 880, 'Mitosis chromosome sorting',
		'Four panels show chromosome condensation, metaphase alignment, sister-chromatid '
		'separation, and two daughter cells with matching chromosome sets.', mitosis_body())


#============================================
def write_meiosis(path: pathlib.Path) -> None:
	"""Write the original meiosis panel to the requested path."""
	svg_tools.drawing.write_svg(path, 1660, 900, 'Meiosis chromosome sorting',
		'Six panels show paired homologs, crossing over, homolog separation in meiosis I, '
		'sister-chromatid separation in meiosis II, and four haploid products.', meiosis_body())

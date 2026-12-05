"""Shared original vector diagrams for chromosome replication, meiosis, and recombination."""

import pathlib

import svgpathtools

import svg_tools.chromosomes
import svg_tools.drawing
import svg_tools.parts


INK = '#344651'
BLUE = '#287DA8'
ORANGE = '#C96A3D'
CELL = '#F4F7F5'


#============================================
def text(x: float, y: float, label: str, size: float = 20, bold: bool = False) -> str:
	"""Return a live, centered label with the project typeface."""
	fragment = svg_tools.drawing.text(x, y, label, size=size, color=INK)
	if bold:
		fragment = fragment.replace('text-anchor=', 'font-weight="bold" text-anchor=')
	return fragment


#============================================
def box(x: float, y: float, width: float, height: float, title: str, detail: str) -> str:
	"""Return a pale teaching panel with a title and concise learning goal."""
	identifier = title.lower().replace(' ', '-').replace('/', '-')
	fragment = f'<g id="{identifier}">'
	fragment += (f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="18" '
		f'fill="{CELL}" stroke="{INK}" stroke-width="2"/>')
	fragment += text(x+width/2, y+35, title, 22, True)
	fragment += text(x+width/2, y+height-18, detail, 15)
	return fragment + '</g>'


#============================================
def rod(x: float, y: float, height: float, color: str, name: str, *, sister: bool = False,
	segments: tuple[str, str] | None = None) -> str:
	"""Draw a shared-tool chromatid glyph with a centromere and optional sisters."""
	colors = segments or (color, color)
	parts = (svg_tools.chromosomes.Segment('', colors[0], 42),
		svg_tools.chromosomes.Segment('', colors[0], 23),
		svg_tools.chromosomes.Segment('', colors[1], 35))
	model = svg_tools.chromosomes.Chromosome(parts, centromeres=(svg_tools.chromosomes.Centromere(1),))
	part = svg_tools.chromosomes.chromosome_part(name, model, length=height,
		thickness=18, orientation='vertical', texture=False, sisters=sister, labels=False)
	return svg_tools.parts.transform(part, x=x, y=y).fragment


#============================================
def arrow(x1: float, y1: float, x2: float, y2: float, label: str = '') -> str:
	"""Return a directional arrow and optional centered transition label."""
	fragment = f'<g fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round">'
	fragment += f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"/>'
	fragment += f'<polyline points="{x2-10},{y2-7} {x2},{y2} {x2-10},{y2+7}"/>'
	fragment += '</g>'
	return fragment + (text((x1+x2)/2, y1-13, label, 16, True) if label else '')


#============================================
def write_replication_state(output_dir: pathlib.Path, state: str) -> None:
	"""Write one state in the replication-to-separation sequence."""
	filename = {'before': 'chromosome_before_replication.svg',
		'replication': 'chromosome_replication.svg', 'separation': 'chromatid_separation.svg'}[state]
	title, detail = {
		'before': ('Before DNA replication', 'one chromosome with one chromatid'),
		'replication': ('After DNA replication', 'sisters remain joined at the centromere region'),
		'separation': ('After sister separation', 'each daughter receives one chromatid'),
	}[state]
	body = box(30, 25, 840, 390, title, detail)
	if state == 'before':
		body += rod(442, 105, 190, BLUE, 'single-chromatid') + text(450, 340, 'one DNA molecule', 19)
	elif state == 'replication':
		body += rod(438, 105, 190, BLUE, 'sister-chromatids', sister=True)
		body += text(450, 340, 'identical sister chromatids', 19)
	else:
		body += rod(275, 105, 190, BLUE, 'daughter-left') + rod(625, 105, 190, BLUE, 'daughter-right')
		body += arrow(365, 205, 535, 205, 'separate') + text(275, 340, 'one daughter', 19)
		body += text(625, 340, 'one daughter', 19)
	svg_tools.drawing.write_svg(output_dir/filename, 900, 440, title, detail, body)


#============================================
def write_replication_summary(path: pathlib.Path) -> None:
	"""Write the three-state sequence as one reusable overview specimen."""
	body = box(25, 25, 900, 430, 'Chromosome replication and chromatid separation',
		'a chromosome is counted by its centromere, before and after replication')
	for x, title, detail in ((70, 'Before replication', 'one chromatid'),
		(350, 'After replication', 'two sister chromatids'),
		(630, 'After separation', 'one per daughter')):
		body += text(x+110, 105, title, 22, True) + text(x+110, 360, detail, 18)
	body += rod(180, 140, 170, BLUE, 'summary-single')
	body += arrow(295, 225, 330, 225, 'replicate')
	body += rod(460, 140, 170, BLUE, 'summary-sisters', sister=True)
	body += arrow(575, 225, 610, 225, 'separate')
	body += rod(720, 140, 170, BLUE, 'summary-daughter-one') + rod(815, 140, 170, BLUE, 'summary-daughter-two')
	svg_tools.drawing.write_svg(path, 950, 480, 'Replication and chromatid separation',
		'Original three-state overview of chromosome replication and sister-chromatid separation.', body)


#============================================
def write_meiosis_overview(output_dir: pathlib.Path) -> None:
	"""Write a compact original overview of homolog then sister separation."""
	body = box(25, 25, 950, 570, 'Meiosis separates two relationships',
		'blue and orange identify homologs, while paired rods identify sisters')
	for x, title, detail in ((90, 'Start', 'replicated homologs'), (365, 'Meiosis I', 'homologs separate'),
		(665, 'Meiosis II', 'sisters separate')):
		body += text(x+95, 102, title, 24, True) + text(x+95, 525, detail, 18)
		body += f'<line x1="{x+12}" y1="125" x2="{x+178}" y2="125" stroke="#C9D7D9" stroke-width="3"/>'
	body += '<g fill="#FFFFFF" stroke="#C9D7D9" stroke-width="3">'
	body += '<rect x="104" y="208" width="164" height="160" rx="48"/>'
	body += '<rect x="366" y="208" width="78" height="160" rx="30"/>'
	body += '<rect x="481" y="208" width="78" height="160" rx="30"/></g>'
	body += rod(121, 230, 115, BLUE, 'start-blue', sister=True) + rod(211, 230, 115, ORANGE, 'start-orange', sister=True)
	body += arrow(291, 285, 338, 285, 'homologs')
	body += rod(386, 230, 115, BLUE, 'meiosis-one-blue', sister=True)
	body += rod(501, 230, 115, ORANGE, 'meiosis-one-orange', sister=True)
	body += arrow(594, 285, 644, 285, 'sisters')
	body += text(807, 165, 'four haploid products', 20, True)
	for x, y, color, name in ((720, 195, BLUE, 'blue-one'), (820, 195, ORANGE, 'orange-one'),
		(720, 345, BLUE, 'blue-two'), (820, 345, ORANGE, 'orange-two')):
		body += (f'<rect x="{x-38}" y="{y-13}" width="76" height="142" rx="28" '
			'fill="#FFFFFF" stroke="#C9D7D9" stroke-width="3"/>')
		body += rod(x - 9, y, 115, color, name)
	svg_tools.drawing.write_svg(output_dir/'meiosis_overview.svg', 1000, 620, 'Meiosis overview',
		'Original diagram distinguishing homolog separation from sister separation.', body)


#============================================
def write_recombination(output_dir: pathlib.Path, filename: str) -> None:
	"""Write four chromatids with two parental and two recombinant products."""
	body = box(25, 25, 950, 590, 'One crossover produces four chromatid outcomes',
		'two parental chromatids and two recombinant chromatids')
	body += text(215, 102, 'starting chromatids', 23, True) + text(670, 102, 'chromatid outcomes', 23, True)
	for y, colors, label in ((155, (BLUE, BLUE), 'parental'), (255, (BLUE, ORANGE), 'recombinant'),
		(355, (ORANGE, BLUE), 'recombinant'), (455, (ORANGE, ORANGE), 'parental')):
		body += rod(220, y, 68, colors[0], f'input-{y}') + arrow(275, y+34, 530, y+34)
		body += rod(650, y, 68, colors[0], f'out-{y}', segments=colors)
		body += text(810, y+41, label, 20, label == 'recombinant')
	body += f'<path d="M 187 289 H 172 V 389 H 187" fill="none" stroke="{INK}" stroke-width="3"/>'
	body += text(110, 333, 'exchange', 18, True)
	body += text(110, 357, 'partners', 18, True)
	body += text(650, 535, 'colored tips = exchanged distal segments', 18, True)
	svg_tools.drawing.write_svg(output_dir/filename, 1000, 640, 'Four chromatid recombination',
		'Original teaching diagram of a single crossover and its parental and recombinant chromatids.', body)


#============================================
def write_crossovers(output_dir: pathlib.Path) -> None:
	"""Write a close-up naming a chiasma as a nonsister crossing."""
	body = box(25, 25, 900, 530, 'Crossover and chiasma',
		'a chiasma is the visible connection between nonsister chromatids')
	body += text(220, 112, 'before exchange', 24, True) + text(665, 112, 'after exchange', 24, True)
	body += rod(175, 155, 220, BLUE, 'before-blue', sister=True) + rod(275, 155, 220, ORANGE, 'before-orange', sister=True)
	body += arrow(365, 270, 455, 270, 'exchange')
	body += rod(500, 155, 220, BLUE, 'unchanged-blue-sister') + rod(825, 155, 220, ORANGE, 'unchanged-orange-sister')
	for name, path, colors in (
		('blue-to-orange', 'M 585 155 C 578 210 626 263 660 291 C 694 319 710 344 711 375', (BLUE, ORANGE)),
		('orange-to-blue', 'M 735 155 C 742 210 694 263 660 291 C 626 319 610 344 609 375', (ORANGE, BLUE)),
	):
		centerline = svgpathtools.parse_path(path)
		exchange = 100 * centerline[0].length() / centerline.length()
		model = svg_tools.chromosomes.Chromosome((
			svg_tools.chromosomes.Segment('', colors[0], 42),
			svg_tools.chromosomes.Segment('', colors[0], exchange - 42),
			svg_tools.chromosomes.Segment('', colors[1], 100 - exchange),
		), centromeres=(svg_tools.chromosomes.Centromere(1),))
		body += svg_tools.chromosomes.chromosome_path_part(name, model, path,
			thickness=18, labels=False, texture=False).fragment
	body += f'<circle cx="660" cy="291" r="38" fill="none" stroke="{INK}" stroke-width="3" stroke-dasharray="6 5"/>'
	body += text(660, 442, 'chiasma', 22, True) + text(660, 478, 'nonsister chromatids cross here', 18)
	body += text(660, 505, 'orange and blue tips exchanged', 18, True)
	svg_tools.drawing.write_svg(output_dir/'crossovers_chiasmata.svg', 950, 580, 'Crossover and chiasma',
		'Original diagram showing a visible chiasma between nonsister chromatids.', body)

"""Shared original vector diagrams for chromosome replication, meiosis, and recombination."""

import pathlib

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
	fragment += f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="18" fill="{CELL}" stroke="{INK}" stroke-width="2"/>'
	fragment += text(x+width/2, y+35, title, 22, True)
	fragment += text(x+width/2, y+height-18, detail, 15)
	return fragment + '</g>'


#============================================
def rod(x: float, y: float, height: float, color: str, name: str, *, sister: bool = False,
	segments: tuple[str, str] | None = None) -> str:
	"""Draw a shared-tool chromatid glyph with a centromere and optional sisters."""
	colors = segments or (color, color)
	if segments is None:
		parts = (svg_tools.chromosomes.Segment('', color, 50),
			svg_tools.chromosomes.Segment('', color, 50))
	else:
		parts = (svg_tools.chromosomes.Segment('', colors[0], 30),
			svg_tools.chromosomes.Segment('', colors[0], 35),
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
		'replication': ('After DNA replication', 'two sister chromatids joined at one centromere'),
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
	body = box(25, 25, 1150, 370, 'Chromosome replication and chromatid separation',
		'a chromosome is counted by its centromere, before and after replication')
	for x, title, detail in ((90, 'Before replication', 'one chromatid'),
		(455, 'After replication', 'two sister chromatids'),
		(820, 'After separation', 'one chromatid per daughter')):
		body += text(x+115, 100, title, 20, True) + text(x+115, 330, detail, 15)
	body += rod(200, 130, 150, BLUE, 'summary-single')
	body += arrow(320, 205, 435, 205, 'replicate')
	body += rod(555, 130, 150, BLUE, 'summary-sisters', sister=True)
	body += arrow(685, 205, 800, 205, 'separate')
	body += rod(900, 130, 150, BLUE, 'summary-daughter-one') + rod(1015, 130, 150, BLUE, 'summary-daughter-two')
	svg_tools.drawing.write_svg(path, 1200, 420, 'Replication and chromatid separation',
		'Original three-state overview of chromosome replication and sister-chromatid separation.', body)


#============================================
def write_meiosis_overview(output_dir: pathlib.Path) -> None:
	"""Write a compact original overview of homolog then sister separation."""
	body = box(25, 25, 1150, 510, 'Meiosis separates two relationships',
		'blue and orange identify homologs, while paired rods identify sisters')
	for x, title, detail in ((100, 'Start', 'replicated homologs'), (455, 'Meiosis I', 'homologs separate'),
		(810, 'Meiosis II', 'sisters separate')):
		body += text(x+110, 95, title, 22, True) + text(x+110, 475, detail, 16)
		body += f'<line x1="{x+20}" y1="118" x2="{x+200}" y2="118" stroke="#C9D7D9" stroke-width="2"/>'
	body += rod(165, 150, 210, BLUE, 'start-blue', sister=True) + rod(265, 150, 210, ORANGE, 'start-orange', sister=True)
	body += arrow(340, 255, 440, 255, 'homologs')
	body += rod(510, 150, 180, BLUE, 'meiosis-one-blue', sister=True) + rod(650, 150, 180, ORANGE, 'meiosis-one-orange', sister=True)
	body += arrow(700, 255, 795, 255, 'sisters')
	for x, color, name in ((865, BLUE, 'blue-one'), (925, BLUE, 'blue-two'), (1045, ORANGE, 'orange-one'), (1105, ORANGE, 'orange-two')):
		body += rod(x, 170, 150, color, name)
	body += text(1000, 405, 'four haploid products', 19, True)
	svg_tools.drawing.write_svg(output_dir/'meiosis_overview.svg', 1200, 560, 'Meiosis overview',
		'Original diagram distinguishing homolog separation from sister separation.', body)


#============================================
def write_recombination(output_dir: pathlib.Path, filename: str) -> None:
	"""Write four chromatids with two parental and two recombinant products."""
	body = box(25, 25, 1150, 560, 'One crossover produces four chromatid outcomes',
		'two parental chromatids and two recombinant chromatids')
	body += text(290, 94, 'paired homologs', 21, True) + text(845, 94, 'chromatid outcomes', 21, True)
	for y, colors, label in ((140, (BLUE, BLUE), 'parental'), (230, (BLUE, ORANGE), 'recombinant'),
		(320, (ORANGE, BLUE), 'recombinant'), (410, (ORANGE, ORANGE), 'parental')):
		body += rod(300, y, 60, colors[0], f'input-{y}') + arrow(360, y+30, 675, y+30)
		body += rod(800, y, 60, colors[0], f'out-{y}', segments=colors)
		body += text(1025, y+37, label, 18, label == 'recombinant')
	body += f'<path d="M 308 190 C 420 240 475 285 550 335" fill="none" stroke="{INK}" stroke-width="3" stroke-dasharray="7 7"/>'
	body += text(490, 220, 'one crossover', 16, True)
	svg_tools.drawing.write_svg(output_dir/filename, 1200, 610, 'Four chromatid recombination',
		'Original teaching diagram of a single crossover and its parental and recombinant chromatids.', body)


#============================================
def write_crossovers(output_dir: pathlib.Path) -> None:
	"""Write a close-up naming a chiasma as a nonsister crossing."""
	body = box(25, 25, 950, 490, 'Crossover and chiasma',
		'a chiasma is the visible connection between nonsister chromatids')
	body += text(255, 105, 'before exchange', 21, True) + text(735, 105, 'after exchange', 21, True)
	body += rod(210, 145, 210, BLUE, 'before-blue', sister=True) + rod(300, 145, 210, ORANGE, 'before-orange', sister=True)
	body += arrow(390, 255, 525, 255, 'exchange')
	body += rod(580, 145, 210, BLUE, 'unchanged-blue-sister') + rod(830, 145, 210, ORANGE, 'unchanged-orange-sister')
	for name, path, colors in (
		('blue-to-orange', 'M 660 145 C 630 215 760 285 695 355', (BLUE, ORANGE)),
		('orange-to-blue', 'M 770 145 C 800 215 660 285 725 355', (ORANGE, BLUE)),
	):
		model = svg_tools.chromosomes.Chromosome((
			svg_tools.chromosomes.Segment('', colors[0], 30),
			svg_tools.chromosomes.Segment('', colors[0], 35),
			svg_tools.chromosomes.Segment('', colors[1], 35),
		), centromeres=(svg_tools.chromosomes.Centromere(1),))
		body += svg_tools.chromosomes.chromosome_path_part(name, model, path,
			thickness=18, labels=False, texture=False).fragment
	body += f'<circle cx="710" cy="250" r="40" fill="none" stroke="{INK}" stroke-width="2" stroke-dasharray="6 5"/>'
	body += text(710, 415, 'chiasma', 20, True) + text(710, 447, 'nonsister chromatids cross here', 16)
	svg_tools.drawing.write_svg(output_dir/'crossovers_chiasmata.svg', 1000, 540, 'Crossover and chiasma',
		'Original diagram showing a visible chiasma between nonsister chromatids.', body)

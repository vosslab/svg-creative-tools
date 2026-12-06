"""Shared original vector diagrams for chromosome replication, meiosis, and recombination."""

import pathlib

import svgpathtools

import svg_tools.chromosomes.renderer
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
def rod(x: float, y: float, height: float, color: str, name: str, *, sister: bool = False,
	segments: tuple[str, str] | None = None) -> str:
	"""Draw a shared-tool chromatid glyph with a centromere and optional sisters."""
	colors = segments or (color, color)
	parts = (svg_tools.chromosomes.renderer.Segment('', colors[0], 42),
		svg_tools.chromosomes.renderer.Segment('', colors[0], 23),
		svg_tools.chromosomes.renderer.Segment('', colors[1], 35))
	model = svg_tools.chromosomes.renderer.Chromosome(parts, centromeres=(svg_tools.chromosomes.renderer.Centromere(1),))
	part = svg_tools.chromosomes.renderer.chromosome_part(name, model, length=height,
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
		'before': ('Before DNA replication', 'One chromatid'),
		'replication': ('After DNA replication', 'Sister chromatids'),
		'separation': ('After sister separation', 'One chromatid per daughter'),
	}[state]
	if state == 'before':
		body = rod(142, 28, 250, BLUE, 'single-chromatid') + text(150, 315, detail, 19)
		width = 300
	elif state == 'replication':
		body = rod(138, 28, 250, BLUE, 'sister-chromatids', sister=True)
		body += text(150, 315, detail, 19)
		width = 300
	else:
		body = rod(120, 28, 250, BLUE, 'daughter-left') + rod(430, 28, 250, BLUE, 'daughter-right')
		body += arrow(220, 153, 330, 153, 'separate') + text(120, 315, 'daughter cell', 19)
		body += text(430, 315, 'daughter cell', 19)
		width = 550
	svg_tools.drawing.write_svg(output_dir/filename, width, 350, title, detail, body)


#============================================
def write_replication_summary(path: pathlib.Path) -> None:
	"""Write the three-state sequence as one reusable overview specimen."""
	body = ''
	for x, title, detail in ((70, 'Before replication', 'one chromatid'),
		(350, 'After replication', 'two sisters'),
		(630, 'After separation', 'one per daughter')):
		body += text(x+110, 42, title, 22, True) + text(x+110, 330, detail, 18)
	body += rod(180, 78, 190, BLUE, 'summary-single')
	body += arrow(295, 173, 330, 173, 'replicate')
	body += rod(460, 78, 190, BLUE, 'summary-sisters', sister=True)
	body += arrow(575, 173, 610, 173, 'separate')
	body += rod(720, 78, 190, BLUE, 'summary-daughter-one') + rod(815, 78, 190, BLUE, 'summary-daughter-two')
	svg_tools.drawing.write_svg(path, 950, 355, 'Replication and chromatid separation',
		'One chromatid replicates into sisters, then separates into two chromosomes.', body)


#============================================
def write_meiosis_overview(output_dir: pathlib.Path) -> None:
	"""Write a compact original overview of homolog then sister separation."""
	body = ''
	for x, title, detail in ((90, 'Start', 'replicated homologs'), (365, 'Meiosis I', 'homologs separate'),
		(665, 'Meiosis II', 'sisters separate')):
		body += text(x+95, 38, title, 24, True) + text(x+95, 458, detail, 18)
		body += f'<line x1="{x+12}" y1="61" x2="{x+178}" y2="61" stroke="#C9D7D9" stroke-width="3"/>'
	body += '<g fill="#FFFFFF" stroke="#C9D7D9" stroke-width="3">'
	body += '<rect x="104" y="120" width="164" height="160" rx="48"/>'
	body += '<rect x="366" y="120" width="78" height="160" rx="30"/>'
	body += '<rect x="481" y="120" width="78" height="160" rx="30"/></g>'
	body += rod(121, 142, 115, BLUE, 'start-blue', sister=True) + rod(211, 142, 115, ORANGE, 'start-orange', sister=True)
	body += arrow(291, 197, 338, 197, 'homologs')
	body += rod(386, 142, 115, BLUE, 'meiosis-one-blue', sister=True)
	body += rod(501, 142, 115, ORANGE, 'meiosis-one-orange', sister=True)
	body += arrow(594, 197, 644, 197, 'sisters')
	body += text(807, 77, 'four haploid products', 20, True)
	for x, y, color, name in ((720, 107, BLUE, 'blue-one'), (820, 107, ORANGE, 'orange-one'),
		(720, 257, BLUE, 'blue-two'), (820, 257, ORANGE, 'orange-two')):
		body += (f'<rect x="{x-38}" y="{y-13}" width="76" height="142" rx="28" '
			'fill="#FFFFFF" stroke="#C9D7D9" stroke-width="3"/>')
		body += rod(x - 9, y, 115, color, name)
	svg_tools.drawing.write_svg(output_dir/'meiosis_overview.svg', 1000, 485, 'Meiosis overview',
		'Original diagram distinguishing homolog separation from sister separation.', body)


#============================================
def write_recombination(output_dir: pathlib.Path, filename: str) -> None:
	"""Write four chromatids with two parental and two recombinant products."""
	body = text(215, 35, 'starting chromatids', 23, True) + text(670, 35, 'chromatid outcomes', 23, True)
	for y, colors, label in ((85, (BLUE, BLUE), 'parental'), (185, (BLUE, ORANGE), 'recombinant'),
		(285, (ORANGE, BLUE), 'recombinant'), (385, (ORANGE, ORANGE), 'parental')):
		body += rod(220, y, 68, colors[0], f'input-{y}') + arrow(275, y+34, 530, y+34)
		body += rod(650, y, 68, colors[0], f'out-{y}', segments=colors)
		body += text(810, y+41, label, 20, label == 'recombinant')
	body += f'<path d="M 187 219 H 172 V 319 H 187" fill="none" stroke="{INK}" stroke-width="3"/>'
	body += text(110, 263, 'exchange', 18, True)
	body += text(110, 287, 'partners', 18, True)
	svg_tools.drawing.write_svg(output_dir/filename, 1000, 475, 'Four chromatid recombination',
		'Original teaching diagram of a single crossover and its parental and recombinant chromatids.', body)


#============================================
def write_crossovers(output_dir: pathlib.Path) -> None:
	"""Write a close-up naming a chiasma as a nonsister crossing."""
	body = text(220, 38, 'before exchange', 24, True) + text(665, 38, 'after exchange', 24, True)
	body += rod(175, 78, 220, BLUE, 'before-blue', sister=True) + rod(275, 78, 220, ORANGE, 'before-orange', sister=True)
	body += arrow(365, 193, 455, 193, 'exchange')
	body += rod(500, 78, 220, BLUE, 'unchanged-blue-sister') + rod(825, 78, 220, ORANGE, 'unchanged-orange-sister')
	for name, path, colors in (
		('blue-to-orange', 'M 585 78 C 578 133 626 186 660 214 C 694 242 710 267 711 298', (BLUE, ORANGE)),
		('orange-to-blue', 'M 735 78 C 742 133 694 186 660 214 C 626 242 610 267 609 298', (ORANGE, BLUE)),
	):
		centerline = svgpathtools.parse_path(path)
		exchange = 100 * centerline[0].length() / centerline.length()
		model = svg_tools.chromosomes.renderer.Chromosome((
			svg_tools.chromosomes.renderer.Segment('', colors[0], 42),
			svg_tools.chromosomes.renderer.Segment('', colors[0], exchange - 42),
			svg_tools.chromosomes.renderer.Segment('', colors[1], 100 - exchange),
		), centromeres=(svg_tools.chromosomes.renderer.Centromere(1),))
		body += svg_tools.chromosomes.renderer.chromosome_path_part(name, model, path,
			thickness=18, labels=False, texture=False).fragment
	body += f'<circle cx="660" cy="214" r="38" fill="none" stroke="{INK}" stroke-width="3" stroke-dasharray="6 5"/>'
	body += text(660, 365, 'chiasma', 22, True)
	svg_tools.drawing.write_svg(output_dir/'crossovers_chiasmata.svg', 950, 430, 'Crossover and chiasma',
		'Original diagram showing a visible chiasma between nonsister chromatids.', body)

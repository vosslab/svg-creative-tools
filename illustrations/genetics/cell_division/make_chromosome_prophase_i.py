#!/usr/bin/env python3
"""Draw independently placeable prophase I stage schematics."""
import argparse
import pathlib

import svg_tools.chromosome_topology as topology
import svg_tools.chromosomes
import svg_tools.drawing


INK = '#344651'
TEAL = '#2587A6'
ORANGE = '#C86C3C'
CELL = '#F3F8F7'
CELL_STROKE = '#9ABAC2'
WIDTH = 720
HEIGHT = 400


#============================================
def label(x: float, y: float, value: str, size: float, *, bold: bool = False,
	anchor: str = 'middle') -> str:
	"""Return a live label associated with an illustrated feature."""
	weight = ' font-weight="bold"' if bold else ''
	return (f'<text x="{x:g}" y="{y:g}" text-anchor="{anchor}" '
		f'font-family="Atkinson Hyperlegible Next" font-size="{size:g}" fill="{INK}"{weight}>{value}</text>')


#============================================
def cell() -> str:
	"""Return a consistent understated cell envelope for each stage."""
	return (f'<rect x="48" y="56" width="624" height="292" rx="146" fill="{CELL}" '
		f'stroke="{CELL_STROKE}" stroke-width="3"/>')


#============================================
def models() -> tuple[topology.SisterPair, topology.SisterPair, topology.Chromatid, topology.Chromatid]:
	"""Return replicated homologs and two crossover chromatids."""
	blue = topology.chromosome('teal-homolog', length=150, centromere=.48)
	orange = topology.homolog(blue, 'orange-homolog')
	blue_pair, orange_pair = topology.replicate(blue), topology.replicate(orange)
	blue_left, blue_right = topology.split(blue_pair.first, .62)
	orange_left, orange_right = topology.split(orange_pair.first, .62)
	blue_orange, orange_blue = topology.join(blue_left, orange_right), topology.join(orange_left, blue_right)
	topology.validate_conservation((blue_pair.first, orange_pair.first), (blue_orange, orange_blue))
	return blue_pair, orange_pair, blue_orange, orange_blue


#============================================
def palette_for(*chromatids: topology.Chromatid) -> dict[tuple[str, str], str]:
	"""Keep homolog colors stable through the crossover products."""
	palette = {}
	for chromatid in chromatids:
		for span in chromatid.spans:
			palette[(span.source.id, 'body')] = TEAL if span.source.id == 'teal-homolog' else ORANGE
	return palette


#============================================
def path(name: str, chromatid: topology.Chromatid, drawing: str, *, width: float = 18) -> str:
	"""Render a chromatid on an authored centerline with its provenance colors."""
	return svg_tools.chromosomes.render_path(name, chromatid, drawing, width=width,
		palette=palette_for(chromatid), texture=False).fragment


#============================================
def callout(x1: float, y1: float, x2: float, y2: float, words: tuple[str, ...]) -> str:
	"""Connect a compact feature label to its target."""
	body = (f'<path d="M {x1:g} {y1:g} L {x2:g} {y2:g}" fill="none" stroke="#526E76" '
		'stroke-width="2" stroke-linecap="round"/>')
	for line, word in enumerate(words):
		body += label(x1, y1 + 22 * (line + 1), word, 17, anchor='start')
	return body


#============================================
def stage_body(stage: str) -> str:
	"""Return one stage without a slide title or surrounding panel."""
	blue_pair, orange_pair, blue_orange, orange_blue = models()
	body = f'<g id="{stage}">{cell()}'
	if stage == 'leptotene':
		body += path('leptotene-teal-one', blue_pair.first, 'M 270 280 C 242 236 246 170 278 126')
		body += path('leptotene-teal-two', blue_pair.second, 'M 293 280 C 265 236 269 170 301 126')
		body += path('leptotene-orange-one', orange_pair.first, 'M 450 280 C 478 236 474 170 442 126')
		body += path('leptotene-orange-two', orange_pair.second, 'M 427 280 C 455 236 451 170 419 126')
		body += callout(86, 138, 246, 171, ('duplicated', 'homologs'))
	elif stage == 'zygotene':
		body += '<path d="M 350 113 C 358 105 362 105 370 113" fill="none" stroke="#BFD2D5" stroke-width="18" stroke-linecap="round"/>'
		body += path('zygotene-teal-one', blue_pair.first, 'M 220 282 C 259 218 303 148 354 113')
		body += path('zygotene-teal-two', blue_pair.second, 'M 240 288 C 279 220 320 154 362 121')
		body += path('zygotene-orange-one', orange_pair.first, 'M 500 282 C 461 218 417 148 366 113')
		body += path('zygotene-orange-two', orange_pair.second, 'M 480 288 C 441 220 400 154 358 121')
		body += callout(78, 132, 350, 113, ('synapsis begins', 'at one end'))
	elif stage == 'pachytene':
		body += '<path d="M 345 282 C 365 239 365 165 345 122" fill="none" stroke="#B9CCD0" stroke-width="60" stroke-linecap="round"/>'
		body += path('pachytene-teal-outer', blue_pair.second, 'M 285 284 C 281 230 281 175 285 120')
		body += path('pachytene-teal-orange', blue_orange, 'M 322 284 C 326 230 326 175 322 120')
		body += path('pachytene-orange-teal', orange_blue, 'M 358 284 C 354 230 354 175 358 120')
		body += path('pachytene-orange-outer', orange_pair.second, 'M 395 284 C 399 230 399 175 395 120')
		body += '<path d="M 325 201 C 336 186 344 186 355 201" fill="none" stroke="white" stroke-width="5"/>'
		body += callout(475, 142, 375, 142, ('synaptonemal', 'complex'))
		body += callout(475, 248, 354, 201, ('exchange between', 'nonsisters'))
	elif stage == 'diplotene':
		body += path('diplotene-teal-outer', blue_pair.second, 'M 185 282 C 230 235 263 190 300 150', width=20)
		body += path('diplotene-teal-orange', blue_orange, 'M 225 286 C 281 238 330 223 410 178', width=20)
		body += path('diplotene-orange-teal', orange_blue, 'M 495 286 C 439 238 390 223 310 178', width=20)
		body += path('diplotene-orange-outer', orange_pair.second, 'M 535 282 C 490 235 457 190 420 150', width=20)
		body += '<circle cx="360" cy="202" r="19" fill="none" stroke="#76538D" stroke-width="6"/>'
		body += callout(480, 196, 379, 202, ('chiasma',))
	elif stage == 'diakinesis':
		body += path('diakinesis-teal-outer', blue_pair.second, 'M 236 280 C 282 248 312 208 344 174', width=27)
		body += path('diakinesis-teal-orange', blue_orange, 'M 275 288 C 319 257 353 249 410 207', width=27)
		body += path('diakinesis-orange-teal', orange_blue, 'M 445 288 C 401 257 367 249 310 207', width=27)
		body += path('diakinesis-orange-outer', orange_pair.second, 'M 484 280 C 438 248 408 208 376 174', width=27)
		body += '<circle cx="360" cy="229" r="20" fill="none" stroke="#76538D" stroke-width="6"/>'
		body += callout(490, 222, 380, 229, ('chiasma',))
	else:
		raise ValueError(f'Unknown prophase I stage {stage!r}')
	return body + '</g>'


#============================================
def write_stage(path: pathlib.Path, stage: str) -> pathlib.Path:
	"""Write one standalone prophase I illustration."""
	descriptions = {
		'leptotene': 'Two replicated homologs condense separately.',
		'zygotene': 'Replicated homologs begin synapsis from one end.',
		'pachytene': 'A synapsed tetrad shows a crossover between two nonsister chromatids.',
		'diplotene': 'Homologs begin separating while a chiasma retains their connection.',
		'diakinesis': 'A condensed bivalent remains linked at its chiasma.',
	}
	svg_tools.drawing.write_svg(path, WIDTH, HEIGHT, stage.replace('_', ' ').title(), descriptions[stage],
		stage_body(stage))
	return path


#============================================
def write_stages(output_dir: pathlib.Path) -> tuple[pathlib.Path, ...]:
	"""Write the five prophase I stages in biological order."""
	output_dir.mkdir(parents=True, exist_ok=True)
	return tuple(write_stage(output_dir / f'{stage}.drawn.svg', stage) for stage in (
		'leptotene', 'zygotene', 'pachytene', 'diplotene', 'diakinesis'))


#============================================
def write_legend(path: pathlib.Path) -> pathlib.Path:
	"""Write the shared key used when stages are arranged together."""
	body = '<g id="prophase-legend">'
	body += '<path d="M 64 68 H 118" stroke="#2587A6" stroke-width="18" stroke-linecap="round"/>'
	body += label(136, 75, 'one homolog', 20, anchor='start')
	body += '<path d="M 305 68 H 359" stroke="#C86C3C" stroke-width="18" stroke-linecap="round"/>'
	body += label(377, 75, 'other homolog', 20, anchor='start')
	body += '<rect x="550" y="57" width="31" height="22" rx="7" fill="#E5EFF2" stroke="#344651" stroke-width="1.5"/>'
	body += label(600, 75, 'centromere', 20, anchor='start')
	body += '<path d="M 88 121 H 144 M 88 138 H 144" stroke="#2587A6" stroke-width="12" stroke-linecap="round"/>'
	body += label(166, 136, 'paired strands = sisters', 20, anchor='start')
	body += '</g>'
	svg_tools.drawing.write_svg(path, WIDTH, 170, 'Prophase I legend',
		'Key for the homolog colors, centromeres, and sister chromatids in prophase I stage assets.', body)
	return path


#============================================
def main(output_dir: pathlib.Path) -> None:
	"""Write the standalone stage assets and their shared legend."""
	write_stages(output_dir)
	write_legend(output_dir / 'legend.drawn.svg')


if __name__ == '__main__':
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('--output-dir', type=pathlib.Path, required=True)
	main(parser.parse_args().output_dir)

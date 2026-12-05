"""Reconstruct an X-linked signal and Sxl activity diagram."""

import argparse
import pathlib

import svg_tools.annotations as annotations
import svg_tools.drawing as drawing
import svg_tools.parts as parts
import svg_tools.text as text


INK = '#344651'
ON = '#f5d9df'
OFF = '#d9eeec'
WHITE = '#ffffff'


def label(items: dict[str, parts.SvgPart], key: str, x: int, y: int, lines: list[str],
		size: int = 23, color: str = INK) -> None:
	for index, line in enumerate(lines):
		items[f'{key}_{index}'] = text.label(x, y + index * 27, line,
			size=size, color=color, anchor='start')


def box(items: dict[str, parts.SvgPart], key: str, x: int, y: int, width: int, height: int,
		lines: str | list[text.TextRun], fill: str = WHITE, size: int = 22) -> None:
	items[key] = parts.transform(annotations.box(lines, width, height, fill,
		font_size=size, stroke=INK, stroke_width=1.5), x=x, y=y)


def arrow(items: dict[str, parts.SvgPart], key: str, points: list[tuple[int, int]]) -> None:
	items[key] = annotations.connector(points, color=INK, stroke_width=2, head_size=9)


def symbol(items: dict[str, parts.SvgPart], key: str, x: int, y: int, kind: str) -> None:
	female = '<path d="M0 17 V37 M-9 28 H9" stroke="#b53b56"/>' if kind != 'male' else ''
	male = '<path d="M12 -12 L29 -29 M17 -29 H29 V-17" stroke="#246c91"/>' if kind != 'female' else ''
	color = '#b53b56' if kind == 'female' else '#246c91'
	fragment = (f'<g transform="translate({x} {y})" fill="none" stroke-width="3" '
		f'stroke-linecap="round" stroke-linejoin="round"><circle r="17" stroke="{color}"/>'
		f'{female}{male}</g>')
	items[key] = parts.SvgPart(fragment, (x - 19, y - 31, x + 31, y + 39), {'center': (x, y)})


def main(output_dir: pathlib.Path) -> None:
	items = {}
	label(items, 'input', 20, 205, ['Amount of', 'protein from', 'X-linked signal', 'elements (XSE)'])
	label(items, 'high', 205, 34, ['High', '(equivalent to two', 'X chromosomes)'], size=21)
	label(items, 'intermediate', 205, 276, ['Intermediate'], size=21)
	label(items, 'low', 205, 410, ['Low', '(equivalent to one', 'X chromosome)'], size=21)

	# Gene symbols are italic; their ON/OFF state is upright.
	on_runs = [text.TextRun('Sxl', italic=True), text.TextRun(' ON')]
	off_runs = [text.TextRun('Sxl', italic=True), text.TextRun(' OFF')]
	box(items, 'high_on', 470, 112, 130, 48, on_runs, ON)
	box(items, 'mid_on', 470, 252, 130, 48, on_runs, ON)
	box(items, 'mid_off', 470, 340, 130, 48, off_runs, OFF)
	box(items, 'low_off', 470, 500, 130, 48, off_runs, OFF)
	label(items, 'some', 405, 213, ['Some cells'], size=20)
	label(items, 'other', 405, 395, ['Other cells'], size=20)

	box(items, 'high_protein', 695, 112, 190, 80, 'SXL protein\nproduced')
	box(items, 'mid_protein', 695, 296, 190, 130, 'SXL protein\nproduced in\nsome cells,\nnot in others')
	box(items, 'low_protein', 695, 500, 190, 80, 'SXL protein\nnot produced')
	box(items, 'high_transcript', 960, 112, 220, 80, 'Female-specific\ntranscripts')
	box(items, 'mid_transcript', 960, 296, 220, 155,
		'Female-specific\ntranscripts in some\ncells, male-specific\ntranscripts in other\ncells',
		size=20)
	box(items, 'low_transcript', 960, 500, 220, 80, 'Male-specific\ntranscripts')

	# The shared input fans out, and the middle branch splits and rejoins.
	arrow(items, 'input_high', [(165, 320), (185, 320), (185, 112), (399, 112)])
	arrow(items, 'input_mid_on', [(185, 300), (365, 300), (365, 252), (399, 252)])
	arrow(items, 'input_mid_off', [(365, 300), (365, 340), (399, 340)])
	arrow(items, 'input_low', [(185, 300), (185, 500), (399, 500)])
	arrow(items, 'high_protein_link', [(535, 112), (590, 112)])
	arrow(items, 'mid_on_link', [(535, 252), (565, 252), (565, 275), (590, 275)])
	arrow(items, 'mid_off_link', [(535, 340), (565, 340), (565, 317), (590, 317)])
	arrow(items, 'low_protein_link', [(535, 500), (590, 500)])
	for name, y in [('high', 112), ('mid', 296), ('low', 500)]:
		arrow(items, name + '_transcript_link', [(790, y), (845, y)])
		arrow(items, name + '_symbol_link', [(1070, y), (1120, y)])
	for name, y, kind in [('high', 112, 'female'), ('mid', 296, 'intersex'), ('low', 500, 'male')]:
		symbol(items, name + '_symbol', 1155, y, kind)
	label(items, 'female_result', 1200, 106, ['Normal', 'female'], color='#b53b56')
	label(items, 'intersex_result', 1200, 303, ['Intersex'])
	label(items, 'male_result', 1200, 494, ['Normal', 'male'], color='#246c91')

	body = parts.group(items)
	assert body.bounds[0] >= 0 and body.bounds[1] >= 0
	assert body.bounds[2] <= 1330 and body.bounds[3] <= 550
	drawing.write_svg(
		output_dir / 'sxl_reconstruction_trial.drawn.svg', 1330, 550, 'X-linked signal and Sxl activity',
		'High, intermediate, and low X-linked signal branches show Sxl states, protein, '
		'transcripts, and sex symbols.', body.fragment)


if __name__ == '__main__':
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('--output-dir', type=pathlib.Path,
		default=pathlib.Path('output/sxl_regulation'))
	args = parser.parse_args()
	args.output_dir.mkdir(parents=True, exist_ok=True)
	main(args.output_dir)

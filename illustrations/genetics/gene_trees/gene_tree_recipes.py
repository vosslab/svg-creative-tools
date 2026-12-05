#!/usr/bin/env python3
"""Render successive stages of metric UPGMA gene trees."""

import argparse
import json
import pathlib
import itertools
import fractions

import svg_tools.text
import svg_tools.drawing

HERE = pathlib.Path(__file__).resolve().parent

# Five evenly spaced entries from the documented 14-color procedure palette.
JOIN_COLORS = ('#D40000', '#6C6C00', '#00775F', '#0067CC', '#CC0066')


def pair_values(left: str, right: str, pairs: dict) -> list[int]:
	"""Return all original cross-cluster pair distances."""
	return [pairs[''.join(sorted((a, b)))] for a in left for b in right]


def distance(left: str, right: str, pairs: dict) -> fractions.Fraction:
	values = pair_values(left, right, pairs)
	return fractions.Fraction(sum(values), len(values))


def steps(data: dict) -> list[dict]:
	"""Compute the full history, weighting each original gene equally."""
	clusters = list(data['labels'])
	heights = {label: fractions.Fraction(0) for label in clusters}
	result = []
	while len(clusters) > 1:
		choices = [(distance(a, b, data['pairs']), a, b)
			for a, b in itertools.combinations(clusters, 2)]
		value, left, right = min(choices)
		merged = ''.join(sorted(left + right))
		remaining = [c for c in clusters if c not in (left, right)]
		height = value / 2
		result.append({'clusters': clusters, 'left': left, 'right': right,
			'merged': merged, 'distance': value, 'height': height,
			'branches': (height - heights[left], height - heights[right]),
			'remaining': remaining})
		heights[merged] = height
		clusters = [merged if c == left else c for c in clusters if c != right]
	return result


def number(value: fractions.Fraction | int) -> str:
	return str(value.numerator) if isinstance(value, fractions.Fraction) and value.denominator == 1 else str(value)


def tree(data: dict, history: list[dict], count: int, path: pathlib.Path) -> None:
	"""Draw completed branches with x proportional to height; keep all tips visible."""
	order = data['tip_order']
	root_height = float(history[-1]['height'])
	scale = 300 / root_height
	positions = {label: (330.0, 30 + i * 55.0) for i, label in enumerate(order)}
	stage_colors = JOIN_COLORS if len(data['labels']) == 6 else ()
	if len(data['labels']) == 4:
		stage_colors = ('#A719DB', '#00775F', '#45405C')
	colored_steps = history if len(data['labels']) == 4 else history[:count]
	tip_colors = {child: stage_colors[index] for index, step in enumerate(colored_steps)
		for child in (step['left'], step['right']) if len(child) == 1} if stage_colors else {}
	body = '<g id="tips">'
	for label in order:
		x, y = positions[label]
		body += svg_tools.text.label(
			x + 12, y + 8, label, size=30,
			color=tip_colors.get(label, '#17202A'), anchor='start').fragment
	body += '</g>'
	for index, step in enumerate(history[:count]):
		left, right = step['left'], step['right']
		x1, y1 = positions[left]
		x2, y2 = positions[right]
		x = 330 - float(step['height']) * scale
		y = (y1 + y2) / 2
		color = stage_colors[index] if stage_colors else '#254B68'
		weight = 4 if stage_colors else 3
		body += f'<g id="merge-{index + 1}" stroke="{color}" stroke-width="{weight}" fill="none">'
		body += f'<path d="M {x1} {y1} H {x} V {y2} H {x2}"/></g>'
		body += svg_tools.text.label(x + 7, y + 12, 'h=' + number(step['height']), size=23,
			color=color if len(data['labels']) == 6 else '#17202A', anchor='start').fragment
		positions[step['merged']] = (x, y)
	description = f'{count} completed merges; branch length is proportional to height.'
	svg_tools.drawing.write_svg(path, 375, 60 + (len(order) - 1) * 55, 'Gene tree', description, body)


def main(output_dir: pathlib.Path) -> None:
	data = json.loads((HERE / 'gene_tree_example_data.json').read_text())
	output_dir.mkdir(parents=True, exist_ok=True)
	for name, stem in [('four_gene_intro', 'four'), ('five_gene_weighted', 'five'),
		('six_gene_worksheet', 'six'), ('six_gene_extension', 'six_extension')]:
		example = data[name]
		history = steps(example)
		for count in range(len(history) + 1):
			tree(example, history, count, output_dir / f'{stem}_{count}.svg')


if __name__ == '__main__':
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('--output-dir', required=True, type=pathlib.Path)
	args = parser.parse_args()
	main(args.output_dir)

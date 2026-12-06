#!/usr/bin/env python3
"""Build a gallery of four editable vector plots from caller-owned data."""

import pathlib
import random
import sys

import matplotlib.figure

import svg_tools.drawing
import svg_tools.parts
import svg_tools.plots


#============================================
def main(output: pathlib.Path = pathlib.Path('_temp/plots.svg')) -> None:
	with svg_tools.plots.plot_style():
		figures = [matplotlib.figure.Figure(figsize=(3.2, 2.4), layout='tight') for _ in range(4)]
		axes = [figure.subplots() for figure in figures]
		axes[0].plot([0, 1, 2, 3], [1, 2, 1.5, 3], marker='o', color='#2461a8')
		axes[0].set(title='Response over time', xlabel='Time', ylabel='Response')
		axes[1].bar(['A', 'B', 'C'], [4, 7, 5], color='#bd511b')
		axes[1].set(title='Groups', ylabel='Count')
		axes[2].errorbar([1, 2, 3], [2, 3, 4], yerr=[.4, .3, .5], fmt='o', capsize=4, color='#087e79')
		axes[2].set(title='Measurements', xlabel='Dose', ylabel='Response')
		generator = random.Random(23)
		samples = [generator.gauss(0, 1) for _ in range(500)]
		axes[3].hist(samples, bins=12, histtype='stepfilled', color='#8050a4')
		axes[3].set(title='Simulated distribution', xlabel='Value', ylabel='Count')
		parts = {f'plot{i}': svg_tools.parts.transform(svg_tools.plots.figure_to_part(figure, name=f'plot{i}', size=320),
			x=(i % 2) * 330, y=(i // 2) * 250) for i, figure in enumerate(figures)}
	combined = svg_tools.parts.group(parts)
	output.parent.mkdir(parents=True, exist_ok=True)
	svg_tools.drawing.write_svg(output, 650, 490, 'Plot gallery',
		'Line, bar, error bars, and a histogram of 500 simulated values.', combined.fragment)
	print(output)


if __name__ == '__main__':
	main(pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path('_temp/plots.svg'))

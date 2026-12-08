"""Shared slide layout and preview commands for the chromosome review clips."""

import argparse
import collections.abc
import pathlib

import svg_tools.animation
import svg_tools.chromosomes.topology as topology
import svg_tools.drawing as drawing


WIDTH, HEIGHT = 1200, 615
TITLE_MARGIN = 105
INK = '#213449'
STEP_MS = 80
Frame = svg_tools.animation.Frame


#============================================
def label(x: float, y: float, value: str, size: float, *, anchor: str = 'middle',
		mono: bool = False) -> str:
	"""Outline labels for legibility over light and dark backgrounds."""
	font = 'Atkinson Hyperlegible Mono' if mono else 'Atkinson Hyperlegible Next'
	text = drawing.text(x, y, value, size=size, color=INK, anchor=anchor, font=font)
	return ('<g stroke="#FFFFFF" stroke-width="6" stroke-linejoin="round" '
		f'paint-order="stroke">{text}</g>')


#============================================
def stage(caption: str, scene: str) -> str:
	"""Place a step label below the diagram and leave the title to the slide."""
	step = label(600, 669, caption, 32)
	return f'<g transform="translate(0 {-TITLE_MARGIN})">{scene}{step}</g>'


#============================================
def steps(count: int) -> collections.abc.Iterator[float]:
	"""Give each movement soft starts and stops."""
	for index in range(1, count + 1):
		t = index / count
		yield t*t*(3 - 2*t)


#============================================
def allele_order(models: tuple[topology.Chromatid, ...]) -> tuple[str, ...]:
	"""Read the gene labels from left to right on each product."""
	return tuple(''.join(gene.allele for gene in topology.project_genes(model)) for model in models)


#============================================
def break_ticks(x: float, y: float, width: float) -> str:
	"""Mark an upcoming cut above and below its chromatid."""
	half = width / 2
	return ''.join(drawing.line(x, y + side*(half + 5), x, y + side*(half + 22),
		color='#996000', width=5) for side in (-1, 1))


#============================================
def generate_clip(output: pathlib.Path, stem: str, frames: collections.abc.Iterable[Frame], *,
		event_index: int, preview: bool = False) -> pathlib.Path:
	"""Export the WebP or rasterize only the opening, event, and final preview panels."""
	output.mkdir(parents=True, exist_ok=True)
	if preview:
		sequence = tuple(frames)
		path = output / f'{stem}.preview.png'
		panels = sequence[0], sequence[event_index], sequence[-1]
		svg_tools.animation.write_preview(path, panels, width=WIDTH, height=HEIGHT)
	else:
		path = output / f'{stem}.animated.webp'
		svg_tools.animation.write_webp(path, frames, width=WIDTH, height=HEIGHT)
	return path


#============================================
def run_cli(description: str, generate: collections.abc.Callable[..., pathlib.Path]) -> None:
	"""Run an individual recipe with a consistent output directory and preview option."""
	parser = argparse.ArgumentParser(description=description)
	parser.add_argument('-o', '--output-dir', type=pathlib.Path, required=True)
	parser.add_argument('--preview', action='store_true', help='write a three-frame PNG preview')
	args = parser.parse_args()
	print(generate(args.output_dir, preview=args.preview))

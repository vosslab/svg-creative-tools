"""Compose standalone division-stage artwork for review specimens."""

import pathlib

import svg_tools.drawing
import svg_tools.parts
import svg_tools.svg_import
import svg_tools.text


INK = '#344651'


#============================================
def _stage_part(path: pathlib.Path, name: str, width: float) -> svg_tools.parts.SvgPart:
	"""Import one generated stage at a caller-selected display width."""
	return svg_tools.svg_import.import_svg(path.read_bytes(), name=name, size=width)


#============================================
def _heading(x: float, y: float, text: str) -> str:
	"""Return a review-owned stage heading."""
	return svg_tools.text.label(x, y, text, size=28, color=INK, bold=True).fragment


#============================================
def write_grid(path: pathlib.Path, stages: tuple[pathlib.Path, ...], headings: tuple[str, ...],
	*, title: str, description: str) -> None:
	"""Place independent stage art in a labelled review grid."""
	if len(stages) != len(headings):
		raise ValueError('Each stage needs one review heading')
	if not stages:
		raise ValueError('At least one stage is required')
	columns, width, cell_width = 2, 1200, 550
	rows = (len(stages) + columns - 1) // columns
	margin, gap, top = 36, 28, 52
	stage_parts = tuple(_stage_part(stage, f'stage_{index}', cell_width)
		for index, stage in enumerate(stages))
	stage_heights = tuple(part.bounds[3] - part.bounds[1] for part in stage_parts)
	row_heights = tuple(52 + max(stage_heights[index:index + columns])
		for index in range(0, len(stage_parts), columns))
	height = top + sum(row_heights) + (rows - 1) * gap + 28
	parts = []
	for index, (part, heading) in enumerate(zip(stage_parts, headings, strict=True)):
		column, row = index % columns, index // columns
		x = margin + column * (cell_width + gap)
		y = top + sum(row_heights[:row]) + row * gap
		parts.append(_heading(x + cell_width / 2, y, heading))
		stage_height = stage_heights[index]
		parts.append(svg_tools.parts.transform(part, x=x - part.bounds[0],
			y=y + 52 + (row_heights[row] - 52 - stage_height) / 2 - part.bounds[1]).fragment)
	svg_tools.drawing.write_svg(path, width, height, title, description, ''.join(parts))

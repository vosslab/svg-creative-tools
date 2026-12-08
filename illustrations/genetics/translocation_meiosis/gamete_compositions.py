#!/usr/bin/env python3
"""Restore source-native chromosome rows and their exact gamete associations."""

import argparse
import json
import pathlib

import lxml.etree
import svg_tools._xml
import svg_tools.chromosomes.renderer
import svg_tools.drawing
import svg_tools.parts
import svg_tools.svg_import
import svg_tools.text
from illustrations.genetics.translocation_meiosis import meiosis_figures


HERE = pathlib.Path(__file__).resolve().parent

#============================================
def chromosome(name: str, source: dict) -> svg_tools.parts.SvgPart:
	"""Keep source segment lengths, colors, labels, and established centromeres."""
	segments = tuple(svg_tools.chromosomes.renderer.Segment(str(label), str(color), float(length) * 48)
		for label, color, length in source['segments'])
	model = svg_tools.chromosomes.renderer.Chromosome(segments, (
		svg_tools.chromosomes.renderer.Centromere(source['centromere_after']),))
	junctions = tuple(index for index, (left, right) in enumerate(zip(segments, segments[1:]), 1)
		if left.color != right.color)
	parts = {'body': svg_tools.chromosomes.renderer.chromosome_part(name, model,
		thickness=42, texture=False, labels=False, junctions=junctions)}
	x = 0.0
	for index, segment in enumerate(segments):
		if segment.label:
			parts[f'label_{index}'] = svg_tools.text.label(x + segment.length / 2, 34,
				segment.label, size=38, color='#172B3A')
		x += segment.length
	return svg_tools.parts.group(parts)


#============================================
def equation(tokens: list[str], center: float, y: float) -> svg_tools.parts.SvgPart:
	"""Keep the original magenta chromosome identifiers within source equations."""
	bounds = [svg_tools.text.measure_text(token, size=36) for token in tokens]
	widths = [52.0 if '\u2194' in token else right - left
		for token, (left, top, right, bottom) in zip(tokens, bounds)]
	x = center - sum(widths) / 2
	parts: dict[str, svg_tools.parts.SvgPart] = {}
	for index, (token, width) in enumerate(zip(tokens, widths)):
		if '\u2194' in token:
			# Atkinson lacks this source symbol; retain it as live text in the installed symbol face.
			fragment = svg_tools.drawing.text(x + width / 2, y, '\u2194', size=36,
				color='#172B3A', font='Arial')
			parts[f'token_{index}'] = svg_tools.parts.SvgPart(fragment, (x, y - 36, x + width, y + 5), {})
		else:
			parts[f'token_{index}'] = svg_tools.text.label(x, y, token, size=36,
				color='#FF00FF' if token in ('1', '4') else '#172B3A', anchor='start')
		x += width
	return svg_tools.parts.group(parts)


#============================================
def robertsonian_outcomes(output_directory: pathlib.Path) -> pathlib.Path:
	"""Reuse the shared-geometry Robertsonian product sheet with its source labels."""
	root = meiosis_figures.robertsonian_gametes()
	root.set('data-chromosome-review', 'C68')
	for element in root:
		if element.tag.endswith('title'):
			element.text = 'Robertsonian gamete outcomes'
		elif element.tag.endswith('desc'):
			element.text = ('Shared-geometry Robertsonian gamete products with all source '
				'outcomes, probabilities, and explanatory labels retained.')
	path = output_directory / 'robertsonian_gamete_outcomes.drawn.svg'
	svg_tools.drawing.remove_canvas_background(root)
	lxml.etree.ElementTree(svg_tools.drawing.svg_root(root)).write(path, encoding='ascii', xml_declaration=True)
	return path


#============================================
def rejection_cross(source: dict) -> str:
	"""Reflow the one original shared rejection polygon behind adjacent products."""
	left, top, right, bottom = source['source_pdf_bounds']
	x1, y1, x2, y2 = source['target_bounds']
	points = ' '.join(f'{x1 + (x-left)*(x2-x1)/(right-left):.6f},'
		f'{y1 + (y-top)*(y2-y1)/(bottom-top):.6f}' for x, y in source['source_pdf_points'])
	polygon = lxml.etree.Element('polygon', {
		'id': source['target_id'], 'points': points, 'fill': source['source_fill'],
		'fill-opacity': str(source['source_fill_opacity']), 'stroke': source['source_stroke'],
		'stroke-width': str(source['source_stroke_width'] * (x2-x1)/(right-left)),
		'stroke-linejoin': 'round',
	})
	fragment = lxml.etree.tostring(polygon, encoding='unicode')
	return fragment


#============================================
def render(output_directory: pathlib.Path) -> list[pathlib.Path]:
	"""Write four gamete compositions using the bundled reference artwork."""
	source: dict = json.loads((HERE / 'gamete_composition_models.json').read_text())
	reference_root = meiosis_figures.ruby_figure('reciprocal_translocation_gamete_products')
	reference_bytes = lxml.etree.tostring(svg_tools.drawing.svg_root(reference_root))
	reference = svg_tools.svg_import.import_svg(reference_bytes, name='frozen_reference', size=450)
	output_directory.mkdir(parents=True, exist_ok=True)
	outputs = []
	for stage, name in enumerate(('gamete_associations', 'gamete_products', 'gamete_outcomes')):
		height, pair_pitch = (750, 154) if stage == 2 else (652, 126)
		parts: dict[str, svg_tools.parts.SvgPart] = {}
		parts['reference'] = svg_tools.parts.transform(reference, x=900, y=8)
		for index, number in enumerate(('1', '2', '3', '4')):
			parts[f'input_{number}'] = svg_tools.parts.transform(
				chromosome(f'input_{number}', source['models'][number]), x=95, y=15 + index * 66)
			parts[f'input_number_{number}'] = svg_tools.text.label(45, 49 + index * 66,
				number, size=42, color='#FF00FF' if number in ('1', '4') else '#172B3A')
		for column_index, column in enumerate(source['columns']):
			left = 32 + column_index * 460
			center = left + 207
			parts[f'heading_{column_index}'] = svg_tools.text.label(center, 330,
				column['name'], size=41, color='#172B3A')
			parts[f'equation_{column_index}'] = equation(column['equation'], center, 378)
			if stage > 0:
				for pair_index, pair in enumerate(column['pairs']):
					for row_index, number in enumerate(pair):
						key = f'product_{column_index}_{pair_index}_{row_index}'
						parts[key] = svg_tools.parts.transform(chromosome(key, source['models'][number]),
							x=left + 45, y=414 + pair_index * pair_pitch + row_index * 54)
		if stage == 2:
			parts['adjacent_outcome'] = svg_tools.text.label(475, 727,
				'50% really bad', size=39, color='#172B3A')
			parts['balanced_outcome'] = svg_tools.text.label(1155, 550,
				'25% balanced translocation', size=31, color='#CC00CC')
			parts['normal_outcome'] = svg_tools.text.label(1155, 705,
				'25% normal', size=36, color='#008000')
		composite = svg_tools.parts.group(parts)
		if composite.bounds[0] < 0 or composite.bounds[1] < 0 or composite.bounds[2] > 1400 or composite.bounds[3] > height:
			raise ValueError(f'Composite exceeds its viewport: {composite.bounds}')
		path = output_directory / f'{name}.drawn.svg'
		cross = rejection_cross(source['rejection_cross']) if stage == 2 else ''
		svg_tools.drawing.write_svg(path, 1400, height,
			f'Chromosome 4 and 12 {name.replace("_", " ")}',
			'Original artwork native chromosome rows restored with shared vector chromosome components. '
			'One complete gamete reference remains at upper right. Columns preserve '
			'adjacent-1, adjacent-2, and alternate product associations; source labels stay live.',
			cross + composite.fragment)
		outputs.append(path)
	outputs.append(robertsonian_outcomes(output_directory))
	return outputs


#============================================
def main(output_dir: pathlib.Path) -> None:
	render(output_dir)


if __name__ == '__main__':
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('--output-dir', required=True, type=pathlib.Path)
	args = parser.parse_args()
	main(args.output_dir)

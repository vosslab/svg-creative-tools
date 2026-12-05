"""Generate detail views of a gamete-product overview."""

import copy
import json
import pathlib

import lxml.etree
import svg_tools._xml



SVG = '{http://www.w3.org/2000/svg}'
COMPOSITION = (pathlib.Path(__file__).resolve().parents[1] / 'translocation_meiosis'
	/ 'reciprocal_composition_models.json')



def make_gamete_details(source_svg: pathlib.Path) -> None:
	"""Keep the overview and enlarge its first two columns and final column separately."""
	data = json.loads(COMPOSITION.read_text())
	placements = data['figures']['gametes']['parts']
	source = svg_tools._xml.read(source_svg)
	for suffix, left, width in (('left_middle', 0, 1866), ('right', 1866, 934)):
		panel = copy.deepcopy(source)
		canvas = panel.find(SVG+'g')
		for node, placement in zip(list(canvas), placements):
			if not left <= placement['x'] < left+width:
				canvas.remove(node)
		panel.set('width', str(width))
		panel.set('viewBox', f'{left} 0 {width} 700')
		columns = 'first two columns' if left == 0 else 'final column'
		panel.find(SVG+'title').text = f'Gamete products: {columns}'
		panel.find(SVG+'desc').text = (
			f'Enlarged {columns} of the gamete-product overview. '
			'Chromosome identities, locus positions and allele states follow the source components.')
		path = source_svg.with_name(f'gametes_{suffix}.drawn.svg')
		path.write_bytes(lxml.etree.tostring(panel, encoding='ascii', xml_declaration=True))

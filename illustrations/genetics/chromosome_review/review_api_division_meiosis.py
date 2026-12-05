"""Redraw the authored meiotic chromatids over the original review compositions."""

import shutil
import tempfile
from pathlib import Path

import lxml.etree
from illustrations.genetics.cell_division import division_panels
from illustrations.genetics.cell_division.mixed.recombination import recombination_recipes
import svg_tools._xml as xml
import svg_tools.chromosome_topology as topology
import svg_tools.chromosomes as chromosomes
import svg_tools.drawing as drawing
import svg_tools.parts as parts


HERE = Path(__file__).resolve().parent
MODELS = HERE.parent / 'cell_division'
SVG = f'{{{xml.SVG}}}'
FONT = 'Atkinson Hyperlegible Next, sans-serif'
THREAD_COLORS = {'blue': '#087faf', 'green': '#50a374', 'orange': '#df8746', 'purple': '#ab597b'}


#============================================
def _palette(colors: dict[str, str]) -> dict[tuple[str, str], str]:
	return {(source, 'body'): color for source, color in colors.items()}


#============================================
def _belt(name: str, first: parts.SvgPart, second: parts.SvgPart, width: float,
	*, joined_neck: bool = False) -> lxml.etree._Element:
	first_center, second_center = first.anchors['centromere'], second.anchors['centromere']
	if joined_neck:
		# These vertical anaphase I sisters meet at one neck.
		first_center = second_center = tuple((a+b)/2 for a, b in zip(first_center, second_center))
	belt = chromosomes._sister_belt_part(name, first_center, second_center, width)
	return xml.parse(belt.fragment)


#============================================
def _write(root: lxml.etree._Element, output: Path) -> None:
	for label in root.iter(SVG+'text'):
		label.set('font-family', FONT)
	lxml.etree.ElementTree(drawing.svg_root(root)).write(output, encoding='utf-8', xml_declaration=True)


#============================================
def _early_prophase(output: Path) -> None:
	root = xml.read(MODELS/'early_meiosis/prophase_leptotene_zygotene.drawn.svg')
	colors = {color: source for source, color in THREAD_COLORS.items()}
	threads = [node for node in root.iter(SVG+'path') if node.get('stroke') in colors]
	if len(threads) != 16:
		raise ValueError('Early prophase source must contain 16 traced chromatin threads')
	for index, thread in enumerate(threads):
		# Each trace shows a chromosome before individual sisters resolve.
		model = topology.chromosome(colors[thread.get('stroke')], length=100)
		region, = topology.project_regions(model)
		thread.set('id', f'early-thread-{index}')
		thread.set('data-source-id', region.source_id)
		thread.set('data-copy-id', model.spans[0].copy_id)
		thread.set('stroke', THREAD_COLORS[region.source_id])
	drawing.remove_canvas_background(root)
	_write(root, output)


#============================================
def _late_prophase(output: Path) -> None:
	root = xml.read(MODELS/'early_meiosis/prophase_diplotene_diakinesis.drawn.svg')
	bivalents = [node for node in root.iter(SVG+'g') if node.get('data-bivalent')]
	if len(bivalents) != 8:
		raise ValueError('Late prophase source must contain eight enlarged and miniature bivalents')
	for index, bivalent in enumerate(bivalents):
		is_long = bivalent.get('data-bivalent') == 'long'
		sources = ('green', 'blue') if is_long else ('orange', 'purple')
		parent = topology.chromosome(sources[0], length=160 if is_long else 100,
			centromere=.5 if is_long else .21)
		homologs = (parent, topology.homolog(parent, sources[1]))
		bodies = bivalent.findall(SVG+'path')
		centromeres = bivalent.findall(SVG+'ellipse')
		for position, (model, centromere) in enumerate(zip(homologs, centromeres, strict=True)):
			name = f'late-bivalent-{index}-{model.id}'
			outer, inner = bodies[position*2:position*2+2]
			width = float(outer.get('stroke-width'))
			pair = topology.replicate(model)
			sisters = []
			for chromatid, path_node in ((pair.first, outer), (pair.second, inner)):
				part = chromosomes.render_path(f'{name}-{len(sisters)+1}', chromatid, path_node.get('d'),
					width=width, palette=_palette(THREAD_COLORS), texture=False, draw_centromeres=False)
				sisters.append(part)
				bivalent.replace(path_node, xml.parse(part.fragment))
			bivalent.replace(centromere, _belt(f'{name}-belt', *sisters, width))
	drawing.remove_canvas_background(root)
	_write(root, output)


#============================================
def _copy_generated(source: Path, destination: Path) -> None:
	"""Keep review specimen filenames stable while sharing original recipe output."""
	shutil.copyfile(source, destination)


#============================================
def _recombination(output: Path) -> None:
	"""Expose the original recombination figure through the established review alias."""
	with tempfile.TemporaryDirectory() as temporary_directory:
		temporary_output = Path(temporary_directory)
		recombination_recipes.build(temporary_output)
		_copy_generated(temporary_output / 'recombinant_chromosomes.svg', output)


#============================================
def _complete_panel(output: Path) -> None:
	"""Expose the original meiosis panel through the established review alias."""
	division_panels.write_meiosis(output)


#============================================
def build(output_dir: Path) -> None:
	"""Generate C11-C14; C21 uses the same artwork as C13."""
	output_dir.mkdir(parents=True, exist_ok=True)
	_early_prophase(output_dir/'c11.drawn.svg')
	_late_prophase(output_dir/'c12.drawn.svg')
	_recombination(output_dir/'c13.image.svg')
	_complete_panel(output_dir/'c14.image.svg')

"""Rebuild review specimens C07-C10 from cell division evidence and topology."""

import math
import pathlib
import shutil
import tempfile

import lxml.etree
import svgpathtools

import svg_tools._xml
import svg_tools.chromosomes.surface
import svg_tools.chromosomes.topology
import svg_tools.chromosomes.renderer
import svg_tools.drawing
import svg_tools.parts

from illustrations.genetics.cell_division import division_panels
from illustrations.genetics.cell_division.mixed.intro import intro_recipes
from illustrations.genetics.chromosome_review import review_division_stages


HERE = pathlib.Path(__file__).resolve().parent
MITOSIS_MODELS = HERE.parent / 'cell_division'
SVG = '{http://www.w3.org/2000/svg}'
LABEL_FONT = 'Atkinson Hyperlegible Next, sans-serif'


#============================================
def _write(root: lxml.etree._Element, path: pathlib.Path) -> None:
	"""Keep source vectors and raster links in the repository's SVG format."""
	for label in root.iter(SVG + 'text'):
		label.set('font-family', LABEL_FONT)
	payload = lxml.etree.tostring(svg_tools.drawing.svg_root(root), encoding='ascii')
	path.write_bytes(payload)


#============================================
def _copy_generated(source: pathlib.Path, destination: pathlib.Path) -> None:
	"""Keep review specimen filenames stable while sharing the original recipe output."""
	shutil.copyfile(source, destination)


#============================================
def _intro(output_dir: pathlib.Path) -> None:
	"""Expose the original replication figures through the established review aliases."""
	with tempfile.TemporaryDirectory() as temporary_directory:
		temporary_output = pathlib.Path(temporary_directory)
		intro_recipes.build(temporary_output)
		_copy_generated(temporary_output / 'chromosome_before_replication.svg', output_dir / 'c07.image.svg')
		_copy_generated(temporary_output / 'chromosome_replication.svg', output_dir / 'c08.image.svg')


#============================================
def _centerline(path_d: str) -> svgpathtools.Path:
	"""Measure the same smooth path that the chromosome renderer paints."""
	path = svg_tools.chromosomes.surface.authored_centerline(path_d, closed=False)
	return path


#============================================
def _material(name: str, path: svgpathtools.Path, position: complex) -> svg_tools.chromosomes.topology.Chromatid:
	"""Use the source path and localized centromere to establish the modeled material."""
	length = path.length()
	distance = svg_tools.chromosomes.surface.nearest_distance(path, position)
	model = svg_tools.chromosomes.topology.chromosome(name, length=length, centromere=distance/length)
	return model


#============================================
def _body(name: str, model: svg_tools.chromosomes.topology.Chromatid, path_d: str, width: float, color: str,
	*, texture: bool) -> lxml.etree._Element:
	"""Paint material along a measured pose whose marker is composed at its source location."""
	source = model.spans[0].source.id
	part = svg_tools.chromosomes.renderer.render_path(name, model, path_d, width=width,
		palette={(source, 'body'): color}, texture=texture, draw_centromeres=False)
	return svg_tools._xml.parse(part.fragment)


#============================================
def _marker(name: str, path_data: tuple[str, ...], position: complex,
	width: float) -> lxml.etree._Element:
	"""Center one collar on the exact measured locus, using both sister tangents for a belt."""
	tangent = 0j
	for path_d in path_data:
		path = _centerline(path_d)
		distance = svg_tools.chromosomes.surface.nearest_distance(path, position)
		parameter = path.ilength(distance)
		if abs(path.point(parameter) - position) > .001:
			raise ValueError(f'{name}: measured centromere is off the centerline')
		tangent += path.unit_tangent(parameter)
	across = width * (1.5 if len(path_data) == 2 else 1.3)
	part = svg_tools.chromosomes.renderer.centromere_part(name, thickness=width, across=across)
	placed = svg_tools.parts.transform(part, x=position.real, y=position.imag,
		rotation=math.degrees(math.atan2(tangent.imag, tangent.real)))
	return svg_tools._xml.parse(placed.fragment)


#============================================
def _mitosis_panel(output_dir: pathlib.Path) -> None:
	"""Arrange independent mitosis stages in the established review specimen."""
	with tempfile.TemporaryDirectory() as temporary_directory:
		stages = division_panels.write_mitosis_stages(pathlib.Path(temporary_directory))
		review_division_stages.write_grid(output_dir / 'c09.image.svg', stages,
			('Prophase', 'Metaphase', 'Anaphase', 'Telophase and cytokinesis'),
			title='Mitosis chromosome sorting',
			description='Four independent mitosis stages arranged for chromosome review.')


#============================================
def _anaphase_telophase(output_dir: pathlib.Path) -> None:
	"""Track both copies of each chromosome from anaphase into the daughter nuclei."""
	root = svg_tools._xml.read(MITOSIS_MODELS / 'mitosis/mitosis_anaphase_telophase.drawn.svg')
	poles = ('upper', 'lower')
	telophase = tuple(root.find(f"{SVG}g[@id='telophase-{pole}-uncondensed-chromatin']")
		for pole in poles)
	for index in range(1, 7):
		names = tuple(f'anaphase-{pole}-daughter-{index}' for pole in poles)
		groups = tuple(root.find(f"{SVG}g[@id='{name}']") for name in names)
		paths = tuple(group.find(SVG + 'path').get('d') for group in groups)
		markers = tuple(group.find(SVG + 'ellipse') for group in groups)
		positions = tuple(complex(float(marker.get('cx')), float(marker.get('cy')))
			for marker in markers)
		pair = svg_tools.chromosomes.topology.replicate(_material(f'anaphase-{index}', _centerline(paths[0]), positions[0]))
		for group, model, path_d, position, nucleus in zip(groups, (pair.first, pair.second),
			paths, positions, telophase, strict=True):
			name = group.get('id')
			width = float(group.find(SVG + 'path').get('stroke-width'))
			for child in list(group):
				group.remove(child)
			group.append(_body(f'{name}-shared', model, path_d, width, '#56529A', texture=True))
			group.append(_marker(name, (path_d,), position, width))
			pose = nucleus[index-1]
			# Draw decondensed chromatin with the source stroke and no condensed body features.
			chromatin = lxml.etree.Element(SVG + 'path', {
				'id': f'telophase-{model.id}',
				'data-source-id': model.spans[0].source.id,
				'd': pose.get('d'),
				'fill': 'none',
				'stroke': pose.get('stroke'),
				'stroke-width': pose.get('stroke-width'),
				'stroke-linecap': 'round',
				'stroke-linejoin': 'round',
			})
			nucleus.replace(pose, chromatin)
	svg_tools.drawing.remove_canvas_background(root)
	_write(root, output_dir / 'c10.drawn.svg')


#============================================
def build(output_dir: pathlib.Path) -> None:
	"""Write the four review specimens to a staging or delivery directory."""
	output_dir.mkdir(parents=True, exist_ok=True)
	_intro(output_dir)
	_mitosis_panel(output_dir)
	_anaphase_telophase(output_dir)

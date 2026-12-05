"""Crop division and twin-spot schematics to their plotted artwork."""

from pathlib import Path

import lxml.etree
import svg_tools._xml
import svg_tools.drawing


SVG = '{http://www.w3.org/2000/svg}'



def _write(root: lxml.etree._Element, path: Path) -> None:
	lxml.etree.ElementTree(svg_tools.drawing.svg_root(root)).write(path, encoding='ascii', xml_declaration=True)


def _remove_labels(root: lxml.etree._Element, labels: set[str]) -> None:
	"""Remove the known explanatory labels, retaining the numbered callouts."""
	for parent in list(root.iter()):
		for node in list(parent):
			if node.tag == f'{SVG}text' and node.get('id') in labels:
				parent.remove(node)


def _crop_c13(path: Path) -> None:
	root = svg_tools._xml.read(path)
	_remove_labels(root, {
		'label-14', 'label-15', 'label-16',
		'label-17', 'label-18',
		'label-19', 'label-20', 'label-21', 'label-22',
		'label-23', 'label-24', 'label-25', 'label-26',
	})
	root.find(f'{SVG}desc').text = (
		'Recombinant chromosomes through meiosis. Numbers identify successive steps.'
	)
	_write(root, path)


def _crop_c25(path: Path) -> None:
	root = svg_tools._xml.read(path)
	svg_tools.drawing.remove_canvas_background(root)
	nodes = list(root)
	for index in (8, 9, 10, 11, 12, 22, 23):
		root.remove(nodes[index])
	root.set('height', '430')
	root.set('viewBox', '0 0 826 430')
	_write(root, path)


def separate_division_prose(recombination_svg: Path, twin_spots_svg: Path) -> None:
	"""Crop the supplied artwork files in place."""
	_crop_c13(recombination_svg)
	_crop_c25(twin_spots_svg)

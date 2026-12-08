"""Shared editable gene-label styling for translocation worksheets."""

import collections.abc

import lxml.etree
import svg_tools._xml


def recolor_gene_labels(fragment: str, colors: collections.abc.Mapping[str, str]) -> str:
	"""Apply locus foreground colors to each renderer-provided gene label."""
	root = svg_tools._xml.parse(fragment)
	for label_node in root.xpath('.//*[@class="gene-label"]'):
		gene = ''.join(label_node.itertext())
		color = colors.get(gene)
		if color is None:
			continue
		label_node.set('font-family', 'Atkinson Hyperlegible Mono')
		label_node.set('fill', color)
		for child in label_node.iterdescendants('tspan'):
			child.set('fill', color)
	return lxml.etree.tostring(root, encoding='ascii', xml_declaration=False).decode('ascii')

"""Font-backed editable SVG labels."""

import lxml.etree
import pytest

import svg_tools.text


def test_sequence_label_preserves_live_text_and_spacing() -> None:
	part = svg_tools.text.label(10, 40, 'A   < B & \u03b1', size=24, color='black',
		role='sequence', anchor='start')
	node = lxml.etree.fromstring(part.fragment)
	assert node.tag == 'text'
	assert node.text == 'A   < B & \u03b1'
	assert node.attrib['font-family'] == 'Atkinson Hyperlegible Mono'
	assert node.get('{http://www.w3.org/XML/1998/namespace}space') == 'preserve'
	assert part.anchors['baseline'] == (10, 40)
	assert part.anchors['end'][0] > svg_tools.text.label(10, 40, 'A < B & \u03b1', size=24,
		color='black', role='sequence', anchor='start').anchors['end'][0]


def test_styled_wrapping_preserves_words_styles_and_scripts() -> None:
	runs = [svg_tools.text.TextRun('The '), svg_tools.text.TextRun('BRCA1', bold=True, italic=True),
		svg_tools.text.TextRun(' gene has H'), svg_tools.text.TextRun('2', color='blue', script='sub'),
		svg_tools.text.TextRun('O and more words.')]
	part = svg_tools.text.wrapped_text(10, 30, runs, width=130, size=20, color='black')
	node = lxml.etree.fromstring(part.fragment)
	assert ''.join(node.itertext()) == ''.join(run.text for run in runs)
	assert len(node) > 1
	children = list(node.iter('tspan'))
	assert any(child.get('font-weight') == 'bold' and child.text == 'BRCA1' for child in children)
	assert any(child.get('baseline-shift') == 'sub' and child.text == '2' for child in children)
	assert any(child.get('baseline-shift') == 'baseline' and child.text == 'O' for child in children)
	with pytest.raises(ValueError, match='width'):
		svg_tools.text.wrapped_text(0, 20, [svg_tools.text.TextRun('unbreakable')],
			width=1, size=20, color='black')
	with pytest.raises(ValueError, match='height'):
		svg_tools.text.wrapped_text(0, 20, [svg_tools.text.TextRun('A\n\n')],
			width=130, height=40, line_height=20, size=20, color='black')

"""Behavior checks for vector plot import and scoped styling."""

import matplotlib
import lxml.etree
import pytest
from matplotlib.figure import Figure

from svg_tools.plots import figure_to_part, plot_style


#============================================
def test_plot_import_preserves_data_and_live_labels() -> None:
	before = matplotlib.rcParams['axes.prop_cycle']
	values = [2, 5, 3]
	with plot_style(color='#117744'):
		figure = Figure()
		axes = figure.subplots()
		line, = axes.plot([1, 2, 3], values)
		title = axes.set_title('Measured response', fontfamily='sans-serif')
		original = title.get_fontproperties().copy()
		part = figure_to_part(figure, name='response', size=300)
		assert title.get_fontproperties() == original
		assert line.get_color() == '#117744'
	assert matplotlib.rcParams['axes.prop_cycle'] == before
	assert list(line.get_ydata()) == [2, 5, 3]
	root = lxml.etree.fromstring(part.fragment)
	texts = list(root.iter('{http://www.w3.org/2000/svg}text'))
	assert any('Measured response' == text.text for text in texts)


#============================================
def test_plot_import_rejects_raster_artists() -> None:
	figure = Figure()
	figure.subplots().imshow([[1, 2], [3, 4]])
	with pytest.raises(ValueError, match='Unsupported SVG element: image'):
		figure_to_part(figure, name='raster')

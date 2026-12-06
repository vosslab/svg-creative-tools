"""Protect distinct exon/intron anatomy and composable editable SVG output."""


import lxml.etree
import svg_tools.chromosomes.renderer
import svg_tools.gene_tracks


#============================================
def test_exon_order_gaps_and_scaled_coordinates() -> None:
	exons = [svg_tools.chromosomes.renderer.Segment(label, color, length)
		for label, color, length in (
			("A", "#FFFFFF", 40), ("B", "#000000", 60), ("C", "#C1E7EE", 80))]
	fragment, width, boundaries = svg_tools.gene_tracks.gene_track_svg(
		"track", exons, [20, 0], width=400)
	root = lxml.etree.fromstring(fragment)
	blocks = root.findall(".//rect")
	assert width == 400
	assert boundaries == [0, 120, 240, 400]
	assert [float(block.attrib["x"]) for block in blocks] == boundaries[:-1]
	assert [float(block.attrib["width"]) for block in blocks] == [80, 120, 160]
	assert [block.attrib["fill"] for block in blocks] == [exon.color for exon in exons]
	assert [node.text for node in root.iter("text")] == [exon.label for exon in exons]
	assert [(float(line.attrib["x1"]), float(line.attrib["x2"])) for line in root.iter("line")] == [(80, 120)]


#============================================
def test_single_exon_and_safe_live_text_composition() -> None:
	label = "A&B<\u03b1"
	exon = svg_tools.chromosomes.renderer.Segment(label, "#C1E7EE", 90)
	parts = []
	for name in ("first", "second"):
		fragment, width, boundaries = svg_tools.gene_tracks.gene_track_svg(name, [exon], [])
		assert width == 90 and boundaries == [0, 90]
		parts.append(fragment)
	root = lxml.etree.fromstring("<svg>" + "".join(parts) + "</svg>")
	assert [node.text for node in root.iter("text")] == [label, label]
	ids = [node.attrib["id"] for node in root.iter() if "id" in node.attrib]
	assert len(ids) == len(set(ids))

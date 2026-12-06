"""Protect given-parent classification and genotype fidelity in the SVG working tables."""

import pytest
import lxml.etree

import illustrations.genetics.tetrads.render_tetrad_tables


#============================================
def test_table_preserves_counts_and_classifies_by_given_parents() -> None:
	"""Classify using the supplied parents even when PD has the smallest count."""
	example = {"genes": "ab", "parents": ["++", "ab"], "total": 10, "rows": [
		{"spores": ["++", "++", "ab", "ab"], "count": 1},
		{"spores": ["++", "+b", "a+", "ab"], "count": 2},
		{"spores": ["+b", "+b", "a+", "a+"], "count": 7},
	]}
	asci = []
	ns = "{http://www.w3.org/2000/svg}"
	for row in example["rows"]:
		artwork = lxml.etree.Element(ns + "svg", {"viewBox": "0 0 122 94"})
		for genotype in row["spores"]:
			lxml.etree.SubElement(artwork, ns + "g", {"data-genotype": genotype})
		asci.append(artwork)
	for reveal, expected in ((False, ["?", "?", "?"]), (True, ["PD", "TT", "NPD"])):
		root = lxml.etree.fromstring(
			illustrations.genetics.tetrads.render_tetrad_tables.render_table(example, tuple(asci), reveal))
		rows = root.findall(".//" + ns + "g[@data-set]")
		for row, count, kind in zip(rows, ("1", "2", "7"), expected, strict=True):
			assert [label.text for label in row.findall(ns + "text")[-2:]] == [count, kind]

	asci[0][0].set("data-genotype", "a+")
	with pytest.raises(ValueError, match="does not match"):
		illustrations.genetics.tetrads.render_tetrad_tables.render_table(example, tuple(asci), False)

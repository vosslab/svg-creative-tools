"""Conservation and identity checks for chromosome material operations."""

import pytest

import svg_tools.chromosomes.topology


#============================================
def test_reverse_cut_keeps_boundary_annotations_on_their_native_side() -> None:
	chromatid = svg_tools.chromosomes.topology.chromosome('A', length=31, centromere=.3,
		genes={'at-cut': .3})
	# The complementary fractions reach the same source point with different float rounding.
	reversed_chromatid = svg_tools.chromosomes.topology.reverse(chromatid)
	reverse_q, reverse_p = svg_tools.chromosomes.topology.split(reversed_chromatid, .7)
	for project in (svg_tools.chromosomes.topology.project_genes,
		svg_tools.chromosomes.topology.project_centromeres):
		annotation, = project(reverse_q)
		assert annotation.position == pytest.approx(reverse_q.length)
		assert project(reverse_p) == ()


#============================================
def test_validate_conservation_rejects_replaced_material_at_equal_length() -> None:
	first = svg_tools.chromosomes.topology.chromosome('A', length=10)
	second = svg_tools.chromosomes.topology.chromosome('B', length=15)
	first_head, first_tip = svg_tools.chromosomes.topology.split(first, .4)
	second_head, second_tip = svg_tools.chromosomes.topology.split(second, 7/15)
	left = svg_tools.chromosomes.topology.join(first_head, second_tip)
	right = svg_tools.chromosomes.topology.join(second_head, first_tip)
	before = (first, second)
	reversed_right = svg_tools.chromosomes.topology.reverse(right)
	svg_tools.chromosomes.topology.validate_conservation(before, (reversed_right, left))

	copy = svg_tools.chromosomes.topology.copy(right, 'extra-copy')
	with pytest.raises(ValueError, match='material must be conserved'):
		svg_tools.chromosomes.topology.validate_conservation(before, (left, copy))


#============================================
def test_robertsonian_fusion_retains_both_sites_with_separate_activities() -> None:
	first = svg_tools.chromosomes.topology.chromosome('A', length=10, centromere=.2)
	second = svg_tools.chromosomes.topology.chromosome('B', length=20, centromere=.15)
	a_p, a_q = svg_tools.chromosomes.topology.split(first, .2)
	b_p, b_q = svg_tools.chromosomes.topology.split(second, .15)
	b_q = svg_tools.chromosomes.topology.with_centromere_activity(b_q, 'B.cen', active=False)
	fusion = svg_tools.chromosomes.topology.join(svg_tools.chromosomes.topology.reverse(a_q), b_q)
	assert svg_tools.chromosomes.topology.project_centromeres(fusion) == (
		svg_tools.chromosomes.topology.ProjectedCentromere('A', 'A', 'A.cen', 8, True),
		svg_tools.chromosomes.topology.ProjectedCentromere('B', 'B', 'B.cen', 8, False),
	)
	short_arms = svg_tools.chromosomes.topology.join(a_p, svg_tools.chromosomes.topology.reverse(b_p))
	assert svg_tools.chromosomes.topology.project_centromeres(short_arms) == ()


#============================================
def test_join_rejects_reusing_the_same_physical_interval() -> None:
	first = svg_tools.chromosomes.topology.chromosome('A', length=10)
	with pytest.raises(ValueError, match='Overlapping material'):
		svg_tools.chromosomes.topology.join(first, svg_tools.chromosomes.topology.reverse(first))
	copy = svg_tools.chromosomes.topology.copy(first, 'C')
	assert svg_tools.chromosomes.topology.join(first, copy).length == 20

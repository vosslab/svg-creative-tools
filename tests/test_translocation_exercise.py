"""The two joins keep the gene order and the assumed centromeres together."""

import pytest

from illustrations.genetics.inversions_and_translocations import rearrangement_figures
import svg_tools.chromosomes.topology


#============================================
@pytest.mark.parametrize(('second_site', 'expected_centromeres'), [
	(4, ((1, 1), (2, 0))),  # Second centromere between P and Q
	(8, ((2, 0), (1, 1))),  # Second centromere between T and U
])
def test_changing_the_centromere_location_switches_the_monocentric_pair(
		second_site: int, expected_centromeres: tuple[tuple[int, int], ...]) -> None:
	topology = svg_tools.chromosomes.topology
	_, pair_1, pair_2 = rearrangement_figures._exercise_complement(3, second_site)
	pairs = (pair_1, pair_2)
	assert tuple(tuple(''.join(gene.allele for gene in topology.project_genes(chromosome))
		for chromosome in pair) for pair in pairs) == (('ABCDETUV', 'MNOPQRSFG'), ('ABCDESRQPONM', 'GFTUV'))
	assert tuple(tuple(len(topology.project_centromeres(chromosome))
		for chromosome in pair) for pair in pairs) == expected_centromeres

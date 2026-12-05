"""Write original four-chromatid recombination diagrams."""

import pathlib

from illustrations.genetics.cell_division.mixed import original_diagrams


#============================================
def build(output_dir: pathlib.Path) -> None:
	"""Write the teaching and review versions from one local diagram."""
	output_dir.mkdir(parents=True, exist_ok=True)
	original_diagrams.write_recombination(output_dir, 'recombinant_chromosomes.svg')
	original_diagrams.write_recombination(output_dir, 'recombinant_chromosomes_review.svg')

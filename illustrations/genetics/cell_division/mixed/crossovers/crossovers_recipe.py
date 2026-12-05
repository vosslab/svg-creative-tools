"""Write an original chiasma and crossover detail diagram."""

import pathlib

from illustrations.genetics.cell_division.mixed import original_diagrams


#============================================
def build(output_dir: pathlib.Path) -> None:
	"""Write an independently authored crossover close-up."""
	output_dir.mkdir(parents=True, exist_ok=True)
	original_diagrams.write_crossovers(output_dir)

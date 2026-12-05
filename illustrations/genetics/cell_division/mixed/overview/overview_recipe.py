"""Write an original meiosis outcome overview."""

import pathlib

from illustrations.genetics.cell_division.mixed import original_diagrams


#============================================
def build(output_dir: pathlib.Path) -> None:
	"""Write a two-division overview with homolog and sister separation."""
	output_dir.mkdir(parents=True, exist_ok=True)
	original_diagrams.write_meiosis_overview(output_dir)

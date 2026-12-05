"""Build prophase, recombination, and meiosis review specimens."""

from pathlib import Path

from illustrations.genetics.cell_division import division_panels
from illustrations.genetics.cell_division import make_chromosome_prophase_i
from illustrations.genetics.cell_division.mixed import original_diagrams


#============================================
def build(output_dir: Path) -> None:
	"""Write the established meiosis review filenames from the original recipes."""
	output_dir.mkdir(parents=True, exist_ok=True)
	make_chromosome_prophase_i.build(output_dir / 'c11.drawn.svg', stage_slice='early')
	make_chromosome_prophase_i.build(output_dir / 'c12.drawn.svg', stage_slice='late')
	original_diagrams.write_recombination(output_dir, 'c13.image.svg')
	division_panels.write_meiosis(output_dir / 'c14.image.svg')

"""Build prophase, recombination, and meiosis review specimens."""

from pathlib import Path
import tempfile

from illustrations.genetics.cell_division import division_panels
from illustrations.genetics.cell_division import make_chromosome_prophase_i
from illustrations.genetics.cell_division.mixed import original_diagrams
from illustrations.genetics.chromosome_review import review_division_stages


#============================================
def build(output_dir: Path) -> None:
	"""Write the established meiosis review filenames from the original recipes."""
	output_dir.mkdir(parents=True, exist_ok=True)
	with tempfile.TemporaryDirectory() as temporary_directory:
		stages = make_chromosome_prophase_i.write_stages(Path(temporary_directory))
		review_division_stages.write_grid(output_dir / 'c11.drawn.svg', stages[:2],
			('Leptotene', 'Zygotene'),
			title='Early prophase I substages',
			description='Independent leptotene and zygotene artwork arranged for chromosome review.')
		review_division_stages.write_grid(output_dir / 'c12.drawn.svg', stages[3:],
			('Diplotene', 'Diakinesis'),
			title='Late prophase I substages',
			description='Independent diplotene and diakinesis artwork arranged for chromosome review.')
	original_diagrams.write_recombination(output_dir, 'c13.image.svg')
	with tempfile.TemporaryDirectory() as temporary_directory:
		stages = division_panels.write_meiosis_stages(Path(temporary_directory))
		review_division_stages.write_grid(output_dir / 'c14.image.svg', stages,
			('Prophase I', 'Metaphase I', 'After meiosis I', 'Metaphase II', 'Anaphase II',
				'Four products'),
			title='Meiosis chromosome sorting',
			description='Six independent meiosis stages arranged for chromosome review.')

#!/usr/bin/env python3
"""Generate supplementary ploidy, dosage, deletion, and duplication figures."""

import argparse
import shutil
from pathlib import Path

from illustrations.genetics.deletions import deletion_figures
from illustrations.genetics.dosage_compensation import dosage_figures
from illustrations.genetics.duplications import duplication_figures
from illustrations.genetics.polyploidy import make_polyploidy_chromosomes


TEMPLATES = Path(__file__).resolve().parent / 'templates'


#============================================
def generate(output_dir: Path) -> None:
	"""Draw the supplementary figures with the selected ploidy examples."""
	output_dir.mkdir(parents=True, exist_ok=True)
	make_polyploidy_chromosomes.main(output_dir, exclude=(
		'chrysanthemum_18.drawn.svg',
		'chrysanthemum_36_54.drawn.svg',
		'chrysanthemum_54_72.drawn.svg',
		'chrysanthemum_72_90.drawn.svg',
		'chrysanthemum_monoploid.drawn.svg',
	))
	make_polyploidy_chromosomes.make_raster_replacements(output_dir)

	for stem in ('x_inactivation_lineages', 'calico_x_lineages', 'pseudoautosomal_crossover'):
		name = f'{stem}.drawn.svg'
		target = output_dir / name
		shutil.copyfile(TEMPLATES / name, target)
		dosage_figures.refresh(target)

	deletion_figures.main(output_dir)
	duplication_figures.main(output_dir)


#============================================
def main() -> None:
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('-o', '--output-dir', dest='output_dir', type=Path, required=True)
	generate(parser.parse_args().output_dir)


if __name__ == '__main__':
	main()

#!/usr/bin/env python3
"""Generate the chromosome specimen collection as individual SVGs."""

import argparse
from pathlib import Path

from illustrations.genetics.cell_division import make_chromosome_xlinked
from illustrations.genetics.chromosome_review import make_chromosome_engine_mini2
from illustrations.genetics.chromosome_review import review_api_assortment
from illustrations.genetics.chromosome_review import review_api_deletion
from illustrations.genetics.chromosome_review import review_api_division_intro
from illustrations.genetics.chromosome_review import review_api_division_meiosis
from illustrations.genetics.chromosome_review import review_api_dosage
from illustrations.genetics.chromosome_review import review_api_duplication
from illustrations.genetics.chromosome_review import review_api_forms
from illustrations.genetics.chromosome_review import review_api_inversion
from illustrations.genetics.chromosome_review import review_api_linkage
from illustrations.genetics.chromosome_review import review_api_mini_views
from illustrations.genetics.chromosome_review import review_api_movement
from illustrations.genetics.chromosome_review import review_api_ploidy
from illustrations.genetics.chromosome_review import review_api_ring
from illustrations.genetics.chromosome_review import review_api_translocation
from illustrations.genetics.linkage import cis_recipe
from illustrations.genetics.tetrads import make_centromere
from illustrations.genetics.translocation_meiosis import meiosis_figures


#============================================
def generate(output_dir: Path) -> None:
	"""Render each family and include companion drawings for shared specimens."""
	output_dir.mkdir(parents=True, exist_ok=True)
	for family in (
		review_api_forms, review_api_division_intro, review_api_division_meiosis,
		review_api_assortment, review_api_linkage, review_api_movement,
		review_api_ploidy, review_api_dosage, review_api_deletion, review_api_ring,
		review_api_duplication, review_api_inversion, review_api_translocation, review_api_mini_views,
	):
		family.build(output_dir)

	make_chromosome_engine_mini2.generate(output_dir)
	xlinked = Path(make_chromosome_xlinked.__file__).parent / 'xlinked'
	make_chromosome_xlinked.generate_complements(xlinked / 'drosophila_chromosome_complements.json', output_dir)
	cis_recipe.main(output_dir)
	make_centromere.main(output_dir)
	meiosis_figures.fusion(output_dir)


#============================================
def main() -> None:
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('-o', '--output-dir', dest='output_dir', type=Path, required=True)
	generate(parser.parse_args().output_dir)


if __name__ == '__main__':
	main()

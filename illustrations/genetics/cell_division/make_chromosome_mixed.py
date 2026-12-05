#!/usr/bin/env python3
"""Generate editable figures for chromosome replication, meiosis, and recombination."""

import argparse
import pathlib


from illustrations.genetics.cell_division.mixed.crossovers import crossovers_recipe
from illustrations.genetics.cell_division.mixed.intro import intro_recipes
from illustrations.genetics.cell_division.mixed.overview import overview_recipe
from illustrations.genetics.cell_division.mixed.recombination import recombination_recipes


def main(output_dir: pathlib.Path) -> None:
	"""Write the seven chromosome teaching figures to the requested directory."""
	for recipe in (intro_recipes, overview_recipe, crossovers_recipe, recombination_recipes):
		recipe.build(output_dir)


if __name__ == '__main__':
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('--output-dir', type=pathlib.Path, required=True)
	main(parser.parse_args().output_dir)

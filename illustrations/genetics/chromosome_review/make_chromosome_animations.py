#!/usr/bin/env python3
"""Regenerate all three chromosome review WebPs."""

import argparse
import pathlib
import tempfile

from illustrations.genetics.chromosome_review import c01_insertional_translocation
from illustrations.genetics.chromosome_review import c22_single_crossover
from illustrations.genetics.chromosome_review import c66_robertsonian_fusion


#============================================
def generate(output: pathlib.Path) -> None:
	"""Render the three clips before publishing them to the destination."""
	output.mkdir(parents=True, exist_ok=True)
	recipes = (c01_insertional_translocation, c22_single_crossover, c66_robertsonian_fusion)
	with tempfile.TemporaryDirectory(dir=output) as temporary:
		staged = pathlib.Path(temporary)
		assets = [recipe.generate(staged) for recipe in recipes]
		for asset in assets:
			target = output / asset.name
			asset.replace(target)
			print(target)


#============================================
def main() -> None:
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('-o', '--output-dir', type=pathlib.Path, required=True)
	generate(parser.parse_args().output_dir)


if __name__ == '__main__':
	main()

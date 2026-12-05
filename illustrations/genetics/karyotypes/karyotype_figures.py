#!/usr/bin/env python3
"""Render figures about karyotypes, chromosome movement and mitosis."""
import argparse
import pathlib

from illustrations.genetics.karyotypes import centromere_positions_recipe
from illustrations.genetics.karyotypes import chromosome_forms_recipe
from illustrations.genetics.karyotypes import chromosome_movement_recipe
from illustrations.genetics.karyotypes import human_chromosome_2_fusion_recipe
from illustrations.genetics.karyotypes import karyotype_preparation_recipe
from illustrations.genetics.karyotypes import mitosis_stages_recipe
from illustrations.genetics.karyotypes import sky_probe_mixture_recipe


def main(output_dir: pathlib.Path) -> None:
	output_dir.mkdir(parents=True, exist_ok=True)
	jobs = (
		(chromosome_forms_recipe.main, 'chromosome_forms.drawn.svg'),
		(sky_probe_mixture_recipe.main, 'sky_probe_mixture_workflow.drawn.svg'),
		(centromere_positions_recipe.main, 'centromere_positions.drawn.svg'),
		(mitosis_stages_recipe.main, 'mitosis_karyotype_stages.drawn.svg'),
		(karyotype_preparation_recipe.main, 'karyotype_preparation.image.svg'),
		(human_chromosome_2_fusion_recipe.main, 'human_chromosome_2_fusion.drawn.svg'),
	)
	for render, filename in jobs:
		render(output_dir / filename)
	for kind in ('metacentric', 'submetacentric', 'acrocentric'):
		chromosome_movement_recipe.main(kind, output_dir / f'{kind}_movement.drawn.svg')


if __name__ == '__main__':
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('--output-dir', required=True, type=pathlib.Path)
	main(parser.parse_args().output_dir)

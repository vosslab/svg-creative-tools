#!/usr/bin/env python3
"""Generate an original editable diagram of chromosome behavior during mitosis."""

import argparse
import pathlib

import illustrations.genetics.cell_division.division_panels


#============================================
def main(output_dir: pathlib.Path) -> None:
	"""Write the established panel filename to the requested output directory."""
	output_dir.mkdir(parents=True, exist_ok=True)
	output = output_dir / 'mitosis_panel.svg'
	illustrations.genetics.cell_division.division_panels.write_mitosis(output)


if __name__ == '__main__':
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('--output-dir', type=pathlib.Path, required=True)
	main(parser.parse_args().output_dir)

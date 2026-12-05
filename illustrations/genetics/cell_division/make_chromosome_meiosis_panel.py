#!/usr/bin/env python3
"""Generate independent editable SVG stages of meiosis."""

import argparse
import pathlib

import illustrations.genetics.cell_division.division_panels


#============================================
def main(output_dir: pathlib.Path) -> None:
	"""Write independent meiosis stages to the requested output directory."""
	illustrations.genetics.cell_division.division_panels.write_meiosis_stages(output_dir)


if __name__ == '__main__':
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('--output-dir', type=pathlib.Path, required=True)
	main(parser.parse_args().output_dir)

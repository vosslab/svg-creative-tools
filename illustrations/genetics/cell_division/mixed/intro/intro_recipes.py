"""Write original chromosome replication and separation diagrams."""

import pathlib

from illustrations.genetics.cell_division.mixed import original_diagrams


#============================================
def build(output_dir: pathlib.Path) -> None:
	"""Write the three independently authored replication state diagrams."""
	output_dir.mkdir(parents=True, exist_ok=True)
	for state in ('before', 'replication', 'separation'):
		original_diagrams.write_replication_state(output_dir, state)

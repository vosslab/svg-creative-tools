#!/usr/bin/env python3
"""Animate a configurable insertional-translocation worked example."""

import collections.abc
import dataclasses
import pathlib

import svg_tools.chromosomes.renderer as renderer
import svg_tools.chromosomes.topology as topology
import svg_tools.parts
from illustrations.genetics.chromosome_review import animation_layout
from illustrations.genetics.chromosome_review import make_chromosome_engine_mini2 as mini2


@dataclasses.dataclass(frozen=True)
class C01Settings:
	"""One insertional-translocation case, including its lesson-facing timing."""
	donor: topology.Chromatid
	recipient: topology.Chromatid
	donor_cuts: tuple[float, float]
	recipient_cut: float
	palette: dict[tuple[str, str], str]
	gene_palette: dict[tuple[str, str], str]
	scale: float = 1.78
	body_width: float = 58
	donor_label: str = 'Donor'
	recipient_label: str = 'Recipient'
	start_ms: int = 950
	break_ms: int = 1250
	separate_steps: int = 11
	transfer_steps: int = 13
	insert_steps: int = 12
	step_ms: int = animation_layout.STEP_MS
	finish_ms: int = 2250

	@property
	def insertion_complete_frame(self) -> int:
		"""Return the zero-based final-motion frame for compact previews."""
		return 1 + self.separate_steps + self.transfer_steps + self.insert_steps


_C01_DONOR, _C01_RECIPIENT = mini2.c01_models()
C01 = C01Settings(
	donor=_C01_DONOR, recipient=_C01_RECIPIENT,
	donor_cuts=mini2.C01_DONOR_CUTS, recipient_cut=mini2.C01_RECIPIENT_CUT,
	palette=mini2.C01_PALETTE, gene_palette=mini2.C01_GENE_PALETTE,
)


#============================================
def _loci_around(head: topology.Chromatid, tail: topology.Chromatid) -> tuple[str, str]:
	"""Name the locus cards immediately bordering a recipient cut."""
	left, right = topology.project_genes(head), topology.project_genes(tail)
	if not left or not right:
		raise ValueError('C01 recipient cut must fall between two loci')
	return left[-1].allele, right[0].allele


#============================================
def _gene_phrase(loci: tuple[str, ...]) -> str:
	"""Format the labels on the moved locus cards for the opening caption."""
	if len(loci) == 1:
		return loci[0]
	if len(loci) == 2:
		return f'{loci[0]} and {loci[1]}'
	return f'{", ".join(loci[:-1])}, and {loci[-1]}'


#============================================
def frames(settings: C01Settings = C01) -> collections.abc.Iterator[animation_layout.Frame]:
	"""Move the configured donor segment into the configured recipient opening."""
	x, donor_y, transit_y, recipient_y = 130, 232, 354, 476
	scale, width, gap = settings.scale, settings.body_width, 12
	donor, recipient = settings.donor, settings.recipient
	pieces = mini2.c01_insertion_pieces(donor, recipient,
		donor_cuts=settings.donor_cuts, recipient_cut=settings.recipient_cut)
	head, insert, tip, target_head, target_tail = pieces
	products = topology.join(head, tip), topology.join(target_head, insert, target_tail)
	topology.validate_conservation((donor, recipient), pieces)
	topology.validate_conservation((donor, recipient), products)
	inserted = tuple(gene.allele for gene in topology.project_genes(insert))
	if not inserted:
		raise ValueError('C01 donor cuts must enclose at least one locus')
	inserted_loci = ''.join(inserted)
	left_locus, right_locus = _loci_around(target_head, target_tail)

	donor_cut = x + scale * head.length
	target_cut = x + scale * target_head.length
	insert_length = scale * insert.length

	def rod(name: str, model: topology.Chromatid) -> svg_tools.parts.SvgPart:
		return renderer.render(name, model, points=((0, 0), (1, 0)), width=width,
			scale=scale, palette=settings.palette, gene_palette=settings.gene_palette)

	row_labels = (animation_layout.label(x, donor_y - 61, settings.donor_label, 27, anchor='start')
		+ animation_layout.label(x, recipient_y - 61, settings.recipient_label, 27, anchor='start'))

	def rows(models: tuple[topology.Chromatid, ...]) -> str:
		return row_labels + ''.join(svg_tools.parts.transform(rod(f'row-{index}', model), x=x, y=y).fragment
			for index, (model, y) in enumerate(zip(models, (donor_y, recipient_y), strict=True)))

	intact = rows((donor, recipient))
	gene_label = 'gene' if len(inserted) == 1 else 'genes'
	yield animation_layout.stage(f'Follow the {gene_label} {_gene_phrase(inserted)}', intact), settings.start_ms
	marks = (animation_layout.break_ticks(donor_cut, donor_y, width)
		+ animation_layout.break_ticks(donor_cut + insert_length, donor_y, width)
		+ animation_layout.break_ticks(target_cut, recipient_y, width))
	yield animation_layout.stage(
		f'Two breaks release {inserted_loci}. One break opens the {settings.recipient_label.lower()}.',
		intact + marks), settings.break_ms

	head_part, insert_part, tip_part, target_head_part, target_tail_part = (
		rod(f'piece-{index}', model) for index, model in enumerate(pieces))
	fixed = (row_labels + svg_tools.parts.transform(head_part, x=x, y=donor_y).fragment
		+ svg_tools.parts.transform(target_head_part, x=x, y=recipient_y).fragment)

	def transfer(insert_x: float, insert_y: float, donor_tip_x: float, target_tail_x: float) -> str:
		return (fixed + svg_tools.parts.transform(tip_part, x=donor_tip_x, y=donor_y).fragment
			+ svg_tools.parts.transform(target_tail_part, x=target_tail_x, y=recipient_y).fragment
			+ svg_tools.parts.transform(insert_part, x=insert_x, y=insert_y).fragment)

	donor_tip_x = donor_cut + insert_length + 2 * gap
	for t in animation_layout.steps(settings.separate_steps):
		scene = transfer(donor_cut + gap, donor_y + t * (transit_y - donor_y), donor_tip_x, target_cut + gap)
		caption = f'Separate {inserted_loci} from the {settings.donor_label.lower()}'
		yield animation_layout.stage(caption, scene), settings.step_ms
	for t in animation_layout.steps(settings.transfer_steps):
		scene = transfer(donor_cut + gap + t * (target_cut - donor_cut), transit_y,
			donor_tip_x - t * (insert_length + gap), target_cut + gap + t * (insert_length + gap))
		yield animation_layout.stage(
			f'Move {inserted_loci} to the opening in the {settings.recipient_label.lower()}', scene), settings.step_ms
	for t in animation_layout.steps(settings.insert_steps):
		scene = transfer(target_cut + gap * (1 - t), transit_y + t * (recipient_y - transit_y),
			donor_cut + gap * (1 - t), target_cut + insert_length + 2 * gap * (1 - t))
		caption = f'Insert {inserted_loci} between {left_locus} and {right_locus}'
		yield animation_layout.stage(caption, scene), settings.step_ms
	yield animation_layout.stage(
		f'The {settings.donor_label.lower()} loses {inserted_loci}. The {settings.recipient_label.lower()} gains it.',
		rows(products)), settings.finish_ms


#============================================
def generate(output: pathlib.Path, *, preview: bool = False, settings: C01Settings = C01) -> pathlib.Path:
	"""Write the C01 animation, or a three-frame review panel when requested."""
	return animation_layout.generate_clip(output, 'c01_insertional_translocation', frames(settings),
		event_index=settings.insertion_complete_frame, preview=preview)


#============================================
def main() -> None:
	animation_layout.run_cli('Render the C01 insertional-translocation animation.', generate)


if __name__ == '__main__':
	main()

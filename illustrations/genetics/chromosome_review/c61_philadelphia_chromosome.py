#!/usr/bin/env python3
"""Animate the reciprocal exchange that forms the Philadelphia chromosome."""

import collections.abc
import dataclasses
import pathlib

from illustrations.genetics.chromosome_review import animation_layout
import svg_tools.chromosomes.renderer as renderer
import svg_tools.chromosomes.topology as topology
import svg_tools.drawing as drawing
import svg_tools.parts


STEM = 'philadelphia_chromosome'
LEFT, ROW9, ROW22 = 108, 218, 459
SCALE, WIDTH, GAP = 2.75, 54, 36
GENE_HALF_WIDTH = 13
DETACH_STEPS = 7
EXCHANGE_STEPS = (6, 9, 9, 7, 6)
ALIGN_FRAME = 2 + DETACH_STEPS + sum(EXCHANGE_STEPS)


@dataclasses.dataclass(frozen=True)
class Chromosome:
	"""Schematic dimensions matching the C61 drawing, with a gene band at the break."""
	number: int
	length: float
	centromere: float
	tip_length: float
	gene: str
	body_color: str
	gene_color: str

	#============================================
	@property
	def source(self) -> str:
		return f'chr{self.number}'

	#============================================
	@property
	def cut(self) -> float:
		return self.length - self.tip_length

	#============================================
	def model(self) -> topology.Chromatid:
		"""Keep the two sides of the gene band on their respective segments after a cut."""
		regions = ((0, 'body'), ((self.cut - GENE_HALF_WIDTH)/self.length, 'gene'),
			((self.cut + GENE_HALF_WIDTH)/self.length, 'body'))
		return topology.chromosome(self.source, length=self.length,
			centromere=self.centromere/self.length, regions=regions)


CHR9 = Chromosome(9, 310, 68.2, 25, 'ABL1', '#9D90C2', '#FFD27E')
CHR22 = Chromosome(22, 155, 34.1, 75, 'BCR', '#74396B', '#9EE9D4')


#============================================
def frames() -> collections.abc.Iterator[animation_layout.Frame]:
	"""Break both long arms, exchange their tips, then highlight the derivative 22 join."""
	chr9, chr22 = CHR9.model(), CHR22.model()
	base9, tip9 = topology.split(chr9, CHR9.cut/CHR9.length)
	base22, tip22 = topology.split(chr22, CHR22.cut/CHR22.length)
	der9, der22 = topology.join(base9, tip22), topology.join(base22, tip9)
	topology.validate_conservation((chr9, chr22), (der9, der22))
	cut9, cut22 = LEFT + SCALE*CHR9.cut, LEFT + SCALE*CHR22.cut
	mid_lane = (ROW9 + ROW22)/2
	palette = {(source.source, part): color for source in (CHR9, CHR22)
		for part, color in (('body', source.body_color), ('gene', source.gene_color))}
	collars = {(source.source, f'{source.source}.cen'): renderer.CentromereStyle(label=str(source.number))
		for source in (CHR9, CHR22)}

	def rod(name: str, model: topology.Chromatid, *, cut: bool = False) -> svg_tools.parts.SvgPart:
		return renderer.render_path(name, model, f'M 0 0 H {model.length*SCALE}', width=WIDTH,
			palette=palette, centromere_styles=collars, mark_cuts=cut)

	def place(part: svg_tools.parts.SvgPart, at: complex) -> str:
		return svg_tools.parts.transform(part, x=at.real, y=at.imag).fragment

	def rows(top: str, bottom: str) -> str:
		return ''.join(animation_layout.label(LEFT, y-66, text, 29, anchor='start')
			for text, y in ((top, ROW9), (bottom, ROW22)))

	def callout(x: float, y: float, text: str) -> str:
		leader = drawing.line(x, y+31, x, y+46, color=animation_layout.INK, width=2.5)
		return leader + animation_layout.label(x, y+73, text, 30, mono=True)

	start9, start22 = complex(LEFT, ROW9), complex(LEFT, ROW22)
	row_labels = rows('Chromosome 9', 'Chromosome 22')
	parents = row_labels + place(rod('parent-9', chr9), start9) + place(rod('parent-22', chr22), start22)
	genes = callout(cut9, ROW9, CHR9.gene) + callout(cut22, ROW22, CHR22.gene)
	yield animation_layout.stage('Follow ABL1 on 9 and BCR on 22', parents + genes), 1100
	marks = animation_layout.break_ticks(cut9, ROW9, WIDTH) + animation_layout.break_ticks(cut22, ROW22, WIDTH)
	yield animation_layout.stage('A break falls within each gene', parents + genes + marks), 1100

	heads = row_labels + place(rod('base-9', base9, cut=True), start9) + place(rod('base-22', base22, cut=True), start22)
	tips = rod('tip-9', tip9, cut=True), rod('tip-22', tip22, cut=True)
	starts = complex(cut9, ROW9), complex(cut22, ROW22)
	positions = [anchor + GAP for anchor in starts]

	def with_tips(positions: collections.abc.Sequence[complex]) -> str:
		return heads + ''.join(place(part, at)
			+ callout(at.real + SCALE*GENE_HALF_WIDTH/2, at.imag, f'Part of {source.gene}')
			for part, at, source in zip(tips, positions, (CHR9, CHR22), strict=True))

	for amount in animation_layout.steps(DETACH_STEPS):
		scene = with_tips([anchor + GAP*amount for anchor in starts])
		yield animation_layout.stage('The long-arm tips separate', scene), animation_layout.STEP_MS

	x9, x22 = cut9 + GAP, cut22 + GAP
	moves = (
		(0, complex(x9, mid_lane), 'The chromosome 9 tip heads toward chromosome 22'),
		(0, complex(x22, mid_lane), 'The chromosome 9 tip heads toward chromosome 22'),
		(1, complex(x9, ROW22), 'The chromosome 22 tip heads toward chromosome 9'),
		(1, complex(x9, ROW9), 'The chromosome 22 tip heads toward chromosome 9'),
		(0, complex(x22, ROW22), 'Each tip approaches its new partner'),
	)
	# Move the tips in separate lanes so both source colors remain visible throughout.
	for (index, target, caption), count in zip(moves, EXCHANGE_STEPS, strict=True):
		origin = positions[index]
		for amount in animation_layout.steps(count):
			positions[index] = origin + (target-origin)*amount
			yield animation_layout.stage(caption, with_tips(positions)), animation_layout.STEP_MS
	yield animation_layout.stage('The exchanged tips line up at the breaks', with_tips(positions)), 500
	for amount in animation_layout.steps(7):
		scene = with_tips([at - GAP*amount for at in positions])
		yield animation_layout.stage('The two chromosomes rejoin', scene), animation_layout.STEP_MS

	products = (rows('Derivative chromosome 9', 'Philadelphia chromosome (derivative 22)')
		+ place(rod('derivative-9', der9), start9) + place(rod('derivative-22', der22), start22))
	products += callout(cut22, ROW22, 'BCR::ABL1')
	yield animation_layout.stage('BCR::ABL1 spans the join on the shorter derivative 22', products), 2350


#============================================
def generate(output: pathlib.Path, *, preview: bool = False) -> pathlib.Path:
	"""Write the motion or a contact sheet showing the exchanged tips and final fusion."""
	return animation_layout.generate_clip(output, STEM, frames(), event_index=ALIGN_FRAME, preview=preview)


#============================================
def main() -> None:
	animation_layout.run_cli(__doc__, generate)


if __name__ == '__main__':
	main()

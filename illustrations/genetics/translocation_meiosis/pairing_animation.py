#!/usr/bin/env python3
"""Animate four fixed-size chromosomes folding into the authored LECT13D quadrivalent."""

import argparse
import cmath
import collections.abc
import dataclasses
import math
import pathlib

import svgpathtools
from svgpathtools.parser import parse_transform

from illustrations.genetics.translocation_meiosis import meiosis_figures
import svg_tools.animation
from svg_tools import _xml, drawing
from svg_tools.chromosomes import renderer


NAME = 'quadrivalent_pairing'
# Every frame uses this same view and one set of chromosome dimensions.
WIDTH, HEIGHT = 830, 520
STEP_MS, STEPS_PER_PAIR = 60, 36
STARTING_COLLARS = {'1': 401+114j, '3': 696+155j, '2': 401+342j, '4': 696+386j}


@dataclasses.dataclass(frozen=True)
class Track:
	start: complex
	heading: float
	turn: float
	radius: float
	centromere: float
	join: float
	length: float
	bend_at: float

	#============================================
	def curve(self) -> svgpathtools.Path:
		"""Build a line or round elbow while preserving length and the join position."""
		tangent = cmath.rect(1, self.heading)
		if abs(self.turn) < 1e-7:
			return svgpathtools.Path(svgpathtools.Line(self.start, self.start + self.length*tangent))
		half_bend = self.radius*abs(self.turn)/2
		entry = self.start + (self.bend_at - half_bend)*tangent
		outgoing = tangent*cmath.rect(1, self.turn)
		leave = entry + (outgoing - tangent)*self.radius / complex(0, math.copysign(1, self.turn))
		end = leave + outgoing*(self.length - self.bend_at - half_bend)
		return svgpathtools.Path(svgpathtools.Line(self.start, entry),
			svgpathtools.Arc(entry, complex(self.radius, self.radius), 0, False, self.turn > 0, leave),
			svgpathtools.Line(leave, end))


@dataclasses.dataclass(frozen=True)
class Pair:
	tracks: tuple[Track, Track]
	colors: tuple[str, str]
	width: float

	#============================================
	def collar(self) -> complex:
		"""Return the midpoint between the centromeres on the two sister tracks."""
		return sum(track.start + cmath.rect(track.centromere, track.heading)
			for track in self.tracks)/2

	#============================================
	def fold_from(self, origin: complex, progress: float) -> 'Pair':
		"""Rotate the sisters around their collar and bend the arms at fixed length."""
		target = self.collar()
		# Rotate ahead of the slide inward to keep the inner tips in separate lanes.
		center = origin + (target - origin)*progress**2
		angle = self.tracks[0].turn*(1 - progress)
		rotation = cmath.rect(1, angle)
		first, second = (dataclasses.replace(track,
			start=center + rotation*(track.start - target),
			heading=track.heading + angle, turn=track.turn*progress) for track in self.tracks)
		return dataclasses.replace(self, tracks=(first, second))

	#============================================
	def draw(self, name: str, *, horizontal_belt: bool = False) -> str:
		"""Draw sister chromatids with a shared collar and marks on any exchanged tips."""
		centromere_side, outer_side = self.colors
		rods = []
		for track in self.tracks:
			model = renderer.Chromosome((
				renderer.Segment('', centromere_side, track.centromere),
				renderer.Segment('', centromere_side, track.join - track.centromere),
				renderer.Segment('', outer_side, track.length - track.join),
			), (renderer.Centromere(1),))
			rods.append((model, track.curve().d()))
		junctions = (2,) if centromere_side != outer_side else ()
		return renderer.sister_chromatid_parts(name, tuple(rods), thickness=self.width,
			labels=False, junctions=junctions, horizontal_belt=horizontal_belt).fragment


#============================================
def pose(stage: int, order: str) -> dict[str, Pair]:
	"""Read the same centerlines and elbow geometry that make the static slides."""
	ns = meiosis_figures.NS
	root = _xml.read(meiosis_figures.HERE / 'source_artwork' / f'backdrop_pairing_stage_{stage}.svg')
	pairs = {}
	groups = (group for group in root.findall(ns + 'g') if group.find(ns + 'ellipse') is not None)
	for name, group in zip(order, groups, strict=True):
		arms = group.findall(ns + 'path')
		collar = group.find(ns + 'ellipse')
		center = complex(float(collar.attrib['cx']), float(collar.attrib['cy']))
		matrix = parse_transform(group.attrib['transform'])
		rotation, offset = complex(matrix[0, 0], matrix[1, 0]), complex(matrix[0, 2], matrix[1, 2])
		paths = []
		radii = []
		for first, last in zip(arms[::2], arms[1::2], strict=True):
			a, b = (svgpathtools.parse_path(arm.attrib['d']) for arm in (first, last))
			if group.get('id') is None:
				# The static rods point left-to-right. Track from the centromere-bearing end.
				curve, cut = svgpathtools.Path(svgpathtools.Line(b.end, a.start)), b.length()
				colors = last.attrib['stroke'], first.attrib['stroke']
				radius = 28
			else:
				if group.get('id') != f'chromosome-{name}':
					raise ValueError(f'Chromosome {name} has the wrong pairing pose at stage {stage}')
				curve, cut, _ = meiosis_figures.paired_elbow(a.start, a.end, b.end, center.real, spread=True)
				colors = first.attrib['stroke'], last.attrib['stroke']
				radius = curve[1].radius.real
			paths.append((curve, cut))
			radii.append(radius)
		cuts = meiosis_figures.aligned_pair_cuts(paths)
		tracks = []
		for (curve, bend), aligned_cut, radius in zip(paths, cuts, radii, strict=True):
			curve, cut, from_collar = meiosis_figures.reciprocal_track(curve, aligned_cut, *colors)
			tangent = curve.unit_tangent(0)
			tracks.append(Track(offset + rotation*curve.start,
				cmath.phase(rotation*tangent), cmath.phase(curve.unit_tangent(1)/tangent), radius,
				from_collar, cut, curve.length(), cut + bend - aligned_cut))
		# Keep the same left/right sister order after rotating a rod from its horizontal pose.
		a, b = tracks
		normal = ((b.start - a.start)/cmath.rect(1, a.heading)).imag
		pairs[name] = Pair((a, b) if normal > 0 else (b, a), colors, float(arms[0].attrib['stroke-width']))
	return pairs


#============================================
def scene(pairs: dict[str, Pair]) -> str:
	"""Draw the chromosome pairs and keep each number beside its collar."""
	body = ''.join(pairs[name].draw(f'chromosome-{name}', horizontal_belt=True) for name in sorted(pairs))
	for name, pair in pairs.items():
		direction = 1 if name in ('1', '4') else -1
		label = pair.collar() + direction*cmath.rect(25, pair.tracks[0].heading + math.pi/2)
		body += drawing.text(label.real, label.imag + 8, name, size=26, color='#263B43')
	return f'<g transform="translate(-155 -30)">{body}</g>'


#============================================
def frames(pairs: dict[str, Pair]) -> collections.abc.Iterator[tuple[str, int]]:
	"""Stage two paired moves so students can follow 1 and 3 before 2 and 4."""
	current = {name: pair.fold_from(STARTING_COLLARS[name], 0) for name, pair in pairs.items()}
	yield scene(current), 840
	for group, hold in ((('1', '3'), 540), (('2', '4'), 2100)):
		for step in range(1, STEPS_PER_PAIR + 1):
			progress = (1 - math.cos(math.pi*step/STEPS_PER_PAIR))/2
			for name in group:
				current[name] = pairs[name].fold_from(STARTING_COLLARS[name], progress)
			yield scene(current), hold if step == STEPS_PER_PAIR else STEP_MS


#============================================
def generate(output: pathlib.Path) -> None:
	"""Write the editable opening frame and encode the same motion in both formats."""
	output.mkdir(parents=True, exist_ok=True)
	pairs = pose(25, '1324')
	opening, _ = next(frames(pairs))
	drawing.write_svg(output / f'{NAME}.drawn.svg', WIDTH, HEIGHT,
		'Chromosome pairing before the four-way junction',
		'Four replicated chromosomes begin apart. Their homologous arms align in a cross-shaped quadrivalent.',
		opening)
	svg_tools.animation.write_motion(output / NAME, frames(pairs), width=WIDTH, height=HEIGHT)


#============================================
def main() -> None:
	"""Parse the output directory and generate the pairing artwork."""
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('-o', '--output-dir', type=pathlib.Path, required=True)
	generate(parser.parse_args().output_dir)


if __name__ == '__main__':
	main()

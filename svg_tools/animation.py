"""Render authored SVG frames as transparent animated images and contact sheets."""

import collections.abc
import io
import os
import pathlib
import subprocess

import PIL.Image


Frame = tuple[str, int]
PREVIEW_MAX_WIDTH = 400
PREVIEW_MAX_HEIGHT = 240


#============================================
def raster_frames(sequence: collections.abc.Iterable[Frame], *, width: int,
		height: int) -> tuple[list[PIL.Image.Image], list[int]]:
	"""Rasterize SVG fragments at one canvas size and retain their durations."""
	frames, durations = [], []
	env = dict(os.environ, PANGOCAIRO_BACKEND='fc')
	for body, duration in sequence:
		svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
			f'viewBox="0 0 {width} {height}">{body}</svg>')
		# ASVS 1.2.5: Pass SVG as stdin to a fixed command without shell interpretation.
		png = subprocess.run(('rsvg-convert',), input=svg.encode(), stdout=subprocess.PIPE,
			check=True, env=env).stdout
		with PIL.Image.open(io.BytesIO(png)) as image:
			frames.append(image.convert('RGBA'))
		durations.append(duration)
	if not frames:
		raise ValueError('Animation requires at least one frame')
	return frames, durations


#============================================
def _save_webp(path: pathlib.Path, frames: list[PIL.Image.Image], durations: list[int]) -> None:
	frames[0].save(path, format='WEBP', save_all=True, append_images=frames[1:],
		duration=durations, loop=0, lossless=True, quality=90)


#============================================
def write_webp(path: pathlib.Path, sequence: collections.abc.Iterable[Frame], *, width: int,
		height: int) -> None:
	"""Write one transparent animated WebP to the requested path."""
	frames, durations = raster_frames(sequence, width=width, height=height)
	_save_webp(path, frames, durations)


#============================================
def _gif_frames(frames: collections.abc.Iterable[PIL.Image.Image], *, width: int,
		height: int) -> list[PIL.Image.Image]:
	"""Reserve one transparent palette entry for GIF frames."""
	white = PIL.Image.new('RGBA', (width, height), 'white')
	gif = []
	for image in frames:
		frame = PIL.Image.alpha_composite(white, image).convert('RGB').quantize(colors=255)
		outside = image.getchannel('A').point([255]*128 + [0]*128)
		frame.paste(255, mask=outside)
		gif.append(frame)
	return gif


#============================================
def write_motion(stem: pathlib.Path, sequence: collections.abc.Iterable[Frame], *, width: int,
		height: int) -> None:
	"""Write ``<stem>.animated.webp`` and a same-stem GIF fallback from one raster pass."""
	frames, durations = raster_frames(sequence, width=width, height=height)
	webp_path = stem.parent / f'{stem.name}.animated.webp'
	gif_path = stem.parent / f'{stem.name}.animated.gif'
	_save_webp(webp_path, frames, durations)
	gif = _gif_frames(frames, width=width, height=height)
	gif[0].save(gif_path, format='GIF', save_all=True, append_images=gif[1:],
		duration=durations, loop=0, transparency=255, background=255, disposal=2, optimize=False)


#============================================
def write_preview(path: pathlib.Path, sequence: collections.abc.Iterable[Frame], *, width: int,
		height: int) -> None:
	"""Write caller-selected animation frames on a white PNG contact sheet."""
	frames, _ = raster_frames(sequence, width=width, height=height)
	scale = min(1, PREVIEW_MAX_WIDTH/width, PREVIEW_MAX_HEIGHT/height)
	panel_width = round(width*scale)
	panel_height = round(height*scale)
	preview = PIL.Image.new('RGBA', (panel_width*len(frames), panel_height), 'white')
	for index, frame in enumerate(frames):
		panel = frame.resize((panel_width, panel_height), PIL.Image.Resampling.LANCZOS)
		preview.alpha_composite(panel, (index*panel_width, 0))
	preview.save(path, format='PNG')

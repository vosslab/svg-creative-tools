"""Contracts for the reusable animated SVG export helpers."""

import io

import PIL.Image

import svg_tools.animation


#============================================
def test_animation_exports_keep_frames_timing_alpha_and_selected_preview(tmp_path, monkeypatch) -> None:
	"""Keep the reusable motion output usable by browser and slide workflows."""
	def render_svg(*_args, **kwargs):
		image = PIL.Image.new('RGBA', (12, 8))
		color = (255, 0, 0, 255) if b'circle' in kwargs['input'] else (0, 0, 255, 255)
		image.putpixel((1, 1), color)
		with io.BytesIO() as stream:
			image.save(stream, format='PNG')
			return type('Result', (), {'stdout': stream.getvalue()})()

	monkeypatch.setattr(svg_tools.animation.subprocess, 'run', render_svg)
	sequence = (('<circle/>', 120), ('<rect/>', 240))
	stem = tmp_path / 'motion'
	svg_tools.animation.write_motion(stem, sequence, width=12, height=8)
	for suffix in ('.animated.webp', '.animated.gif'):
		with PIL.Image.open(stem.parent / f'{stem.name}{suffix}') as image:
			assert image.size == (12, 8)
			assert image.n_frames == 2
			assert image.convert('RGBA').getpixel((0, 0))[3] == 0
			image.seek(1)
			image.load()
			assert image.info['duration'] == 240

	preview = tmp_path / 'preview.png'
	svg_tools.animation.write_preview(preview, sequence, width=12, height=8)
	with PIL.Image.open(preview) as image:
		assert image.size == (24, 8)
		assert image.getpixel((1, 1)) == (255, 0, 0, 255)
		assert image.getpixel((13, 1)) == (0, 0, 255, 255)
		assert image.getpixel((0, 0)) == (255, 255, 255, 255)

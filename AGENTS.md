## Repository rules

docs/REPO_STYLE.md
docs/PYTHON_STYLE.md
docs/MARKDOWN_STYLE.md
docs/PYTEST_STYLE.md

Record edits in docs/CHANGELOG.md.

## Python environment

Run Python with `source source_me.sh && python3`.

## SVG rendering

Use librsvg's `rsvg-convert` for previews, crop measurements, and animation frames.
For a preview, run `rsvg-convert --width 900 --output _temp/preview.png figure.svg`.
Inspect the rendered PNG with Pillow. Passing an SVG to ImageMagick's `identify`
can launch Inkscape on macos and create sandbox issues.

![Placement preview showing an upright chromosome beside a tilted one](gallery/placement.webp)

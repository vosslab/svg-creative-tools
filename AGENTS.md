## Repository rules

docs/REPO_STYLE.md
docs/PYTHON_STYLE.md
docs/MARKDOWN_STYLE.md
docs/PYTEST_STYLE.md
docs/HUMAN_GUIDANCE.md

Record edits in docs/CHANGELOG.md.

## Python environment

Run Python with `source source_me.sh && python3`.
Use `python3 -m pyflakes` for static checks and run the recipe or pytest to verify behavior.
Bytecode suppression applies to imports. Explicit compilation writes `.pyc` files.

## SVG Content

SVG conceptual rule: SVG art is the content whereas titles and captions are outside of th SVG. Best practices
with our local artwork. SVG is supposed to be the art, and some of the art needs labels, but the SVG should not
contain a replacement for textboxes on the top and bottom.

The Djot pipeline handles titles and captions as editable slide elements in LibreOffice.
For SVG artwork, prioritize scientific clarity and generation from the recipe and its inputs.

For the GFM markdown pages in the repo, for a 2x2 grid of SVG images that tell a story, use a table of webp
images and captions and a GFM table header.

See [SVG visual style](docs/SVG_VISUAL_STYLE.md#text-and-composition) for standalone stage artwork,
shared legends, and placement in Markdown or Djot.

## SVG rendering

Use librsvg's `rsvg-convert` for previews, crop measurements, and animation frames.
For a preview, run `rsvg-convert --width 900 --output _temp/preview.png figure.svg`.
Inspect the rendered PNG with Pillow. Passing an SVG to ImageMagick's `identify`
can launch Inkscape on macos and create sandbox issues.

![Placement preview showing an upright chromosome beside a tilted one](gallery/placement.webp)

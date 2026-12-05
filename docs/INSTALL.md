# Install

On macOS, start Bash by running `bash` in Terminal. Run the remaining commands from the
repository root. Homebrew installs Python 3.12 and librsvg. Install the Python
packages in a virtual environment because Homebrew manages the system-wide packages.

```bash
brew bundle
source source_me.sh && PATH="$(brew --prefix python@3.12)/libexec/bin:$PATH" python3 -m venv _temp/venv
source _temp/venv/bin/activate
source source_me.sh && python3 -m pip install -r pip_requirements.txt
```

In each new Bash session, return to the repository root and run `source _temp/venv/bin/activate`
before using the Python commands in the examples.

The Font Awesome Free solid icons are bundled and available offline.
`rsvg-convert` from librsvg renders gallery previews and measures drawings for viewport
normalization. The other drawing helpers can write SVG files directly.

The text helpers measure using the bundled font files. SVGs preserve editable text and
name the font families. Install all four faces of Atkinson Hyperlegible Next and Mono
on the system where you render the illustrations. On macOS:

```sh
mkdir -p "$HOME/Library/Fonts"
cp assets/fonts/atkinson_hyperlegible_next/*.ttf "$HOME/Library/Fonts/"
cp assets/fonts/atkinson_hyperlegible_mono/*.ttf "$HOME/Library/Fonts/"
open -a "Font Book"
```

Check that both families and all four faces appear in Font Book. Restart rendering
applications after installing the fonts.

## Verify install

```bash
source source_me.sh && python3 -m svg_tools.examples.placement
```

The example writes `_temp/placement.svg`. See [USAGE.md](USAGE.md) for gallery commands.

![Two matching teal chromosomes with pale centromeres, one upright and one tilted](../gallery/placement.webp)

The install check generates this editable SVG and renders it with `rsvg-convert` for review.

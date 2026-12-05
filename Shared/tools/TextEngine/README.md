# TextEngine

**Typezer∅ Systems | It Works On My Machine**

A lightweight, cross-platform terminal typography engine
that transforms ordinary text into large ASCII artwork.

## Version

0.1.0 - Initial development baseline.

## Features

- Direct text input.
- Plain UTF-8 text file input.
- Five-row block typography.
- Uppercase letters and digits.
- Lowercase-to-uppercase rendering.
- Unsupported-character fallback.
- Automatic terminal-width detection.
- Word-aware wrapping.
- Left, center and right alignment.
- Custom drawing characters.
- No third-party Python dependencies.

## Requirements

Python 3.10 or newer (proposed minimum).

Development validation:

- NETZACH: Windows, Python 3.13.14, AMD64.
- ARAKIEL: Native ARM64 validation pending.

## Usage

Run these commands from the TextEngine directory.

    python textengine.py --text "HELLO"
    python textengine.py --file examples/message.txt
    python textengine.py --text "TYPEZERO" --ink "█"
    python textengine.py --text "ARAKIEL" --align center
    python textengine.py --text "IT WORKS ON MY MACHINE" --width 80
    python textengine.py --list-fonts
    python textengine.py --version

Input files require no special markup or configuration.
Simply write whatever text you want displayed.

## Fonts

The initial block font uses five-by-five bitmap glyphs
stored in fonts/block.txt.

Additional typography styles are planned.

## Testing

    python -m unittest discover -s tests -p "test_*.py" -v

Initial Windows regression baseline: 24 passing tests.

## Current limitations

- Only the block font is currently available.
- Most punctuation uses the fallback glyph.
- Lowercase characters use uppercase glyphs.
- Oversized words may be split across lines.
- Unicode output requires compatible terminal encoding.

## Roadmap

- Extensible font definitions.
- Classic outlined ASCII typography.
- Compact typography.
- Expanded punctuation and Unicode handling.
- Terminal presentation effects.
- ThemeEngine integration.
- Native Windows and Linux validation.
- Optional SSH MOTD integration.
- Enterprise Disrespect presentation mode.

## Origin

TextEngine originated from the Enterprise Disrespect
Engine v2.0.1, an unnecessarily elaborate Bash script
created to deliver two words with enterprise-grade
dramatic presentation.

The original experiment inspired a reusable typography
and terminal presentation engine.

## License

Apache License 2.0, under the parent IWOMM repository.

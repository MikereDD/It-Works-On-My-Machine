# TextEngine

**Typezer∅ Systems | It Works On My Machine**

A lightweight terminal typography engine that transforms
ordinary text into large terminal artwork.

## Version

0.2.0 - Extensible typography development milestone.

## Features

- Direct text input.
- Plain UTF-8 text file input.
- Three built-in font styles.
- Automatic font discovery.
- Bitmap and literal font definitions.
- Variable glyph widths and font heights.
- Complete printable ASCII punctuation coverage.
- Lowercase-to-uppercase rendering.
- Unsupported-character fallback.
- Automatic terminal-width detection.
- Font-aware word wrapping.
- Leading indentation and internal spacing preservation.
- Four-character tab stops.
- Explicit blank line preservation.
- Left, center and right alignment.
- Custom bitmap drawing characters.
- No third-party Python dependencies.

## Requirements

Python 3.10 or newer (proposed minimum).

Development validation:

- NETZACH: Windows, Python 3.13.14, AMD64.
- ARAKIEL: Native ARM64 validation pending.

## Font collection

| Font | Format | Height | Glyphs |
| --- | --- | --- | --- |
| block | Bitmap | 5 | 69 |
| classic | Literal ASCII | 5 | 69 |
| compact | Literal Unicode | 3 | 69 |

Total: 207 glyph definitions.

Each font supports uppercase letters, digits,
all printable ASCII punctuation and spaces.

Lowercase letters map to uppercase glyphs.

## Usage

Run these commands from the TextEngine directory.

    python textengine.py --list-fonts
    python textengine.py --version
    python textengine.py --text "HELLO"
    python textengine.py --text "HELLO" --font classic
    python -X utf8 textengine.py --text "HELLO" --font compact
    python -X utf8 textengine.py --text "TYPEZERO" --ink "█"
    python textengine.py --file examples/message.txt
    python textengine.py --file examples/message.txt --font classic
    python textengine.py --text "ARAKIEL" --align center
    python textengine.py --text "[OK]: 100%" --font classic

Input files require no special markup or configuration.
A file containing a single word is sufficient.

## Font definitions

Fonts are automatically discovered in the fonts directory.

Legacy TXT bitmap fonts use five-by-five binary glyphs.

JSON fonts support:

- name: descriptive font name
- format: bitmap or literal
- height: positive integer row count
- spacing: nonnegative integer character spacing
- glyphs: character-to-row-array mapping

Each glyph must have consistent row widths.
JSON fonts must include space and fallback glyphs.

Literal fonts preserve their original artwork.
The ink option applies only to bitmap fonts.

## Whitespace and wrapping

Internal spaces and leading indentation are preserved
where available terminal width permits.

Tabs expand to four-character tab stops.

Trailing spaces and whitespace at automatic wrapping
boundaries are trimmed.

Oversized words are split when necessary.
Indentation may be reduced or removed to fit content.

Explicit blank lines are retained between text blocks.

## Testing

    python -m unittest discover -s tests -p "test_*.py" -v

Windows regression baseline: 66 passing tests.

## Current limitations

- Genuine lowercase glyphs are not yet available.
- Unsupported Unicode characters use the fallback glyph.
- Unicode artwork requires compatible terminal encoding.
- Full Unicode display-width handling is not implemented.
- Native Linux validation remains pending.
- Presentation effects are not yet implemented.
- ThemeEngine and SSH MOTD integration are not yet enabled.

## Roadmap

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

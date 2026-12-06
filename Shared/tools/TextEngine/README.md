# TextEngine

**Typezer∅ Systems | It Works On My Machine**

A lightweight terminal typography engine that transforms
ordinary text into large terminal artwork.

## Version

0.3.0 - Terminal presentation development milestone.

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
- Static, row-reveal and typewriter presentation.
- Configurable animation delay.
- Optional ANSI terminal colors.
- Four decorative border styles.
- Configurable horizontal border padding.
- Width-aware border alignment and wrapping.
- Five semantic status-message levels.
- Optional local and UTC timestamps.
- Automatic status colors with explicit overrides.
- Visible escaping of embedded terminal control characters.
- Eight reusable presentation presets.
- Explicit command-line overrides of preset settings.
- Shared immutable ink configuration.
- Plain, static output when redirected.
- No third-party Python dependencies.

## Requirements

Python 3.10 or newer (proposed minimum).

Development validation:

- NETZACH: Windows, Python 3.13.14, AMD64.
- ARAKIEL: Arch Linux ARM, Python 3.14.7, aarch64 (native ARM64, 64-bit).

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
    python textengine.py --text "HELLO" --font classic --color cyan
    python textengine.py --text "HELLO" --effect rows --delay 0.05 --color green
    python textengine.py --text "HELLO" --effect typewriter --delay 0.01

Input files require no special markup or configuration.
A file containing a single word is sufficient.

## Presentation

`--effect` accepts `static` (default), `rows` and `typewriter`.
`rows` reveals the rendered artwork one row at a time.
`typewriter` reveals it one character at a time, including
spaces and newlines.

`--delay` sets the pause between rows or characters in seconds.
The default is `0.05`. Values must be finite and nonnegative.
A delay of `0` disables animation.

`--color` accepts `none` (default), `red`, `green`, `yellow`,
`blue`, `magenta`, `cyan` and `white`.

Animation and ANSI color require terminal output. Redirected or
piped output is always static and uncolored. Color is also disabled
when `NO_COLOR` has a nonempty value or `TERM` is `dumb`
(case insensitive). ANSI colors require a compatible terminal.

## Decorative borders

`--border` accepts `none` (default), `ascii`, `single`,
`double` and `rounded`.

`--padding` controls the horizontal space inside the
border. The default is two spaces on each side.
Padding must be a nonnegative integer.

When a border is enabled, `--width` includes both
the border and its padding.

Left-aligned borders fit the rendered artwork.
Center- and right-aligned borders use the requested width.

Borders preserve explicit blank lines and support all
built-in fonts, presentation effects and ANSI colors.

Empty rendered content produces no border.

Examples:

    python textengine.py --text "HELLO" --border ascii
    python -X utf8 textengine.py --text "ARAKIEL" --font compact --border double
    python -X utf8 textengine.py --text "WELCOME" --border rounded --align center --width 60
    python -X utf8 textengine.py --text "ONLINE" --border single --color green --effect rows

## Status messages

The `--status` option renders ordinary text instead
of large typography.

Supported status levels:

| Level | Label | Default color |
| --- | --- | --- |
| info | [INFO] | Cyan |
| ok | [ OK ] | Green |
| warn | [WARN] | Yellow |
| fail | [FAIL] | Red |
| debug | [DBUG] | Magenta |

Use `--timestamp` to include the local date and time.
Use `--utc` to include a UTC timestamp.

UTC implies timestamp output. Both timestamp options
require status mode.

Status messages preserve letter case, Unicode,
internal spacing and multiline content.

Each line receives its own status prefix. Multiline
messages share a consistent timestamp.

Status colors are selected automatically unless
explicitly overridden with `--color`.
Use `--color none` to disable color.

Redirected output remains static and uncolored.
The existing NO_COLOR and TERM=dumb behavior applies.

Status mode supports direct text, UTF-8 files and
presentation effects. Decorative borders are not
supported. Typography-specific formatting options
are not applied in status mode.

Embedded C0, DEL and C1 control characters are
escaped as visible hexadecimal text, except for
tabs and normalized line breaks.

This is not comprehensive Unicode sanitization.

The fail status is a presentation label and does
not independently set a nonzero process exit code.

Examples:

    python textengine.py --text "System ready" --status ok
    python textengine.py --text "Initializing" --status info --timestamp
    python textengine.py --text "UTC verification" --status info --utc
    python textengine.py --text "Warning" --status warn --color magenta
    python textengine.py --text "Ready" --status ok --color none
    python textengine.py --file examples/message.txt --status info

## Presentation presets

Use `--preset NAME` to select a complete typography
presentation configuration.

Use `--list-presets` to list the available presets.

| Preset | Font | Border | Color | Alignment | Effect | Delay |
| --- | --- | --- | --- | --- | --- | --- |
| plain | block | none | none | left | static | 0.05 |
| banner | compact | double | cyan | center | rows | 0.1 |
| classic | classic | ascii | none | left | static | 0.05 |
| success | compact | rounded | green | center | rows | 0.1 |
| warning | compact | single | yellow | center | static | 0.05 |
| error | classic | double | red | center | static | 0.05 |
| dramatic | classic | double | magenta | center | typewriter | 0.025 |
| motd | compact | single | cyan | center | static | 0 |

All presets default to two columns of horizontal
border padding and the standard hash ink character.

Omitting `--preset` preserves the original
typography defaults, equivalent to `--preset plain`.

Configuration precedence:

1. Original TextEngine defaults.
2. Selected presentation preset.
3. Explicit command-line arguments.

Explicit command-line arguments always take
precedence, regardless of argument order.

Explicit `--color none`, `--border none`,
`--delay 0` and `--padding 0` are valid overrides.

Terminal width remains independent of presets.
Use `--width` to override automatic detection.

Presets support direct text and UTF-8 file input.
Redirected output remains static and uncolored.

Typography presets cannot be combined with
`--status`. Status mode retains its independent
semantic colors and presentation defaults.

The motd preset uses static presentation with
zero animation delay. It does not install or
modify an operating system login message.

Preset definitions currently reside in presets.py.
External user-defined preset files are not yet
supported.

Examples:

    python -X utf8 textengine.py --list-presets
    python -X utf8 textengine.py --text "TYPEZERO" --preset banner
    python -X utf8 textengine.py --text "ONLINE" --preset success
    python -X utf8 textengine.py --text "WARNING" --preset warning
    python -X utf8 textengine.py --text "ERROR" --preset error
    python -X utf8 textengine.py --text "DENIED" --preset dramatic
    python -X utf8 textengine.py --text "WELCOME" --preset motd
    python -X utf8 textengine.py --text "CUSTOM" --preset banner --color red --border rounded
    python -X utf8 textengine.py --text "READY" --preset dramatic --delay 0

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

Current Windows AMD64 regression: 246 passing tests.

Previous native Linux ARM64 regression: 107 passing tests.
Native Linux validation of the decorative border,
status-message and presentation preset milestones
remains pending.

## Current limitations

- Genuine lowercase glyphs are not yet available.
- Unsupported Unicode characters use the fallback glyph.
- Unicode artwork requires compatible terminal encoding.
- Full Unicode display-width handling is not implemented.
- ThemeEngine and SSH MOTD integration are not yet enabled.

## Roadmap

- ThemeEngine integration.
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

## v0.3.0 milestone

TextEngine now provides a reusable terminal typography
and presentation engine.

This milestone includes:

- Static, row-reveal and typewriter presentation effects.
- Configurable animation delays.
- Seven standard ANSI colors and uncolored output.
- Terminal-aware color and animation behavior.
- Four decorative border styles.
- Configurable border padding.
- Width-aware alignment and text wrapping.
- Five semantic status-message levels.
- Local and UTC timestamps.
- Automatic status colors with explicit overrides.
- Visible escaping of embedded terminal control characters.
- Eight reusable presentation presets.
- Explicit command-line configuration overrides.
- Shared immutable ink configuration.

Qualification:

- Windows AMD64: 246 passing regression tests.
- Windows interactive terminal smoke tests passed.
- Native Linux ARM64 qualification of v0.3.0 remains pending.
- No third-party Python dependencies.

ThemeEngine integration, external preset definitions
and operating system MOTD integration are not part
of this milestone.

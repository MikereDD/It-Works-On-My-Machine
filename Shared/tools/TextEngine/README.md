# TextEngine

**Typezer∅ Systems | It Works On My Machine**

A lightweight terminal typography engine that transforms
ordinary text into large terminal artwork.

## Version

0.4.0 - ThemeEngine integration development milestone.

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

## ThemeEngine integration

TextEngine supports optional, read-only integration with the
Typezero ThemeEngine configuration system.

TextEngine does not install, activate, regenerate, modify
or remove installed themes.

Existing standalone behavior remains the default.

### Theme selection

| Option | Behavior |
| --- | --- |
| `--theme none` | Standalone ANSI mode (default) |
| `--theme auto` | Resolve the active installed theme |
| `--theme <id>` | Resolve a specific installed theme |
| `--theme-info` | Inspect the active theme |
| `--theme <id> --theme-info` | Inspect a specific theme |
| `--theme none --theme-info` | Inspect standalone mode |

Automatic selection falls back to standalone ANSI presentation
when installed configuration is missing, unavailable or invalid.

Explicit selection requires a valid installed theme.
Invalid or unavailable explicit themes produce exit status 1.

Explicit selection does not change the active system theme.
Palettes are resolved afresh on each invocation.

### Command-line examples

Render an automatically themed banner:

    python textengine.py --text "TYPEZERO" --preset banner --theme auto

Preview Nord without activating it:

    python textengine.py --text "TYPEZERO" --preset banner --theme nord

Inspect the active theme:

    python textengine.py --theme-info

Inspect another installed theme:

    python textengine.py --theme obsidian-silver --theme-info

Render a UTF-8 text file:

    python textengine.py --file message.txt --preset banner --theme auto

Render a static MOTD banner:

    python textengine.py --text "WELCOME TO ARAKIEL" --preset motd --theme auto

Render timestamped status messages:

    python textengine.py --text "System initialized." --status ok --theme auto --timestamp

Render animated typography:

    python textengine.py --text "SYSTEM ONLINE" --preset success --theme auto --effect rows --delay 0.15

Use an explicit semantic color:

    python textengine.py --text "READY" --theme auto --color accent-bright

Preserve a standard ANSI color:

    python textengine.py --text "READY" --theme auto --color cyan

Disable coloring:

    python textengine.py --text "READY" --theme auto --color none

Operate without ThemeEngine:

    python textengine.py --text "READY" --preset banner --theme none

Examples assume the current working directory is
`Shared/tools/TextEngine`.

On Linux, use `python3` if `python` is unavailable.

### Semantic colors

| CLI color | ThemeEngine role | ANSI fallback |
| --- | --- | --- |
| `accent` | `ACCENT` | Cyan |
| `accent-bright` | `ACCENT_BRIGHT` | Cyan |
| `success` | `SUCCESS` | Green |
| `warning` | `WARNING` | Yellow |
| `error` | `ERROR` | Red |
| `secondary` | `SECONDARY` | Magenta |
| `info` | `INFO` | Cyan |
| `text` | `TEXT` | White |
| `muted` | `MUTED` | White |
| `bright` | `BRIGHT` | White |

Standard ANSI colors remain available:

- red
- green
- yellow
- blue
- magenta
- cyan
- white
- none

Explicit ANSI colors retain their original meaning
even when ThemeEngine integration is enabled.

Semantic colors also work in standalone mode through
their corresponding ANSI fallbacks.

RGB foreground sequences are constructed from validated
hexadecimal color components.

The terminal background is not modified.

### Theme-aware presentation presets

| Preset | Standalone | Theme-aware |
| --- | --- | --- |
| plain | None | None |
| banner | Cyan | Accent |
| classic | None | None |
| success | Green | Success |
| warning | Yellow | Warning |
| error | Red | Error |
| dramatic | Magenta | Secondary |
| motd | Cyan | Accent |

Explicit color overrides take precedence.

Theme integration does not modify fonts, alignment,
borders, delays, animation effects, padding or ink.

The MOTD preset remains static by default.

### Theme-aware status messages

| Status | Standalone | Theme-aware |
| --- | --- | --- |
| info | Cyan | Info |
| ok | Green | Success |
| warn | Yellow | Warning |
| fail | Red | Error |
| debug | Magenta | Secondary |

Explicit color overrides take precedence.

Timestamp formatting and control-character escaping
remain unchanged.

The fail status is a presentation label, not a request
to return a failing process exit code.

### Theme information

The `--theme-info` command displays the resolved theme
identifier, display name, color mode and ten semantic roles.

Output is ordinary uncolored text.

When no theme is specified, inspection defaults to auto.

Standalone and automatic fallback modes are identified
explicitly in the output.

Theme inspection does not require an input text source.

It cannot be combined with text sources, status mode,
presentation presets, timestamp options or font/preset
listing options.

### Runtime discovery

#### Windows

    %LOCALAPPDATA%\Typezero\ThemeEngine

Runtime layout:

    ThemeEngine/
        current-theme
        themes/
            <theme-id>/
                theme.conf

LOCALAPPDATA must contain a valid absolute path.

#### Linux

Selector location:

    ${XDG_CONFIG_HOME:-$HOME/.config}/typezero/themeengine/current-theme

Definition location:

    ${XDG_DATA_HOME:-$HOME/.local/share}/typezero/themeengine/themes/<theme-id>/theme.conf

Configuration and data roots are independently resolved.

Empty, relative or control-character-containing XDG path
values fall back to their respective default directories.

Unsupported platforms fall back in automatic mode and
reject unavailable explicit themes.

### Configuration contract

TextEngine reads installed definitions as inert UTF-8 data.

Required fields:

    THEME_ID
    THEME_NAME
    ACCENT
    ACCENT_BRIGHT
    SUCCESS
    WARNING
    ERROR
    SECONDARY
    INFO
    TEXT
    MUTED
    BRIGHT

Semantic colors require six-digit hexadecimal RGB values.

Example:

    ACCENT=#81A1C1

Theme identifiers consist of lowercase ASCII letters or
digits, optionally separated by single hyphens.

The theme identifier must match its containing directory.

UTF-8 BOMs, Windows line endings, comments, blank lines
and matching outer quotation marks are supported.

Duplicate keys, malformed assignments, missing required
fields and invalid required colors are rejected.

Additional configuration metadata is preserved as data.

TextEngine does not execute generated palette scripts,
including current.ps1 and current.sh.

Resolved configuration paths must remain within their
discovered runtime directories.

Ordinary external symbolic links, broken links and
circular links are rejected.

Containment checks do not guarantee protection against
concurrent filesystem replacement races or hostile
runtime-root ownership.

### Python integration

Consumers can use TextEngine without spawning a CLI process.

When the TextEngine directory is on the Python module
search path:

    from theme import resolve_theme
    from presentation import format_status, present

    palette = resolve_theme("auto")

    present(
        format_status(
            "System initialized.",
            level="ok",
            timestamp=True,
        ),
        color="success",
        palette=palette,
    )

Render typography using the existing font API:

    from textengine import discover_fonts, load_font, render
    from theme import resolve_theme
    from presentation import frame, present

    fonts = discover_fonts()
    font = load_font(fonts["compact"])
    palette = resolve_theme("auto")

    art = render(
        "TYPEZERO",
        font,
        width=74,
        align="center",
    )

    art = frame(
        art,
        border="double",
        padding=2,
        width=74,
    )

    present(
        art,
        color="accent",
        palette=palette,
        effect="rows",
        delay=0.1,
    )

Public integration functions:

| Function | Purpose |
| --- | --- |
| `parse_theme(source)` | Parse configuration text |
| `load_theme(path)` | Load a validated definition |
| `hex_to_rgb(value)` | Convert RGB components |
| `discover_theme_roots()` | Locate runtime directories |
| `resolve_theme(selection)` | Resolve a theme palette |
| `resolve_color(color, palette=...)` | Resolve a foreground sequence |

The first five functions are provided by theme.py.
The final function is provided by presentation.py.

Resolved palettes are independent dictionaries.

Consumers may pass None as the palette to use standalone
semantic ANSI fallbacks.

### Terminal compatibility

- Redirected output contains no generated ANSI colors.
- Redirected output does not animate.
- Nonempty NO_COLOR disables coloring.
- TERM=dumb disables coloring.
- Explicit color none disables coloring.
- Empty rendered output emits no color sequences.
- Colored presentation resets color state on interruption.

Semantic RGB requires a truecolor-capable terminal.

Automatic truecolor capability negotiation is not
implemented. Standalone ANSI fallback remains available.

### M4 qualification

Native Windows AMD64 qualification used Python 3.13.

| Test suite | Passing tests |
| --- | ---: |
| Original TextEngine v0.3.0 | 246 |
| Theme parser | 38 |
| Cross-platform resolver | 36 |
| Resolver filesystem boundaries | 20 |
| Semantic RGB presentation | 28 |
| Theme-aware CLI | 35 |
| Total automated regression | 403 |

Additional Windows qualification:

- 22 CLI smoke checks passed.
- All 11 installed palettes resolved and rendered.
- All 8 presentation presets exercised.
- All 10 semantic foreground roles exercised.
- All 5 status levels exercised.
- Row and typewriter demonstrations completed.
- All 13 inspected runtime files preserved.
- Active Gruvbox Dark selection preserved.
- All 20 filesystem boundary tests executed without skips.

The 22 supplemental smoke checks are not part of the
403-test automated regression count.

Linux runtime discovery has been tested through isolated
fixtures. Native Linux ARM64 qualification remains pending.

Live terminal demonstrations completed successfully.
Plain-text transcripts do not independently establish
visual color fidelity.

### Scope boundaries

The ThemeEngine integration milestone does not include:

- Installing or activating system themes.
- Modifying shell profiles.
- Modifying terminal backgrounds.
- External presentation preset definitions.
- Operating-system MOTD installation.
- Automatic truecolor capability negotiation.

These capabilities remain outside the current milestone.

## v0.4.0 milestone

ThemeEngine integration extends TextEngine with optional
semantic RGB terminal presentation.

Completed capabilities:

- Read-only ThemeEngine configuration parsing.
- Windows LOCALAPPDATA runtime discovery.
- Linux XDG configuration and data discovery.
- Automatic, explicit and standalone theme selection.
- Runtime configuration containment checks.
- Ten semantic foreground color roles.
- Standard ANSI fallback colors.
- 24-bit RGB foreground presentation.
- Theme-aware presentation presets.
- Theme-aware status messages.
- Explicit color override precedence.
- Theme inspection through the command line.
- Preservation of existing standalone behavior.
- Preservation of installed ThemeEngine configurations.

Qualification:

- Native Windows AMD64, Python 3.13.
- 403 automated regression tests.
- 22 supplemental end-to-end CLI checks.
- All 11 installed ThemeEngine palettes exercised.
- All 8 presentation presets exercised.
- All 10 semantic color roles exercised.
- All 13 inspected runtime files preserved.
- No new third-party dependencies.

The v0.4.0 milestone is a local development checkpoint.

Native Linux ARM64 qualification, operating-system MOTD
integration and Enterprise Disrespect Engine integration
remain subsequent milestones.

Automatic truecolor capability negotiation is not included.

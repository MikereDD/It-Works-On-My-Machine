# TextEngine

**Typezer∅ Systems | It Works On My Machine**

A lightweight terminal typography engine that transforms
ordinary text into large terminal artwork.

## Version

0.4.0 - Cross-platform qualified ThemeEngine integration milestone.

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
- Optional read-only ThemeEngine integration.
- Automatic and explicit installed theme selection.
- Ten semantic foreground color roles.
- 24-bit RGB foreground presentation.
- Standalone ANSI fallback behavior.
- Theme-aware presets and status messages.
- No third-party Python dependencies.

## Requirements

Python 3.10 or newer (proposed minimum).

Verified environments and compatibility scope:

- Current M8.2A full Windows AMD64 TextEngine suite: Python 3.13.14,
  408/408 tests. The implementation is unchanged by the EDE lifecycle remediation.
- Historical M5 qualification: Windows AMD64 Python 3.13.14 and
  Arch Linux ARM Python 3.14.7 (aarch64), using the then-current 403-test suite.
- Python 3.10 remains a proposed minimum, not an independently qualified version.
  M8.2A's Python 3.11.15, 3.12.9 and 3.14.9 checks were focused EDE
  lifecycle/capture/encoding checks, not complete TextEngine qualification.

See [current qualification](../EnterpriseDisrespectEngine/QUALIFICATION.md#current-remediation-qualification)
for retained evidence and limits; M8.2A did not perform fresh Linux-native qualification.

### Windows Unicode transport

Standalone TextEngine needs Unicode-capable stdout for compact artwork,
Unicode borders/ink/status text and help containing Unicode option values.
On legacy Windows stdio, use `python -X utf8` in place of `python` in the
examples below, including when redirecting Unicode output. For example:

    python -X utf8 textengine.py --help
    python -X utf8 textengine.py --text "READY" --font compact

UTF-8 stdio can also be supplied through the child process's
`PYTHONIOENCODING=utf-8`. Redirected output is static and uncolored, not
necessarily ASCII. Disabling interpreter UTF-8 mode (`PYTHONUTF8=0`) is distinct
from choosing a UTF-8 stdio transport. The current 408-test Windows pass used
UTF-8 stdio with interpreter UTF-8 mode disabled and preferred encoding cp1252.
The initial forced-cp1252-stdio failure is retained in the linked qualification
record. EDE provides its own UTF-8 output/child transport; standalone TextEngine
does not inherit that guarantee merely by sharing the repository.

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

Current retained Windows regression qualification (M8.2A):

- Windows AMD64, Python 3.13.14: 408/408 tests, zero failures, errors or skips.
- The 408-test suite includes the five CLI cancellation-boundary tests added
  after the historical 403-test M4/M5 milestone; the compatibility version is unchanged.
- The command above requires UTF-8 stdio for the standalone renderer on legacy
  Windows, as described under Windows Unicode transport.

The M4/M5 counts and native Linux results below are historical qualification
records for their named implementations, not fresh M8.2A Linux results.
See [EDE qualification](../EnterpriseDisrespectEngine/QUALIFICATION.md#current-remediation-qualification)
for current retained executions and the initially unsuccessful transport run.
No application regression was rerun for the M8.2B documentation-only changes.

## Current limitations

- Genuine lowercase glyphs are not yet available.
- Unsupported Unicode characters use the fallback glyph.
- Unicode artwork requires compatible terminal encoding.
- Full Unicode display-width handling is not implemented.
- Runtime/theme installation and production shell deployment are separate from repository integration.

## Implemented integrations and deployment boundary

- ThemeEngine integration is implemented as optional, read-only installed
  configuration discovery and semantic color resolution; see the section below.
- The repository's [ARAKIEL MOTD renderer](../../../Arakiel/lib/motd.sh) implements
  the TextEngine welcome-banner integration. It resolves a separately installed
  `$HOME/.local/share/typezero/textengine` runtime using `/usr/bin/python3`,
  validates bounded captured output, and falls back to its original heading
  when the runtime is unavailable or invalid. It is not a checkout-relative installer.
- [Enterprise Disrespect Engine](../EnterpriseDisrespectEngine/README.md) is an
  implemented standalone consumer of TextEngine, not a future presentation mode.

Checking out or integrating this repository does not install TextEngine, change
shell startup files, activate themes, or deploy the MOTD. Those are separately
controlled operations. The `motd` preset alone never installs a login message.
M8.2A and M8.2B performed no production installation or configuration changes.
External preset files, true lowercase glyphs and general Unicode display-width
handling remain limitations; implemented integrations are no longer roadmap items.

## Origin

TextEngine originated from the Enterprise Disrespect
Engine v2.0.1, an unnecessarily elaborate Bash script
created to deliver two words with enterprise-grade
dramatic presentation.

The original experiment inspired a reusable typography
and terminal presentation engine.

## License

Apache License 2.0, under the parent IWOMM repository.

## v0.3.0 milestone (historical M3)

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
- Native Linux ARM64 qualification was pending at M3.
  The superseding v0.4.0 implementation was qualified at M5.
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
| `hex_to_rgb(value)` | Convert hexadecimal RGB to integer components |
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

### M4 qualification (historical)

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

At M4, Linux runtime discovery was tested through isolated
fixtures. Native Linux ARM64 qualification was subsequently
completed at M5 against the same implementation.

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

These capabilities were outside the M4 ThemeEngine qualification scope.
Later repository-side consumers do not turn TextEngine into a system installer.

## v0.4.0 milestone (historical M4/M5 checkpoint)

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

At the historical v0.4.0 M4/M5 checkpoint, the Forgejo development
candidate had completed native Windows and Linux ARM64 qualification.

MOTD and Enterprise Disrespect Engine integration were subsequent milestones
at that checkpoint and have since been implemented as repository consumers;
see Implemented integrations and deployment boundary above. Their presence
does not imply installation, deployment or qualification of later changes on Linux.

Automatic truecolor capability negotiation is not included.

## M5 cross-platform qualification (historical)

Qualification completed against the exact v0.4.0 implementation:

    76bb545b7f020aed2886a7f6a32116b1a223adea

The same implementation was evaluated on both native platforms
without platform-specific source modifications.

### Native environments

| Component | NETZACH | ARAKIEL |
| --- | --- | --- |
| Operating system | Windows | Arch Linux ARM |
| Architecture | AMD64 | ARM64 / aarch64 |
| Python | 3.13.14 | 3.14.7 |
| Active theme | Gruvbox Dark | PaperColor |
| TextEngine | 0.4.0 | 0.4.0 |

### Qualification results

| Qualification | Passing executions |
| --- | ---: |
| Windows automated regression | 403/403 |
| Linux automated regression | 403/403 |
| Windows supplemental CLI checks | 22/22 |
| Linux supplemental CLI and PTY checks | 44/44 |
| Bash interoperability | 13/13 |
| Zsh interoperability | 13/13 |
| Total successful qualification executions | 898/898 |

At M5, the permanent automated regression suite contained 403 tests.
That historical suite was executed independently on both native platforms.

The combined accounting includes 806 successful automated
test executions and 92 successful supplemental checks.

No automated regression failures, errors or skipped tests
were reported in the qualified runs.

### Native Linux qualification

- Python interpreter: /usr/bin/python3.
- Python version: 3.14.7.
- Native architecture: aarch64.
- Filesystem and stdout encoding: UTF-8.
- Forced Python UTF-8 mode: disabled.
- Automated regression execution time: 13.037 seconds.
- All 20 filesystem boundary tests executed without skips.
- All 11 installed palettes resolved and rendered.
- All 8 presentation presets exercised.
- All 10 semantic RGB roles verified.
- All 5 status levels exercised.
- Both animation demonstrations completed.

### Native CLI and pseudo-terminal verification

| Category | Passing checks |
| --- | ---: |
| Automatic active-theme resolution | 1 |
| Installed theme RGB and reset sequences | 11 |
| Semantic RGB color roles | 10 |
| ANSI precedence and terminal output behavior | 6 |
| Theme inspection option conflicts | 8 |
| Invalid explicit selections | 3 |
| Isolated XDG runtime behavior | 5 |
| Total | 44 |

Pseudo-terminal checks verified actual emitted RGB foreground
sequences and terminal reset bytes.

These checks do not independently establish physical display
color fidelity or automatic truecolor capability negotiation.

The initial supplemental harness incorrectly expected 45 checks.
All 44 implemented functional checks passed. The accounting was
corrected and a separate postflight verified runtime and repository
preservation. No implementation correction was required.

### Bash and Zsh interoperability

Qualified native shells:

- GNU Bash 5.3.15.
- Zsh 5.9.2.

Each shell passed 13 checks covering:

- Absolute invocation outside the repository.
- Automatic theme discovery.
- Quoted text arguments.
- File paths containing spaces.
- UTF-8 file and Unicode preservation.
- Redirected output without ANSI sequences.
- Redirected animation bypass.
- Failure-label exit status semantics.
- Invalid theme exit status propagation.
- CLI conflict exit status propagation.
- Command substitution.
- Static 66-column MOTD presentation.
- Pipeline interoperability.

Shell qualification used profile-independent invocations.

Actual interactive shell startup and installed MOTD integration were
outside M5. The later repository MOTD consumer is implemented, but these
historical interoperability results do not qualify a subsequent deployment.

### Runtime and repository preservation

- Windows: 13 inspected ThemeEngine runtime files preserved.
- Linux: 14 inspected ThemeEngine runtime files preserved.
- Both active system theme selections preserved.
- Both native regression environments retained the same candidate.
- No third-party Python dependencies introduced.
- No production MOTD or shell startup changes performed.
- Forgejo development branch synchronized at the qualified candidate.
- Local main branches preserved.

### Qualification boundaries

M5 establishes native Windows AMD64 and Linux ARM64 compatibility
for the tested implementation and environments.

Python 3.10 remains the proposed minimum rather than an independently
qualified interpreter version.

Other operating systems, processor architectures and interpreter
versions are not implied to be qualified.

Automatic truecolor negotiation, external preset definitions
and installed operating-system MOTD integration remain outside
the v0.4.0 qualification scope.

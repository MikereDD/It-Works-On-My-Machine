# Enterprise Disrespect Engine

Version 3.0.0

A deliberately overengineered terminal presentation application
for delivering humorous messages with the full weight of
fictional enterprise bureaucracy.

Built on TextEngine v0.4.0 and compatible with the repository's
ThemeEngine configuration.

## What it does

- Renders custom messages using reusable terminal typography.
- Provides static, row-reveal and typewriter animation.
- Supports semantic RGB colors and conventional ANSI colors.
- Presents a fictional AI review board in standard and enterprise modes.
- Supports native PowerShell and Bash launchers.
- Adapts presentation width to the current terminal.
- Supports cancellation without intentionally terminating the invoking shell.

The review board is entirely simulated. References to GPT,
Claude, Kimi and Hermes are fictional humorous assessments.
No external AI models are contacted.

EDE does not make network requests, require administrator
privileges or modify persistent theme settings.

## Requirements

- Intended Python compatibility: 3.11 or newer.
  M8.2A exercised 45 focused Windows lifecycle/capture/encoding checks on each
  of Python 3.11.15, 3.12.9 and 3.14.9; these are not complete older-version
  qualification or independent remediation acceptance.
- PowerShell for the Windows launcher.
- Bash for the Linux launcher.
- The sibling TextEngine v0.4.0 runtime.

The retained M8.2A complete Windows AMD64 qualification used Python
3.13.14 and passed 192 EDE tests. The current inventory contains 196
identities, including four additional teardown regressions.

M8.2D adds focused Windows and native Linux ARM64 qualification, using
Python 3.13.14 and 3.14.7 respectively. Complete final-candidate regression
remains pending. See [qualification scope](QUALIFICATION.md#current-remediation-qualification).

No third-party Python packages are required.

## Installation

Use the repository checkout and preserve the sibling layout:

    Shared/tools/
        EnterpriseDisrespectEngine/
            ede.py
            ede.ps1
            ede.sh
        TextEngine/
            textengine.py
            ...

EDE resolves TextEngine relative to its own source location.
It does not require the caller to use a particular working directory.

Do not copy the EDE entry point alone without its supporting
modules and the complete sibling TextEngine runtime.

## Quick start

Run these examples from the repository root.

### Windows PowerShell

    & .\Shared\tools\EnterpriseDisrespectEngine\ede.ps1

    & .\Shared\tools\EnterpriseDisrespectEngine\ede.ps1 --enterprise

    & .\Shared\tools\EnterpriseDisrespectEngine\ede.ps1 --quick --message=READY

### Linux Bash

    bash Shared/tools/EnterpriseDisrespectEngine/ede.sh

    bash Shared/tools/EnterpriseDisrespectEngine/ede.sh --enterprise

    bash Shared/tools/EnterpriseDisrespectEngine/ede.sh --quick --message=READY

Execute the launchers normally. Do not source or dot-source them.

### Direct Python invocation

Windows:

    python -B Shared/tools/EnterpriseDisrespectEngine/ede.py --help

Linux:

    python3 -B Shared/tools/EnterpriseDisrespectEngine/ede.py --help

## Presentation modes

| Mode | Behavior |
|---|---|
| --standard | Complete initialization, fictional review and final presentation. |
| --enterprise | Extended fictional review board and assessment sequence. |
| --quick | Final message only, with the selected presentation effect. |
| --silent | Final message only, rendered statically. |
| --diagnostic | Application, renderer, terminal and theme inspection. |

Standard mode is the default.

Presentation modes are mutually exclusive.

## Customization

| Option | Supported values or behavior |
|---|---|
| --message | Custom final message. |
| --clean | Use the nonprofane default message. |
| --font | block, classic, compact |
| --ink | #, *, +, @, or the solid block glyph |
| --width | 8 through 500 columns |
| --border | none, ascii, single, double, rounded |
| --effect | static, rows, typewriter |
| --delay | 0 through 2 seconds per animation step |
| --pause | 0 through 60 seconds between sequence steps |
| --theme | auto, none, or a supported theme identifier |
| --color | ANSI color, semantic color role, or none |
| --instant | Disable animation and sequence pacing. |
| --no-color | Suppress color output. |
| --timestamp | Enable timestamps in status messages. |
| --version | Display the EDE version. |
| --help | Display command-line usage. |

The default message contains profanity. Use --clean for the
nonprofane default, or --message to supply your own text.

The --clean option does not rewrite an explicitly supplied message.

## Examples

The following examples use the direct Python entry point.
On Linux, use python3 in place of python where appropriate.

Clean enterprise presentation:

    python Shared/tools/EnterpriseDisrespectEngine/ede.py --enterprise --clean

Custom message with animated rows:

    python Shared/tools/EnterpriseDisrespectEngine/ede.py --quick --message="ACCESS DENIED" --effect=rows --delay=0.15

Compact static presentation:

    python Shared/tools/EnterpriseDisrespectEngine/ede.py --silent --message=READY --font=compact --width=40

Standalone ANSI presentation:

    python Shared/tools/EnterpriseDisrespectEngine/ede.py --quick --message=READY --theme=none --color=red

Instant, uncolored output:

    python Shared/tools/EnterpriseDisrespectEngine/ede.py --quick --message=READY --instant --no-color

Inspect the active theme and runtime:

    python Shared/tools/EnterpriseDisrespectEngine/ede.py --diagnostic

## Theme integration

EDE delegates typography, color resolution and presentation
to TextEngine.

The default theme selection is auto. Theme definitions and
selection remain owned by ThemeEngine.

Supported semantic color roles:

- accent
- accent-bright
- success
- warning
- error
- secondary
- info
- text
- muted
- bright

Conventional ANSI foreground colors are also available:

red, green, yellow, blue, magenta, cyan and white.

Use --theme=none to disable theme discovery.

Use --color=none or --no-color to suppress color output.

## Terminal behavior

Interactive terminals support animation and color.

Redirected EDE output is static and uncolored. EDE also
suppresses animation and color when TERM=dumb.

NO_COLOR suppresses EDE color output.

Interactive width is constrained by the detected terminal
width. Extremely narrow terminals use a plain-text fallback.

Explicit width remains available for redirected output.

The --instant option disables animation and pauses without
otherwise requiring color suppression.

## Cancellation

Press Ctrl+C during an active presentation. Handled application
cancellation reports:

    EDE cancelled.

and returns status 130. In the uncommitted remediation candidate, main-thread
SIGINT/SIGBREAK requests are recording-only during renderer creation,
owned-child waits, cleanup and terminal recovery. Cancellation is raised at
safe checkpoints before creation and after a normal `Popen` handle is owned,
not asynchronously across the critical handle-transfer boundary.

During teardown, selected interrupted handler restorations receive bounded
retries, and remaining saved handlers receive independent restoration
attempts. An existing primary exception is preserved. A pending cancellation
at the qualified completion boundary does not silently return success.
Restoration refusal is surfaced or recorded, not treated as successful.

Delivery allows a brief bounded cooperative opportunity before forcing an
owned child to stop. Captured preflights may stop immediately. Reaping uses
a monotonic cleanup budget, and captured stdout/stderr receive independent
cleanup attempts. Primary exceptions remain primary; secondary failures are
retained as exception notes. Capture-error wrappers can retain those notes
only on their causes, so some secondary details may be absent from CLI output.

The parent attempts foreground recovery after interrupted/error delivery only
for color-eligible TTY output. Redirected output, explicit color none,
nonempty NO_COLOR and TERM=dumb do not emit recovery ANSI. EDE configuration
itself suppresses color whenever NO_COLOR is present. Stream recovery failure
does not replace the primary cancellation. These are best-effort bounded
operations, not hard real-time guarantees for arbitrary OS or stream methods.

The supported constructor must return its process handle or fail without
concealing a started child. Arbitrary constructors that hide started handles,
hostile cross-thread exception injection and competing signal-handler mutation
are not recovery promises. Production Windows code does not broadcast console
events to unrelated processes.

M8.2A and M8.2D controlled Windows private-console CTRL_BREAK checks
observed status 130 and owned-child reaping. They are not physical Ctrl+C.
M8.2D native Linux qualification exercised real POSIX cooperative SIGINT
and forced owned-child termination using controlled subprocess fixtures.

Historical M7 Linux PTY results apply to the earlier implementation.
Historical Windows physical Ctrl+C observed interruption, a diagnostic,
shell survival and recovery; subsequent PowerShell LASTEXITCODE was zero,
but the Python process status remains independently unmeasured.

See [qualification and limitations](QUALIFICATION.md#current-remediation-qualification).
Final independent findings closure remains pending.

## Exit behavior

- 0: Successful presentation or informational command.
- 2: Invalid command-line or application configuration.
- 130: Handled application cancellation.
- Other nonzero values: Runtime, renderer or output failure.

A fictional FAIL status in the presentation is humorous
content, not an actual application failure.

## Architecture

EDE owns application-specific messages, configuration,
sequence orchestration and native launchers.

TextEngine owns typography, layout, animation, borders,
status formatting and color presentation.

ThemeEngine owns persistent theme definitions and selection.

See ARCHITECTURE.md for the implementation contract.

## Testing

From the repository root:

    python -B -m unittest discover -s Shared/tools/EnterpriseDisrespectEngine/tests -p "test_*.py" -v

    python -B -m unittest discover -s Shared/tools/TextEngine/tests -p "test_*.py" -v

Set PYTHONDONTWRITEBYTECODE=1 when qualifying source
preservation across subprocess-based tests.

The current Windows EDE inventory contains 196 tests: 161 historical
identities, 31 M8.2A additions and four M8.2D teardown additions.

M8.2A retained 192/192 EDE and 408/408 TextEngine passes on Python
3.13.14, totaling 600 primary complete Windows suite executions.
M8.2D retained focused Windows and native Linux lifecycle qualification.
Overlapping checks are reported separately, never added to that total.
The final complete 196-test Windows suite remains pending.

Standalone TextEngine on legacy Windows requires UTF-8 stdio for Unicode
artwork/help; use `python -X utf8` for its command above or provide UTF-8 stdio
in the child environment. The retained final TextEngine suite used UTF-8 stdio
with PYTHONUTF8=0; EDE's suite retained cp1252/ASCII transport coverage through
its own UTF-8 handling. The initial failed TextEngine cp1252-stdio execution
and its transport attribution remain in the qualification record.

Historical M7 Linux qualification skipped 18 Windows-specific EDE tests.
That historical skip count must not be projected onto the current suite.
M8.2D passed 68 selected native Linux lifecycle tests with no skips;
complete Linux discovery remains pending.

M8.2B and M8.2D.6 use static documentation validation and retained evidence,
with no additional application regression execution.

## Development status

This is an uncommitted remediation candidate on a Forgejo-oriented development
branch, not a public release, merge authorization or production deployment.
M8.2C independent review returned FAIL; subsequent M8.2D coordinator-led
qualification verified the corrected lifecycle implementation and portable
fixtures. Final independent findings closure and integrated regression
remain pending.

See CHANGELOG.md and QUALIFICATION.md for implementation
history, validated behavior and remaining limitations.

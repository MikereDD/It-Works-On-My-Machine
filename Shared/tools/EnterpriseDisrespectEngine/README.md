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
  Python 3.11 and 3.12 have not been independently qualified.
- PowerShell for the Windows launcher.
- Bash for the Linux launcher.
- The sibling TextEngine v0.4.0 runtime.

Native qualification was performed using Python 3.13.14 on
Windows AMD64 and Python 3.14.7 on Linux ARM64.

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

Press Ctrl+C during an active presentation.

EDE is designed to stop the sequence, clean up its active
renderer and report:

    EDE cancelled.

The application cancellation exit status is intended to be 130.

Linux PTY qualification verified exit status 130, terminal
color restoration, renderer cleanup and successful recovery.

Windows physical Ctrl+C qualification verified interruption,
the cancellation diagnostic, shell survival and recovery.
PowerShell reported a subsequent LASTEXITCODE of zero;
the actual Python process exit status was not independently
verified in that physical-interruption session.

See QUALIFICATION.md for the precise validation scope.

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

The full Windows suite contains 161 EDE tests.
Linux skips 18 Windows-specific EDE tests.

## Development status

This is a Forgejo development milestone, not a public release.

See CHANGELOG.md and QUALIFICATION.md for implementation
history, validated behavior and remaining limitations.

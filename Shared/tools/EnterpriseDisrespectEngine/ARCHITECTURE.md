# Enterprise Disrespect Engine

## Architecture and implementation contract

Target version: 3.0.0

Status: M7 implemented; qualification scope recorded in QUALIFICATION.md

Foundation: TextEngine v0.4.0

## Purpose

Enterprise Disrespect Engine (EDE) is a humorous terminal
presentation application built on the reusable TextEngine
typography and presentation runtime.

EDE owns application-specific messages, simulated review
sequences, pacing, configuration and launchers.

TextEngine owns typography, alignment, fonts, borders,
animation effects, status formatting and semantic colors.

ThemeEngine owns terminal theme definitions and selection.

## Application boundaries

- EDE is a separate consumer of TextEngine.
- Do not duplicate typography or presentation algorithms.
- Preserve the existing TextEngine implementation except for the
  qualified CLI cancellation correction documented below.
- Do not modify the deployed ARAKIEL MOTD.
- Use only Python standard-library dependencies.
- Do not require administrator privileges.
- Do not perform network requests.
- Do not invoke external AI APIs.
- Do not modify persistent theme settings.
- Do not terminate the invoking shell.

## Implemented modules

| Module | Responsibility |
|---|---|
| ede.py | Application entry point and argument parsing |
| sequence.py | Sequence definitions and execution |
| renderer.py | TextEngine public CLI adapter |
| messages.py | Built-in humorous message catalog |
| configuration.py | Validated application settings |
| ede.sh | Bash launcher |
| ede.ps1 | PowerShell launcher |

## TextEngine integration

Resolve the sibling TextEngine runtime relative to the
application's own physical source location.

Do not depend on the caller's working directory.

Use the current Python interpreter for child execution.

Invoke TextEngine with an explicit argument list, never
through shell interpolation or dynamically evaluated code.

Validate the supported TextEngine version before execution.

Preserve standard output and terminal capability detection
so TextEngine can provide native animation and semantic
color presentation.

A missing or incompatible renderer must produce a concise
diagnostic and a nonzero application exit status.

Application failures must never exit the parent shell.

## Presentation modes

### Standard

A complete humorous initialization, simulated assessment
and final typography sequence.

### Enterprise

An extended simulated review board with deliberately
excessive diagnostic and assessment messages.

### Quick

Render the selected final message without the review
sequence.

### Silent

Render only the static final message.

### Diagnostic

Inspect application, renderer and terminal compatibility
without executing a disrespect sequence.

## Simulated review board

The review board may contain fictional assessments
attributed to GPT, Claude, Kimi and Hermes.

Every assessment must be identified as simulated.

No output may imply that a real model was contacted,
that an external assessment occurred or that a third
party endorsed the displayed message.

## Application configuration

- Presentation mode.
- Custom final message.
- Profanity preference.
- Font selection.
- Ink selection.
- Terminal width.
- Border selection.
- Animation effect.
- Animation delay.
- Sequence pacing.
- Semantic theme selection.
- Color suppression.
- Timestamp preference.

All configuration values must be validated before the
presentation begins.

Invalid configuration must not produce partially
executed presentation sequences.

## Terminal behavior

Interactive terminals may use animation and semantic RGB
presentation.

Redirected output must be deterministic and free of
animation control sequences.

Honor NO_COLOR and TERM=dumb behavior through TextEngine.

Detect terminal width and avoid oversized fixed layouts.

Cancellation must stop the active sequence and allow the
parent terminal or SSH session to remain usable.

A successful humorous presentation returns exit status 0.
A fictional FAIL status message does not represent a real
application failure.

## Qualification requirements

- Native Windows AMD64 testing.
- Native Linux ARM64 testing.
- Working-directory independence.
- Paths containing spaces.
- Missing and incompatible renderer handling.
- Renderer failure propagation.
- Invalid configuration rejection.
- Exact custom-message argument preservation.
- Static redirected output.
- Color suppression.
- Narrow terminal behavior.
- Cancellation and shell survival.
- No unexpected filesystem modifications.
- No production MOTD or ThemeEngine modifications.
- Clearly identified simulated assessments.

## Development milestones

- M7.1: Inventory and architecture.
- M7.2: Core sequence orchestrator.
- M7.3: Simulated AI review board.
- M7.4: Configuration and presentation modes.
- M7.5: Native shell launchers.
- M7.6: Regression and lifecycle qualification.
- M7.7: Native cross-platform acceptance.
- M7.8: Documentation and synchronization.

## Baseline

Branch: feat/enterprise-disrespect-engine

Parent integration commit:
39d44e59f21155c678640a2e6754dc5c51b06a9e

TextEngine: 0.4.0

ARAKIEL production MOTD: 3.1

The existing production runtime is outside the scope
of EDE implementation and testing.


## Qualified implementation exception

Native Linux cancellation qualification exposed an unhandled
KeyboardInterrupt at the TextEngine CLI entry boundary.

Commit 1e2cd80 introduced a narrowly scoped exception handler
and five permanent CLI regression tests.

The correction preserves the importable API, typography,
presentation algorithms and TextEngine compatibility version.

The separate TextEngine development branch and installed
production runtime remain unchanged.

This is the only TextEngine implementation exception within
the EDE development milestone.

See QUALIFICATION.md for the verified cancellation behavior
and remaining Windows exit-status limitation.

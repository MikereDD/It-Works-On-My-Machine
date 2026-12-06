# Enterprise Disrespect Engine Changelog

## Uncommitted M8.2D cancellation teardown and portable fixtures

Application version remains 3.0.0; TextEngine compatibility remains 0.4.0.

- Retry selected interrupted signal-handler restorations and attempt all saved
  handlers without abandoning later ones.
- Preserve primary exceptions and propagate pending cancellation at the
  qualified teardown boundary.
- Add four teardown regression identities, bringing the current Windows
  EDE inventory to 196 without removing earlier identities.
- Correct forced ownership and terminal fixtures to resist cooperative SIGINT.
- Use Windows marker acknowledgment and native POSIX SIGINT as distinct
  cooperative fixture mechanisms.
- Retain the original failed M8.2C review and subsequent unsuccessful Linux
  fixture and harness executions.
- Qualify 72 expanded Windows lifecycle checks, three restoration controls,
  23 selected independent strict checks, 68 native Linux lifecycle checks,
  20 cooperative stress executions, a forced control and 22 final Windows
  fixture-delta checks. These executions overlap.
- Preserve the exact final executable/test identity through documentation
  reconciliation.

Complete integrated regression and final findings closure remain pending.
Physical Windows Ctrl+C process-exit verification remains outstanding.

See [current qualification](QUALIFICATION.md#current-remediation-qualification).

## Historical M8.2A lifecycle remediation / M8.2B documentation

Application version remains 3.0.0; TextEngine compatibility remains 0.4.0.
Baseline HEAD: `1cb02839dc203b79684b2af1a1b779bb29128ac5`.
Branch: `fix/ede-cancellation-lifecycle`. There is no remediation commit hash.

- Record cancellation requests during critical creation, owned wait and cleanup
  operations; check only at ownership-safe boundaries.
- Give delivery a bounded cooperative opportunity before forced owned-child
  cleanup, with independent captured-stream closure attempts.
- Preserve the primary exception, retain secondary cleanup failures as notes,
  and attempt parent-side reset only for eligible colored TTY output.
- Add 31 lifecycle regressions, preserving all 161 historical EDE identities:
  the M8.2A Windows EDE suite contained 192 tests.
- Retained Python 3.13.14 Windows full-suite results: TextEngine 408/408,
  EDE 192/192; primary full-suite total 600. Focused Python 3.11.15, 3.12.9 and
  3.14.9 results are 45/45 each; applicable retained independent checks 8/8;
  private-console native Windows scenarios 20/20. These overlapping checks
  are not added to 600.
- Retain the initially unsuccessful TextEngine cp1252-stdio execution and the
  unchanged-source UTF-8 transport attribution. Interpreter UTF-8 mode stayed
  disabled; no TextEngine implementation change was made to pass.
- Retain the secondary capture-wrapper cleanup-note diagnostic limitation:
  chained causes keep notes that the CLI wrapper may not print.
- M8.2B corrects current-facing documentation only; no executable/test changes,
  regression reruns, versions, production installation or independent acceptance.

Controlled CTRL_BREAK is not physical Ctrl+C. At the historical M8.2A
checkpoint, no fresh Linux-native remediation or complete older-interpreter
qualification was claimed. Constructors hiding
started handles and hard real-time cleanup guarantees are outside the contract.
See [current qualification](QUALIFICATION.md#current-remediation-qualification).

## 3.0.0 - 2026-12-06 (historical M7)

Initial standalone Enterprise Disrespect Engine development
milestone built on TextEngine v0.4.0.

### Added

- Validated presentation sequence orchestration.
- TextEngine CLI integration through explicit subprocess arguments.
- Fictional GPT, Claude, Kimi and Hermes review board.
- Standard, enterprise, quick, silent and diagnostic modes.
- Custom messages and nonprofane default selection.
- Font, ink, width, border, animation and pacing configuration.
- Semantic theme colors and ANSI foreground color selection.
- Automatic terminal-width constraints and narrow-width fallback.
- Static uncolored redirected presentation.
- Native PowerShell and Bash launchers.
- Renderer version verification and presentation preflight.
- Application configuration, lifecycle and integration regression tests.

### Fixed

- Preserve caller environment variables across native launcher execution.
- Enforce UTF-8 presentation transport across legacy Windows encodings.
- Improve responsiveness during renderer and preflight cancellation.
- Close captured renderer streams during exceptional cleanup.
- Return a handled cancellation status from the TextEngine CLI
  instead of exposing an unhandled KeyboardInterrupt traceback.

### Qualification

Implementation commit:

    1e2cd80cc88799f7f36a2a232fa3f7778c478751

- Windows AMD64: 408 TextEngine and 161 EDE regression passes.
- Linux ARM64: 408 TextEngine and 143 EDE regression passes.
- Linux: 18 expected Windows-specific EDE test skips.
- Combined full regression executions passed: 1,120.
- Integrated Linux cancellation: 12/12 native scenarios,
  covering 144/144 lifecycle assertions.
- Windows interactive animation, cancellation diagnostic,
  shell survival and post-cancellation recovery verified.
- Windows physical cancellation process exit status remains unverified.
- Qualified source fingerprints: 56/56 preserved.
- Installed ARAKIEL production files: 5/5 preserved.

See QUALIFICATION.md for evidence and limitations.

### Scope

- Forgejo development milestone only.
- No public release or production installation.
- No external AI calls or additional Python dependencies.
- No persistent theme configuration changes.
- TextEngine CLI correction is integrated into the EDE feature
  branch; the separate TextEngine feature branch remains unchanged.

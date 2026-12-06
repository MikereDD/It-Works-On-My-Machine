# Enterprise Disrespect Engine Changelog

## 3.0.0 - 2026-12-06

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

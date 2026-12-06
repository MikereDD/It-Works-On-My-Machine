# TextEngine Changelog

## Unreleased - EDE integration correction

Compatibility version remains 0.4.0.

### Fixed

- Handle KeyboardInterrupt at the CLI entry boundary.
- Return status 130 for handled CLI cancellation.
- Avoid an unhandled cancellation traceback.
- Add five permanent CLI entry-boundary regression tests.

### Validation

- Implementation commit: 1e2cd80.
- Windows AMD64: 408/408 TextEngine regression tests.
- Linux ARM64: 408/408 TextEngine regression tests.
- Four standalone native cancellation scenarios passed.
- Twelve integrated Linux EDE cancellation scenarios passed.
- Windows physical colored-row interruption and recovery verified.
- Windows physical cancellation process exit status remains unverified.

### Scope

- EDE feature-branch integration correction only.
- No TextEngine version change or public release.
- Separate TextEngine feature branch unchanged.
- Installed ARAKIEL production runtime unchanged.
- Historical v0.4.0 qualification record retained below.

## 0.4.0 - 2026-12-05

ThemeEngine integration and cross-platform qualification.

### Added

- Read-only ThemeEngine configuration parsing and validation.
- Windows LOCALAPPDATA runtime discovery.
- Linux XDG configuration and data discovery.
- Automatic, explicit and standalone theme selection.
- Runtime configuration containment checks.
- Ten semantic foreground color roles.
- 24-bit RGB foreground presentation.
- Theme-aware presentation presets and status messages.
- Theme inspection through the command line.
- Semantic ANSI fallback behavior.

### Validation

- Qualified implementation: 76bb545.
- Windows AMD64, Python 3.13.14: 403/403 regression tests.
- Linux ARM64, Python 3.14.7: 403/403 regression tests.
- Windows supplemental CLI qualification: 22/22.
- Linux supplemental CLI and PTY qualification: 44/44.
- Bash interoperability: 13/13.
- Zsh interoperability: 13/13.
- 898 successful qualification executions across both platforms.
- All 11 installed palettes exercised on each platform.
- Windows runtime preservation: 13/13 inspected files.
- Linux runtime preservation: 14/14 inspected files.
- No new third-party dependencies.

### Scope

- Forgejo development milestone, not a public release.
- Installed MOTD integration remains subsequent work.
- Automatic truecolor capability negotiation is not included.

## 0.3.0 - 2026-12-05

Terminal presentation development milestone.

### Added

- Static, row-reveal and typewriter presentation effects.
- Configurable animation delays.
- Optional ANSI foreground colors.
- Four decorative border styles.
- Configurable border padding and width-aware alignment.
- Five status-message levels.
- Local and UTC timestamps.
- Visible escaping of embedded terminal control characters.
- Eight reusable presentation presets.
- Explicit command-line overrides of preset settings.
- Shared immutable ink configuration.

### Validation

- Windows AMD64: 246 passing regression tests.
- Windows interactive terminal smoke qualification.
- Earlier native Linux baseline: 107 passing tests.
- Subsequent full Linux qualification completed under v0.4.0.
- Milestone commit: 5be64e8.
- No third-party Python dependencies.

## 0.2.0 - 2026-12-05

Extensible typography development milestone.

### Added

- JSON bitmap and literal font definitions.
- Dynamic font discovery.
- Variable glyph widths and font heights.
- Classic outlined ASCII font.
- Compact Unicode box-drawing font.
- Complete printable ASCII punctuation coverage.
- Font collection acceptance tests.
- Punctuation acceptance tests.
- Whitespace preservation acceptance tests.

### Changed

- Font-aware layout and word wrapping.
- Preservation of internal spaces and indentation.
- Four-character tab expansion.
- Font-specific alignment measurements.

### Validation

- 66 passing regression tests on NETZACH.
- Three fonts with 69 glyph definitions each.
- 207 total glyph definitions.
- Zero third-party dependencies.
- Native Linux validation pending.

## 0.1.0 - 2026-12-05

Initial standalone typography engine.

- Five-by-five block font.
- Direct text and plain text file input.
- Custom bitmap ink.
- Terminal-width detection.
- Word-aware wrapping.
- Left, center and right alignment.
- 24 passing regression tests.
- Baseline commit: c43f19f.

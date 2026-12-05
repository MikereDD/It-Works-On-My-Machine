# TextEngine Changelog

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

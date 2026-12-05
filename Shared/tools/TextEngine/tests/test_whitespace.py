"""Acceptance tests for input whitespace preservation."""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from textengine import (
    discover_fonts,
    load_font,
    render,
    render_line,
    wrap_line,
)


class WhitespaceTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.fonts = {
            name: load_font(path)
            for name, path in discover_fonts(
                ROOT / "fonts"
            ).items()
        }

    def test_multiple_internal_spaces(self):
        for name, font in self.fonts.items():
            with self.subTest(font=name):
                self.assertEqual(
                    render("A   B", font, width=120),
                    "\n".join(render_line("A   B", font)),
                )

    def test_leading_indentation(self):
        for name, font in self.fonts.items():
            with self.subTest(font=name):
                self.assertEqual(
                    render("  A", font, width=120),
                    "\n".join(render_line("  A", font)),
                )

    def test_tab_expansion(self):
        for name, font in self.fonts.items():
            with self.subTest(font=name):
                self.assertEqual(
                    render("A\tB", font, width=120),
                    "\n".join(render_line("A   B", font)),
                )

    def test_leading_tab(self):
        for name, font in self.fonts.items():
            with self.subTest(font=name):
                self.assertEqual(
                    render("\tA", font, width=120),
                    "\n".join(render_line("    A", font)),
                )

    def test_explicit_blank_line(self):
        for name, font in self.fonts.items():
            with self.subTest(font=name):
                expected = (
                    render("A", font)
                    + "\n\n\n\n"
                    + render("B", font)
                )

                self.assertEqual(
                    render("A\n\nB", font),
                    expected,
                )

    def test_whitespace_only_line(self):
        for name, font in self.fonts.items():
            with self.subTest(font=name):
                self.assertEqual(
                    render("A\n   \nB", font),
                    render("A\n\nB", font),
                )

    def test_trailing_spaces_trimmed(self):
        for name, font in self.fonts.items():
            with self.subTest(font=name):
                self.assertEqual(
                    render("A   ", font),
                    render("A", font),
                )

    def test_wrap_boundary_spaces(self):
        for name, font in self.fonts.items():
            with self.subTest(font=name):
                width = max(
                    font.measure("HELLO"),
                    font.measure("WORLD"),
                )

                self.assertEqual(
                    wrap_line("HELLO   WORLD", font, width),
                    ["HELLO", "WORLD"],
                )

    def test_preserve_spacing_when_it_fits(self):
        for name, font in self.fonts.items():
            with self.subTest(font=name):
                text = "A  B"
                width = font.measure(text)

                self.assertEqual(
                    wrap_line(text, font, width),
                    [text],
                )

    def test_whitespace_width_constraints(self):
        for name, font in self.fonts.items():
            minimum = max(
                font.glyph_width(char) for char in font
            )

            for width in range(minimum, 81):
                with self.subTest(font=name, width=width):
                    result = render(
                        "  HELLO   WORLD\t2026!",
                        font,
                        width=width,
                    )

                    self.assertTrue(
                        all(
                            len(row) <= width
                            for row in result.splitlines()
                        )
                    )


if __name__ == "__main__":
    unittest.main()

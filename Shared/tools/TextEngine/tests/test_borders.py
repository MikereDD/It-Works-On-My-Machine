"""Acceptance tests for decorative presentation borders."""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from presentation import frame
from textengine import discover_fonts, load_font, render


class BorderTests(unittest.TestCase):

    def test_default_has_no_border(self):
        self.assertEqual(frame("ABC"), "ABC")

    def test_explicit_none_preserves_text(self):
        text = "  ABC\n\n DEF"

        self.assertEqual(
            frame(text, border="none"),
            text,
        )

    def test_ascii_border(self):
        self.assertEqual(
            frame("ABC", border="ascii", padding=1),
            "+-----+\n| ABC |\n+-----+",
        )

    def test_single_border(self):
        self.assertEqual(
            frame("ABC", border="single", padding=1),
            "┌─────┐\n│ ABC │\n└─────┘",
        )

    def test_double_border(self):
        self.assertEqual(
            frame("ABC", border="double", padding=1),
            "╔═════╗\n║ ABC ║\n╚═════╝",
        )

    def test_rounded_border(self):
        self.assertEqual(
            frame("ABC", border="rounded", padding=1),
            "╭─────╮\n│ ABC │\n╰─────╯",
        )

    def test_zero_padding(self):
        self.assertEqual(
            frame("ABC", border="ascii", padding=0),
            "+---+\n|ABC|\n+---+",
        )

    def test_default_padding(self):
        self.assertEqual(
            frame("ABC", border="ascii"),
            "+-------+\n|  ABC  |\n+-------+",
        )

    def test_variable_row_lengths(self):
        self.assertEqual(
            frame("ABC\nD", border="ascii", padding=1),
            "+-----+\n| ABC |\n| D   |\n+-----+",
        )

    def test_blank_line_preserved(self):
        self.assertEqual(
            frame("A\n\nB", border="ascii", padding=0),
            "+-+\n|A|\n| |\n|B|\n+-+",
        )

    def test_leading_indentation_preserved(self):
        self.assertEqual(
            frame("  A", border="ascii", padding=0),
            "+---+\n|  A|\n+---+",
        )

    def test_empty_input(self):
        for border in (
            "none", "ascii", "single", "double", "rounded"
        ):
            with self.subTest(border=border):
                self.assertEqual(
                    frame("", border=border),
                    "",
                )

    def test_invalid_border_rejected(self):
        with self.assertRaises(ValueError):
            frame("ABC", border="invalid")

    def test_invalid_padding_rejected(self):
        for padding in (-1, 1.5, True, "2", None):
            with self.subTest(padding=padding):
                with self.assertRaises(ValueError):
                    frame(
                        "ABC",
                        border="ascii",
                        padding=padding,
                    )

    def test_border_does_not_generate_ansi(self):
        for border in (
            "ascii", "single", "double", "rounded"
        ):
            with self.subTest(border=border):
                result = frame("ABC", border=border)
                self.assertNotIn("\x1b", result)

    def test_all_fonts_compatible(self):
        for name, path in discover_fonts().items():
            font = load_font(path)
            text = render("HELLO", font, width=80)

            for border in (
                "ascii", "single", "double", "rounded"
            ):
                with self.subTest(font=name, border=border):
                    result = frame(
                        text,
                        border=border,
                        padding=2,
                    )

                    rows = result.split("\n")
                    original = text.split("\n")

                    self.assertEqual(
                        len(rows),
                        len(original) + 2,
                    )

                    self.assertEqual(
                        len({len(row) for row in rows}),
                        1,
                    )

                    for framed, raw in zip(
                        rows[1:-1],
                        original,
                    ):
                        self.assertEqual(
                            framed[3:-3].rstrip(),
                            raw.rstrip(),
                        )

    def test_border_width_overhead(self):
        for padding in range(5):
            with self.subTest(padding=padding):
                result = frame(
                    "ABCDE",
                    border="ascii",
                    padding=padding,
                )

                expected = 5 + 2 * padding + 2

                self.assertTrue(
                    all(
                        len(row) == expected
                        for row in result.split("\n")
                    )
                )


if __name__ == "__main__":
    unittest.main()

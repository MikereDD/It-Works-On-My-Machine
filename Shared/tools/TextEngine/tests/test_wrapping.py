"""Word-aware wrapping acceptance tests."""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from textengine import load_font, render


class WordWrappingTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.font = load_font(ROOT / "fonts" / "block.txt")

    def expected(self, *lines, width=80):
        return "\n\n".join(
            render(line, self.font, width=width)
            for line in lines
        )

    def test_preserve_complete_words(self):
        self.assertEqual(
            render("IT WORKS", self.font, width=30),
            self.expected("IT", "WORKS", width=30),
        )

    def test_pack_words_that_fit(self):
        self.assertEqual(
            render("IT IS GOOD", self.font, width=30),
            self.expected("IT IS", "GOOD", width=30),
        )

    def test_long_word_split(self):
        self.assertEqual(
            render("MACHINE", self.font, width=30),
            self.expected("MACHI", "NE", width=30),
        )

    def test_full_phrase(self):
        self.assertEqual(
            render(
                "IT WORKS ON MY MACHINE",
                self.font,
                width=30,
            ),
            self.expected(
                "IT", "WORKS", "ON MY", "MACHI", "NE",
                width=30,
            ),
        )

    def test_explicit_newline(self):
        self.assertEqual(
            render("IT\nWORKS", self.font, width=80),
            self.expected("IT", "WORKS", width=80),
        )

    def test_exact_width(self):
        self.assertEqual(
            render("WORKS", self.font, width=29),
            self.expected("WORKS", width=80),
        )

    def test_no_unnecessary_wrapping(self):
        self.assertEqual(
            render("IT WORKS", self.font, width=80),
            render("IT WORKS", self.font, width=120),
        )

    def test_width_constraint(self):
        for width in range(5, 81):
            with self.subTest(width=width):
                result = render(
                    "IT WORKS ON MY MACHINE",
                    self.font,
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

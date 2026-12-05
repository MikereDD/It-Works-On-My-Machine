"""Acceptance tests for printable ASCII punctuation."""

import string
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from textengine import discover_fonts, load_font, render


class PunctuationTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.fonts = {
            name: load_font(path)
            for name, path in discover_fonts(
                ROOT / "fonts"
            ).items()
        }

    def check_coverage(self, name):
        font = self.fonts[name]
        missing = set(string.punctuation) - font.keys()

        self.assertFalse(
            missing,
            f"{name} missing: {''.join(sorted(missing))}",
        )

    def test_block_punctuation_coverage(self):
        self.check_coverage("block")

    def test_classic_punctuation_coverage(self):
        self.check_coverage("classic")

    def test_compact_punctuation_coverage(self):
        self.check_coverage("compact")

    def test_punctuation_does_not_use_fallback(self):
        for name, font in self.fonts.items():
            for character in string.punctuation:
                if character == "?":
                    continue

                with self.subTest(font=name, glyph=character):
                    self.assertNotEqual(
                        font.glyph(character),
                        font["?"],
                    )

    def test_punctuation_is_visible(self):
        for name, font in self.fonts.items():
            for character in string.punctuation:
                with self.subTest(font=name, glyph=character):
                    result = render(character, font, width=80)
                    self.assertTrue(result.strip())

    def test_filename_rendering(self):
        for name, font in self.fonts.items():
            with self.subTest(font=name):
                self.assertNotEqual(
                    render("FILE-NAME.TXT", font),
                    render("FILE?NAME?TXT", font),
                )

    def test_system_message_rendering(self):
        for name, font in self.fonts.items():
            with self.subTest(font=name):
                self.assertNotEqual(
                    render("[OK]: 100%", font),
                    render("?OK?? 100?", font),
                )

    def test_punctuation_width_constraints(self):
        for name, font in self.fonts.items():
            with self.subTest(font=name):
                result = render(
                    string.punctuation,
                    font,
                    width=40,
                )

                self.assertTrue(
                    all(
                        len(row) <= 40
                        for row in result.splitlines()
                    )
                )


if __name__ == "__main__":
    unittest.main()

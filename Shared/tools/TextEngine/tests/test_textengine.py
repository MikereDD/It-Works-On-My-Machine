"""Regression tests for the TextEngine core."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from textengine import load_font, render, render_line


class TextEngineTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.font = load_font(ROOT / "fonts" / "block.txt")

    def test_font_coverage(self):
        for char in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789? ":
            self.assertIn(char, self.font)

    def test_glyph_dimensions(self):
        for glyph in self.font.values():
            self.assertEqual(len(glyph), 5)
            self.assertTrue(all(len(row) == 5 for row in glyph))

    def test_single_character(self):
        self.assertEqual(
            render_line("F", self.font),
            ["#####", "#", "####", "#", "#"],
        )

    def test_lowercase(self):
        self.assertEqual(
            render("hello", self.font),
            render("HELLO", self.font),
        )

    def test_unknown_character(self):
        self.assertEqual(
            render("\u2603", self.font),
            render("?", self.font),
        )

    def test_empty_input(self):
        self.assertEqual(render("", self.font), "")

    def test_solid_blocks(self):
        result = render("A", self.font, ink="\u2588")
        self.assertIn("\u2588", result)
        self.assertNotIn("#", result)

    def test_center_alignment(self):
        result = render("T", self.font, width=15, align="center")
        self.assertEqual(result.splitlines()[0], "     #####")

    def test_right_alignment(self):
        result = render("T", self.font, width=15, align="right")
        self.assertEqual(result.splitlines()[0], "          #####")

    def test_width_constraint(self):
        result = render(
            "IT WORKS ON MY MACHINE",
            self.font,
            width=30,
        )
        self.assertTrue(
            all(len(row) <= 30 for row in result.splitlines())
        )

    def test_multiline(self):
        expected = (
            render("A", self.font)
            + "\n\n"
            + render("B", self.font)
        )
        self.assertEqual(render("A\nB", self.font), expected)

    def test_invalid_width(self):
        with self.assertRaises(ValueError):
            render("HELLO", self.font, width=4)

    def test_invalid_alignment(self):
        with self.assertRaises(ValueError):
            render("HELLO", self.font, align="invalid")

    def test_invalid_ink(self):
        with self.assertRaises(ValueError):
            render("HELLO", self.font, ink="XX")

    def test_file_input(self):
        with tempfile.TemporaryDirectory() as directory:
            message = Path(directory) / "message.txt"
            message.write_text("ARAKIEL\n", encoding="utf-8")

            result = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "textengine.py"),
                    "--file", str(message),
                    "--width", "80",
                ],
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=True,
            )

            self.assertEqual(
                result.stdout,
                render("ARAKIEL", self.font) + "\n",
            )

    def test_missing_file(self):
        with tempfile.TemporaryDirectory() as directory:
            message = Path(directory) / "missing.txt"

            result = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "textengine.py"),
                    "--file", str(message),
                ],
                capture_output=True,
            )

            self.assertEqual(result.returncode, 1)


if __name__ == "__main__":
    unittest.main()

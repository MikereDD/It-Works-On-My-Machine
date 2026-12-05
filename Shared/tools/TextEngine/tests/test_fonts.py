"""Acceptance tests for extensible TextEngine fonts."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from textengine import load_font, render, render_line


class ExtensibleFontTests(unittest.TestCase):

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)

        self.path = Path(self.directory.name) / "fixture.json"

        self.definition = {
            "name": "fixture",
            "format": "literal",
            "height": 3,
            "spacing": 1,
            "glyphs": {
                "A": [" A ", "A A", "AAA"],
                "I": ["I", "I", "I"],
                "?": ["???", "  ?", " ? "],
                " ": ["  ", "  ", "  "]
            }
        }

    def write_font(self):
        self.path.write_text(
            json.dumps(self.definition),
            encoding="utf-8",
        )
        return load_font(self.path)

    def test_literal_font_loading(self):
        font = self.write_font()
        self.assertIn("A", font)
        self.assertIn("I", font)

    def test_variable_font_height(self):
        font = self.write_font()
        self.assertEqual(len(render_line("A", font)), 3)

    def test_variable_glyph_width(self):
        font = self.write_font()
        self.assertEqual(
            render_line("AI", font),
            [" A  I", "A A I", "AAA I"],
        )

    def test_literal_glyph_preserved(self):
        font = self.write_font()
        self.assertEqual(
            render_line("A", font),
            [" A", "A A", "AAA"],
        )

    def test_font_aware_width(self):
        font = self.write_font()
        self.assertEqual(
            render("AI", font, width=5),
            " A  I\nA A I\nAAA I",
        )

    def test_narrow_literal_glyph(self):
        font = self.write_font()
        self.assertEqual(
            render("I", font, width=1),
            "I\nI\nI",
        )

    def test_literal_ink_preserved(self):
        font = self.write_font()
        self.assertEqual(
            render_line("A", font, ink="*"),
            render_line("A", font, ink="#"),
        )

    def test_font_aware_center_alignment(self):
        font = self.write_font()
        self.assertEqual(
            render("I", font, width=9, align="center"),
            "    I\n    I\n    I",
        )

    def test_literal_fallback(self):
        font = self.write_font()
        self.assertEqual(
            render_line("\u2603", font),
            render_line("?", font),
        )

    def test_invalid_height_rejected(self):
        self.definition["height"] = 4
        with self.assertRaises(ValueError):
            self.write_font()

    def test_missing_fallback_rejected(self):
        del self.definition["glyphs"]["?"]
        with self.assertRaises(ValueError):
            self.write_font()

    def test_invalid_spacing_rejected(self):
        self.definition["spacing"] = -1
        with self.assertRaises(ValueError):
            self.write_font()


if __name__ == "__main__":
    unittest.main()

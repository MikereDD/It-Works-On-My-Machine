"""Acceptance tests for the shipped TextEngine fonts."""

import string
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from textengine import discover_fonts, load_font, render


class FontCollectionTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.paths = discover_fonts(ROOT / "fonts")
        cls.fonts = {
            name: load_font(path)
            for name, path in cls.paths.items()
        }

    def test_required_fonts(self):
        self.assertTrue(
            {"block", "classic", "compact"} <= self.fonts.keys()
        )

    def test_font_heights(self):
        self.assertEqual(self.fonts["block"].height, 5)
        self.assertEqual(self.fonts["classic"].height, 5)
        self.assertEqual(self.fonts["compact"].height, 3)

    def test_glyph_counts(self):
        self.assertGreaterEqual(len(self.fonts["block"]), 38)
        self.assertGreaterEqual(len(self.fonts["classic"]), 42)
        self.assertGreaterEqual(len(self.fonts["compact"]), 44)

    def test_alphanumeric_coverage(self):
        required = set(
            string.ascii_uppercase + string.digits + "? "
        )

        for name, font in self.fonts.items():
            with self.subTest(font=name):
                self.assertTrue(required <= font.keys())

    def test_every_glyph_renders(self):
        for name, font in self.fonts.items():
            for character in font:
                if character == " ":
                    continue

                with self.subTest(font=name, glyph=character):
                    result = render(character, font, width=80)

                    self.assertTrue(result.strip())
                    self.assertEqual(
                        len(result.split("\n")),
                        font.height,
                    )

    def test_lowercase_compatibility(self):
        for name, font in self.fonts.items():
            with self.subTest(font=name):
                self.assertEqual(
                    render("arakiel", font),
                    render("ARAKIEL", font),
                )

    def test_width_constraints(self):
        for name, font in self.fonts.items():
            minimum = max(
                font.glyph_width(char) for char in font
            )

            for width in range(minimum, 81):
                with self.subTest(font=name, width=width):
                    result = render(
                        "IT WORKS ON MY MACHINE",
                        font,
                        width=width,
                    )

                    self.assertTrue(
                        all(
                            len(row) <= width
                            for row in result.splitlines()
                        )
                    )

    def test_alignment_constraints(self):
        for name, font in self.fonts.items():
            for alignment in ("left", "center", "right"):
                with self.subTest(font=name, align=alignment):
                    result = render(
                        "HELLO",
                        font,
                        width=80,
                        align=alignment,
                    )

                    self.assertTrue(
                        all(
                            len(row) <= 80
                            for row in result.splitlines()
                        )
                    )

    def test_distinct_font_styles(self):
        outputs = {
            render("HELLO", font, width=80)
            for font in self.fonts.values()
        }

        self.assertEqual(len(outputs), len(self.fonts))

    def test_cli_font_discovery(self):
        result = subprocess.run(
            [
                sys.executable,
                "-X", "utf8",
                str(ROOT / "textengine.py"),
                "--list-fonts",
            ],
            capture_output=True,
            encoding="utf-8",
            check=True,
        )

        self.assertEqual(
            result.stdout.splitlines(),
            sorted(self.fonts),
        )

    def test_cli_direct_text(self):
        for name, font in self.fonts.items():
            with self.subTest(font=name):
                result = subprocess.run(
                    [
                        sys.executable,
                        "-X", "utf8",
                        str(ROOT / "textengine.py"),
                        "--font", name,
                        "--text", "NETZACH",
                        "--width", "80",
                    ],
                    capture_output=True,
                    encoding="utf-8",
                    check=True,
                )

                self.assertEqual(
                    result.stdout.rstrip("\n"),
                    render("NETZACH", font, width=80),
                )

    def test_cli_plain_text_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "message.txt"
            path.write_text("ARAKIEL", encoding="utf-8")

            for name, font in self.fonts.items():
                with self.subTest(font=name):
                    result = subprocess.run(
                        [
                            sys.executable,
                            "-X", "utf8",
                            str(ROOT / "textengine.py"),
                            "--font", name,
                            "--file", str(path),
                            "--width", "80",
                        ],
                        capture_output=True,
                        encoding="utf-8",
                        check=True,
                    )

                    self.assertEqual(
                        result.stdout.rstrip("\n"),
                        render("ARAKIEL", font, width=80),
                    )


if __name__ == "__main__":
    unittest.main()

"""CLI acceptance tests for decorative borders."""

import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from presentation import frame
from textengine import discover_fonts, load_font, render


class BorderCliTests(unittest.TestCase):

    def cli(self, *args):
        return subprocess.run(
            [
                sys.executable,
                "-X", "utf8",
                str(ROOT / "textengine.py"),
                *args,
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=10,
        )

    def expected(
        self,
        text,
        font_name="block",
        width=80,
        align="left",
    ):
        font = load_font(
            discover_fonts()[font_name]
        )

        return render(
            text,
            font,
            width=width,
            align=align,
        )

    def test_default_output_unchanged(self):
        result = self.cli(
            "--text", "HELLO",
            "--width", "80",
        )

        self.assertEqual(result.returncode, 0)
        self.assertEqual(
            result.stdout,
            self.expected("HELLO") + "\n",
        )

    def test_explicit_none(self):
        result = self.cli(
            "--text", "HELLO",
            "--width", "80",
            "--border", "none",
        )

        self.assertEqual(result.returncode, 0)
        self.assertEqual(
            result.stdout,
            self.expected("HELLO") + "\n",
        )

    def test_all_border_styles(self):
        for border in (
            "ascii", "single", "double", "rounded"
        ):
            with self.subTest(border=border):
                result = self.cli(
                    "--text", "HELLO",
                    "--font", "compact",
                    "--width", "80",
                    "--border", border,
                )

                expected = frame(
                    self.expected(
                        "HELLO",
                        font_name="compact",
                        width=74,
                    ),
                    border=border,
                )

                self.assertEqual(
                    result.returncode, 0,
                    result.stderr,
                )
                self.assertEqual(
                    result.stdout,
                    expected + "\n",
                )

    def test_custom_padding(self):
        for padding in (0, 1, 4):
            with self.subTest(padding=padding):
                result = self.cli(
                    "--text", "HELLO",
                    "--width", "80",
                    "--border", "ascii",
                    "--padding", str(padding),
                )

                expected = frame(
                    self.expected(
                        "HELLO",
                        width=80 - 2 * padding - 2,
                    ),
                    border="ascii",
                    padding=padding,
                )

                self.assertEqual(result.returncode, 0)
                self.assertEqual(
                    result.stdout,
                    expected + "\n",
                )

    def test_total_width_constraint(self):
        for font_name in (
            "block", "classic", "compact"
        ):
            with self.subTest(font=font_name):
                result = self.cli(
                    "--text", "TYPEZERO TEXTENGINE",
                    "--font", font_name,
                    "--width", "30",
                    "--border", "ascii",
                    "--padding", "2",
                )

                self.assertEqual(
                    result.returncode, 0,
                    result.stderr,
                )

                self.assertTrue(
                    all(
                        len(row) <= 30
                        for row in result.stdout.splitlines()
                    )
                )

    def test_alignment_inside_border(self):
        for align in ("left", "center", "right"):
            with self.subTest(align=align):
                result = self.cli(
                    "--text", "HELLO",
                    "--font", "compact",
                    "--width", "60",
                    "--align", align,
                    "--border", "single",
                    "--padding", "1",
                )

                expected = frame(
                    self.expected(
                        "HELLO",
                        font_name="compact",
                        width=56,
                        align=align,
                    ),
                    border="single",
                    padding=1,
                    width=56 if align != "left" else None,
                )

                self.assertEqual(result.returncode, 0)
                self.assertEqual(
                    result.stdout,
                    expected + "\n",
                )

    def test_redirected_output(self):
        result = self.cli(
            "--text", "HELLO",
            "--font", "compact",
            "--width", "80",
            "--border", "double",
            "--effect", "typewriter",
            "--delay", "60",
            "--color", "red",
        )

        self.assertEqual(result.returncode, 0)
        self.assertNotIn("\x1b", result.stdout)

        expected = frame(
            self.expected(
                "HELLO",
                font_name="compact",
                width=74,
            ),
            border="double",
        )

        self.assertEqual(
            result.stdout,
            expected + "\n",
        )

    def test_invalid_border_rejected(self):
        result = self.cli(
            "--text", "HELLO",
            "--border", "invalid",
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("invalid choice", result.stderr)

    def test_invalid_padding_rejected(self):
        result = self.cli(
            "--text", "HELLO",
            "--border", "ascii",
            "--padding", "-1",
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("padding", result.stderr.lower())
        self.assertEqual(result.stdout, "")

    def test_insufficient_interior_width(self):
        result = self.cli(
            "--text", "HELLO",
            "--width", "6",
            "--border", "ascii",
            "--padding", "2",
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("width", result.stderr.lower())
        self.assertEqual(result.stdout, "")

    def test_empty_input(self):
        result = self.cli(
            "--text", "",
            "--border", "double",
        )

        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "\n")

    def test_help_documents_borders(self):
        result = self.cli("--help")

        self.assertEqual(result.returncode, 0)
        self.assertIn("--border", result.stdout)
        self.assertIn("--padding", result.stdout)
        self.assertIn("rounded", result.stdout)


if __name__ == "__main__":
    unittest.main()

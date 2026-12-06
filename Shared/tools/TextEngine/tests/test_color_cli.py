"""CLI acceptance tests for ANSI color integration."""

import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from textengine import load_font, main, render


COLORS = (
    "none",
    "red",
    "green",
    "yellow",
    "blue",
    "magenta",
    "cyan",
    "white",
)


class ColorCliTests(unittest.TestCase):

    def cli(self, *arguments):
        return subprocess.run(
            [
                sys.executable,
                "-X", "utf8",
                str(ROOT / "textengine.py"),
                *arguments,
            ],
            capture_output=True,
            encoding="utf-8",
            timeout=10,
        )

    def expected(self, text, font_name="classic"):
        font_path = (
            ROOT / "fonts" /
            ("block.txt" if font_name == "block" else f"{font_name}.json")
        )
        font = load_font(font_path)
        return render(text, font, width=80) + "\n"

    def test_default_color_is_plain(self):
        result = self.cli("--text", "HELLO")

        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, self.expected("HELLO", "block"))
        self.assertNotIn("\x1b", result.stdout)

    def test_all_standard_colors_are_accepted(self):
        for color in COLORS:
            with self.subTest(color=color):
                result = self.cli(
                    "--text", "HELLO",
                    "--font", "classic",
                    "--width", "80",
                    "--color", color,
                )

                self.assertEqual(result.returncode, 0)
                self.assertEqual(
                    result.stdout,
                    self.expected("HELLO"),
                )

                # Subprocess output is redirected, so ANSI
                # colors must remain disabled.
                self.assertNotIn("\x1b", result.stdout)

    def test_invalid_color_is_rejected(self):
        result = self.cli(
            "--text", "HELLO",
            "--color", "invalid",
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertIn("invalid", result.stderr)

    def test_help_documents_color(self):
        result = self.cli("--help")

        self.assertEqual(result.returncode, 0)
        self.assertIn("--color", result.stdout)

        for color in COLORS:
            self.assertIn(color, result.stdout)

    def test_cli_delegates_color_to_presenter(self):
        with patch("textengine.present") as presenter:
            result = main([
                "--text", "HELLO",
                "--font", "classic",
                "--width", "80",
                "--effect", "rows",
                "--delay", "0.25",
                "--color", "cyan",
            ])

            self.assertEqual(result, 0)

            presenter.assert_called_once_with(
                self.expected("HELLO").removesuffix("\n"),
                effect="rows",
                delay=0.25,
                color="cyan",
            )

    def test_default_color_delegates_as_none(self):
        with patch("textengine.present") as presenter:
            result = main([
                "--text", "HELLO",
                "--font", "classic",
                "--width", "80",
            ])

            self.assertEqual(result, 0)

            presenter.assert_called_once_with(
                self.expected("HELLO").removesuffix("\n"),
                effect="static",
                delay=0.05,
                color="none",
            )


if __name__ == "__main__":
    unittest.main()

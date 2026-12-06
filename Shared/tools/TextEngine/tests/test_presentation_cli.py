"""CLI acceptance tests for TextEngine presentation."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from textengine import load_font, main, render


class PresentationCliTests(unittest.TestCase):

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

    def expected(self, text, font="classic"):
        definition = load_font(
            ROOT / "fonts" / f"{font}.json"
        )

        return render(
            text,
            definition,
            width=80,
        ) + "\n"

    def test_default_static_output(self):
        result = self.cli(
            "--text", "HELLO",
            "--font", "classic",
            "--width", "80",
        )

        self.assertEqual(result.returncode, 0)
        self.assertEqual(
            result.stdout,
            self.expected("HELLO"),
        )

    def test_explicit_static_effect(self):
        result = self.cli(
            "--text", "HELLO",
            "--font", "classic",
            "--width", "80",
            "--effect", "static",
        )

        self.assertEqual(result.returncode, 0)
        self.assertEqual(
            result.stdout,
            self.expected("HELLO"),
        )

    def test_redirected_row_effect(self):
        result = self.cli(
            "--text", "HELLO",
            "--font", "classic",
            "--width", "80",
            "--effect", "rows",
            "--delay", "60",
        )

        self.assertEqual(result.returncode, 0)
        self.assertEqual(
            result.stdout,
            self.expected("HELLO"),
        )

    def test_redirected_typewriter_effect(self):
        result = self.cli(
            "--text", "HELLO",
            "--font", "classic",
            "--width", "80",
            "--effect", "typewriter",
            "--delay", "60",
        )

        self.assertEqual(result.returncode, 0)
        self.assertEqual(
            result.stdout,
            self.expected("HELLO"),
        )

    def test_zero_delay(self):
        result = self.cli(
            "--text", "HELLO",
            "--font", "classic",
            "--width", "80",
            "--effect", "rows",
            "--delay", "0",
        )

        self.assertEqual(result.returncode, 0)
        self.assertEqual(
            result.stdout,
            self.expected("HELLO"),
        )

    def test_invalid_effect(self):
        result = self.cli(
            "--text", "HELLO",
            "--effect", "invalid",
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")

    def test_invalid_delay(self):
        for delay in ("-1", "inf", "nan", "invalid"):
            with self.subTest(delay=delay):
                result = self.cli(
                    "--text", "HELLO",
                    "--effect", "rows",
                    "--delay", delay,
                )

                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")

    def test_file_input_with_effect(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "message.txt"
            path.write_text("ARAKIEL", encoding="utf-8")

            result = self.cli(
                "--file", str(path),
                "--font", "compact",
                "--width", "80",
                "--effect", "rows",
                "--delay", "0",
            )

            self.assertEqual(result.returncode, 0)
            self.assertEqual(
                result.stdout,
                self.expected("ARAKIEL", "compact"),
            )

    def test_help_documents_presentation(self):
        result = self.cli("--help")

        self.assertEqual(result.returncode, 0)
        self.assertIn("--effect", result.stdout)
        self.assertIn("--delay", result.stdout)

    def test_font_discovery_unchanged(self):
        result = self.cli("--list-fonts")

        self.assertEqual(result.returncode, 0)
        self.assertEqual(
            result.stdout.splitlines(),
            ["block", "classic", "compact"],
        )

    def test_no_escape_sequences(self):
        result = self.cli(
            "--text", "HELLO",
            "--effect", "rows",
            "--delay", "0",
        )

        self.assertEqual(result.returncode, 0)
        self.assertNotIn("\x1b", result.stdout)

    def test_cli_delegates_to_presentation(self):
        with patch("textengine.present") as presenter:
            result = main([
                "--text", "HELLO",
                "--font", "classic",
                "--width", "80",
                "--effect", "rows",
                "--delay", "0.25",
            ])

            self.assertEqual(result, 0)

            presenter.assert_called_once_with(
                self.expected("HELLO").removesuffix("\n"),
                effect="rows",
                delay=0.25,
                color="none",
            )


if __name__ == "__main__":
    unittest.main()

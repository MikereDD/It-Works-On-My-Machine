"""CLI acceptance tests for timestamped status messages."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import textengine


class StatusCliTests(unittest.TestCase):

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

    def test_all_status_levels(self):
        labels = {
            "info": "[INFO]",
            "ok": "[ OK ]",
            "warn": "[WARN]",
            "fail": "[FAIL]",
            "debug": "[DBUG]",
        }

        for level, label in labels.items():
            with self.subTest(level=level):
                result = self.cli(
                    "--text", "System online",
                    "--status", level,
                )

                self.assertEqual(
                    result.returncode, 0, result.stderr
                )

                self.assertEqual(
                    result.stdout,
                    f"{label} System online\n",
                )

    def test_status_preserves_letter_case(self):
        result = self.cli(
            "--text", "Mixed Case Message",
            "--status", "info",
        )

        self.assertEqual(result.returncode, 0)
        self.assertEqual(
            result.stdout,
            "[INFO] Mixed Case Message\n",
        )

    def test_local_timestamp(self):
        result = self.cli(
            "--text", "Ready",
            "--status", "ok",
            "--timestamp",
        )

        self.assertEqual(result.returncode, 0)
        self.assertRegex(
            result.stdout,
            r"^\[\d{4}-\d{2}-\d{2} "
            r"\d{2}:\d{2}:\d{2}\] "
            r"\[ OK \] Ready\n$",
        )

    def test_utc_implies_timestamp(self):
        result = self.cli(
            "--text", "Ready",
            "--status", "info",
            "--utc",
        )

        self.assertEqual(result.returncode, 0)
        self.assertRegex(
            result.stdout,
            r"^\[\d{4}-\d{2}-\d{2} "
            r"\d{2}:\d{2}:\d{2} UTC\] "
            r"\[INFO\] Ready\n$",
        )

    def test_timestamp_disabled_by_default(self):
        result = self.cli(
            "--text", "Ready",
            "--status", "info",
        )

        self.assertEqual(result.returncode, 0)
        self.assertEqual(
            result.stdout,
            "[INFO] Ready\n",
        )

    def test_multiline_status(self):
        result = self.cli(
            "--text", "First\n\nSecond",
            "--status", "warn",
        )

        self.assertEqual(result.returncode, 0)
        self.assertEqual(
            result.stdout,
            "[WARN] First\n[WARN]\n[WARN] Second\n",
        )

    def test_file_input(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "message.txt"

            path.write_text(
                "System ready",
                encoding="utf-8",
            )

            result = self.cli(
                "--file", str(path),
                "--status", "ok",
            )

        self.assertEqual(result.returncode, 0)
        self.assertEqual(
            result.stdout,
            "[ OK ] System ready\n",
        )

    def test_unicode_status(self):
        result = self.cli(
            "--text", "Typezer\u2205 ready",
            "--status", "info",
        )

        self.assertEqual(result.returncode, 0)
        self.assertEqual(
            result.stdout,
            "[INFO] Typezer\u2205 ready\n",
        )

    def test_automatic_status_color(self):
        expected = {
            "info": "cyan",
            "ok": "green",
            "warn": "yellow",
            "fail": "red",
            "debug": "magenta",
        }

        for level, color in expected.items():
            with self.subTest(level=level):
                with patch("textengine.present") as presenter:
                    result = textengine.main([
                        "--text", "Ready",
                        "--status", level,
                    ])

                    self.assertEqual(result, 0)
                    self.assertEqual(
                        presenter.call_args.kwargs["color"],
                        color,
                    )

    def test_explicit_color_override(self):
        with patch("textengine.present") as presenter:
            result = textengine.main([
                "--text", "Ready",
                "--status", "fail",
                "--color", "white",
            ])

            self.assertEqual(result, 0)
            self.assertEqual(
                presenter.call_args.kwargs["color"],
                "white",
            )

    def test_explicit_no_color(self):
        with patch("textengine.present") as presenter:
            result = textengine.main([
                "--text", "Ready",
                "--status", "ok",
                "--color", "none",
            ])

            self.assertEqual(result, 0)
            self.assertEqual(
                presenter.call_args.kwargs["color"],
                "none",
            )

    def test_redirected_output_is_plain(self):
        result = self.cli(
            "--text", "Ready",
            "--status", "ok",
            "--effect", "typewriter",
            "--delay", "60",
        )

        self.assertEqual(result.returncode, 0)
        self.assertEqual(
            result.stdout,
            "[ OK ] Ready\n",
        )
        self.assertNotIn("\x1b", result.stdout)

    def test_invalid_status_rejected(self):
        result = self.cli(
            "--text", "Ready",
            "--status", "invalid",
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("invalid choice", result.stderr)

    def test_timestamp_requires_status(self):
        result = self.cli(
            "--text", "Ready",
            "--timestamp",
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("status", result.stderr.lower())
        self.assertEqual(result.stdout, "")

    def test_utc_requires_status(self):
        result = self.cli(
            "--text", "Ready",
            "--utc",
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("status", result.stderr.lower())
        self.assertEqual(result.stdout, "")

    def test_status_bypasses_typography(self):
        with patch("textengine.render") as renderer:
            with patch("textengine.present") as presenter:
                result = textengine.main([
                    "--text", "Ready",
                    "--status", "ok",
                ])

                self.assertEqual(result, 0)
                renderer.assert_not_called()
                self.assertEqual(
                    presenter.call_args.args[0],
                    "[ OK ] Ready",
                )

    def test_help_documents_status(self):
        result = self.cli("--help")

        self.assertEqual(result.returncode, 0)
        self.assertIn("--status", result.stdout)
        self.assertIn("--timestamp", result.stdout)
        self.assertIn("--utc", result.stdout)

    def test_status_rejects_decorative_border(self):
        result = self.cli(
            "--text", "Ready",
            "--status", "ok",
            "--border", "double",
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("border", result.stderr.lower())
        self.assertEqual(result.stdout, "")


if __name__ == "__main__":
    unittest.main()

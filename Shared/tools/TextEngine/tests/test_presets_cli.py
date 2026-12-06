"""CLI acceptance tests for TextEngine presentation presets."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import textengine

from presets import list_presets, get_preset


class PresetCliTests(unittest.TestCase):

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

    def assert_success(self, result):
        self.assertEqual(
            result.returncode, 0, result.stderr
        )

    def test_list_presets(self):
        result = self.cli("--list-presets")

        self.assert_success(result)

        self.assertEqual(
            result.stdout.splitlines(),
            list(list_presets()),
        )

    def test_help_documents_presets(self):
        result = self.cli("--help")

        self.assert_success(result)
        self.assertIn("--preset", result.stdout)
        self.assertIn("--list-presets", result.stdout)

    def test_plain_preserves_default_output(self):
        default = self.cli(
            "--text", "READY",
            "--width", "80",
        )

        preset = self.cli(
            "--text", "READY",
            "--width", "80",
            "--preset", "plain",
        )

        self.assert_success(default)
        self.assert_success(preset)
        self.assertEqual(preset.stdout, default.stdout)

    def test_all_presets_match_explicit_configuration(self):
        for name in list_presets():
            with self.subTest(preset=name):
                config = get_preset(name)

                arguments = []

                for key, value in config.items():
                    arguments.extend(
                        ["--" + key, str(value)]
                    )

                explicit = self.cli(
                    "--text", "READY",
                    "--width", "80",
                    *arguments,
                )

                preset = self.cli(
                    "--text", "READY",
                    "--width", "80",
                    "--preset", name,
                )

                self.assert_success(explicit)
                self.assert_success(preset)

                self.assertEqual(
                    preset.stdout,
                    explicit.stdout,
                )

    def test_invalid_preset_rejected(self):
        result = self.cli(
            "--text", "READY",
            "--preset", "nonexistent",
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("preset", result.stderr.lower())
        self.assertEqual(result.stdout, "")

    def test_explicit_font_override(self):
        preset = self.cli(
            "--text", "READY",
            "--preset", "banner",
            "--font", "block",
            "--width", "80",
        )

        explicit = self.cli(
            "--text", "READY",
            "--font", "block",
            "--border", "double",
            "--align", "center",
            "--width", "80",
            "--color", "cyan",
            "--effect", "rows",
            "--delay", "0.1",
        )

        self.assert_success(preset)
        self.assert_success(explicit)

        self.assertEqual(
            preset.stdout, explicit.stdout
        )

    def test_explicit_border_override(self):
        result = self.cli(
            "--text", "READY",
            "--preset", "banner",
            "--border", "rounded",
            "--width", "80",
        )

        self.assert_success(result)

        self.assertTrue(
            result.stdout.startswith("\u256d")
        )

    def test_explicit_none_border(self):
        result = self.cli(
            "--text", "READY",
            "--preset", "banner",
            "--border", "none",
            "--width", "80",
        )

        self.assert_success(result)

        self.assertFalse(
            result.stdout.startswith("\u2554")
        )

    def test_explicit_color_override(self):
        with patch("textengine.present") as presenter:
            result = textengine.main([
                "--text", "READY",
                "--preset", "banner",
                "--color", "red",
            ])

            self.assertEqual(result, 0)

            self.assertEqual(
                presenter.call_args.kwargs["color"],
                "red",
            )

    def test_explicit_none_color(self):
        with patch("textengine.present") as presenter:
            result = textengine.main([
                "--text", "READY",
                "--preset", "banner",
                "--color", "none",
            ])

            self.assertEqual(result, 0)

            self.assertEqual(
                presenter.call_args.kwargs["color"],
                "none",
            )

    def test_preset_effect_and_delay(self):
        with patch("textengine.present") as presenter:
            result = textengine.main([
                "--text", "READY",
                "--preset", "dramatic",
            ])

            self.assertEqual(result, 0)

            self.assertEqual(
                presenter.call_args.kwargs["effect"],
                "typewriter",
            )

            self.assertEqual(
                presenter.call_args.kwargs["delay"],
                0.025,
            )

    def test_explicit_static_override(self):
        with patch("textengine.present") as presenter:
            result = textengine.main([
                "--text", "READY",
                "--preset", "dramatic",
                "--effect", "static",
            ])

            self.assertEqual(result, 0)

            self.assertEqual(
                presenter.call_args.kwargs["effect"],
                "static",
            )

    def test_explicit_zero_delay(self):
        with patch("textengine.present") as presenter:
            result = textengine.main([
                "--text", "READY",
                "--preset", "dramatic",
                "--delay", "0",
            ])

            self.assertEqual(result, 0)

            self.assertEqual(
                presenter.call_args.kwargs["delay"],
                0,
            )

    def test_explicit_zero_padding(self):
        result = self.cli(
            "--text", "READY",
            "--preset", "banner",
            "--padding", "0",
            "--width", "80",
        )

        explicit = self.cli(
            "--text", "READY",
            "--font", "compact",
            "--border", "double",
            "--align", "center",
            "--padding", "0",
            "--width", "80",
        )

        self.assert_success(result)
        self.assert_success(explicit)

        self.assertEqual(
            result.stdout, explicit.stdout
        )

    def test_explicit_alignment_override(self):
        result = self.cli(
            "--text", "READY",
            "--preset", "banner",
            "--align", "left",
            "--width", "80",
        )

        self.assert_success(result)

        self.assertLess(
            len(result.stdout.splitlines()[0]),
            80,
        )

    def test_explicit_ink_override(self):
        result = self.cli(
            "--text", "READY",
            "--preset", "plain",
            "--ink", "\u2588",
        )

        self.assert_success(result)
        self.assertIn("\u2588", result.stdout)
        self.assertNotIn("#", result.stdout)

    def test_override_order_independent(self):
        first = self.cli(
            "--text", "READY",
            "--preset", "banner",
            "--border", "rounded",
            "--width", "80",
        )

        second = self.cli(
            "--text", "READY",
            "--border", "rounded",
            "--width", "80",
            "--preset", "banner",
        )

        self.assert_success(first)
        self.assert_success(second)

        self.assertEqual(
            first.stdout, second.stdout
        )

    def test_explicit_width_preserved(self):
        result = self.cli(
            "--text", "READY",
            "--preset", "banner",
            "--width", "72",
        )

        self.assert_success(result)

        for line in result.stdout.splitlines():
            self.assertEqual(len(line), 72)

    def test_dynamic_terminal_width(self):
        with patch(
            "textengine.shutil.get_terminal_size"
        ) as terminal:
            terminal.return_value = (96, 24)

            # Preserve the named columns interface.
            import os
            terminal.return_value = os.terminal_size(
                (96, 24)
            )

            with patch("textengine.present") as presenter:
                result = textengine.main([
                    "--text", "READY",
                    "--preset", "banner",
                ])

                self.assertEqual(result, 0)

                for line in (
                    presenter.call_args.args[0].splitlines()
                ):
                    self.assertEqual(len(line), 96)

    def test_file_input_with_preset(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "message.txt"

            path.write_text(
                "READY",
                encoding="utf-8",
            )

            result = self.cli(
                "--file", str(path),
                "--preset", "banner",
                "--width", "80",
            )

        direct = self.cli(
            "--text", "READY",
            "--preset", "banner",
            "--width", "80",
        )

        self.assert_success(result)
        self.assert_success(direct)

        self.assertEqual(
            result.stdout, direct.stdout
        )

    def test_redirected_dramatic_output_is_plain(self):
        result = self.cli(
            "--text", "READY",
            "--preset", "dramatic",
            "--delay", "60",
            "--width", "80",
        )

        self.assert_success(result)
        self.assertNotIn("\x1b", result.stdout)
        self.assertTrue(result.stdout)

    def test_motd_is_static(self):
        with patch("textengine.present") as presenter:
            result = textengine.main([
                "--text", "WELCOME",
                "--preset", "motd",
            ])

            self.assertEqual(result, 0)

            self.assertEqual(
                presenter.call_args.kwargs["effect"],
                "static",
            )

            self.assertEqual(
                presenter.call_args.kwargs["delay"],
                0,
            )

    def test_status_rejects_typography_preset(self):
        result = self.cli(
            "--text", "READY",
            "--status", "ok",
            "--preset", "banner",
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")

        self.assertIn(
            "cannot combine",
            result.stderr.lower(),
        )

    def test_status_default_color_preserved(self):
        with patch("textengine.present") as presenter:
            result = textengine.main([
                "--text", "Ready",
                "--status", "ok",
            ])

            self.assertEqual(result, 0)

            self.assertEqual(
                presenter.call_args.kwargs["color"],
                "green",
            )

    def test_font_listing_remains_available(self):
        result = self.cli("--list-fonts")

        self.assert_success(result)
        self.assertIn("block", result.stdout)
        self.assertIn("classic", result.stdout)
        self.assertIn("compact", result.stdout)

    def test_invalid_padding_override_rejected(self):
        result = self.cli(
            "--text", "READY",
            "--preset", "banner",
            "--padding", "-1",
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("padding", result.stderr.lower())

    def test_invalid_delay_override_rejected(self):
        result = self.cli(
            "--text", "READY",
            "--preset", "banner",
            "--delay", "nan",
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("delay", result.stderr.lower())

    def test_insufficient_width_rejected(self):
        result = self.cli(
            "--text", "READY",
            "--preset", "banner",
            "--width", "4",
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("width", result.stderr.lower())

    def test_missing_source_rejected(self):
        result = self.cli(
            "--preset", "banner",
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn(
            "specify --text or --file",
            result.stderr.lower(),
        )


if __name__ == "__main__":
    unittest.main()

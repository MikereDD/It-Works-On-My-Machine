"""Acceptance tests for theme-aware TextEngine CLI integration."""

import contextlib
import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import textengine

from presentation import present
from test_theme_parser import fixture
from theme import parse_theme


PRESET_ROLES = {
    "plain": "none",
    "banner": "accent",
    "classic": "none",
    "success": "success",
    "warning": "warning",
    "error": "error",
    "dramatic": "secondary",
    "motd": "accent",
}

STATUS_ROLES = {
    "info": "info",
    "ok": "success",
    "warn": "warning",
    "fail": "error",
    "debug": "secondary",
}

LEGACY_PRESETS = {
    "plain": "none",
    "banner": "cyan",
    "classic": "none",
    "success": "green",
    "warning": "yellow",
    "error": "red",
    "dramatic": "magenta",
    "motd": "cyan",
}

LEGACY_STATUS = {
    "info": "cyan",
    "ok": "green",
    "warn": "yellow",
    "fail": "red",
    "debug": "magenta",
}


class Terminal(io.StringIO):

    def isatty(self):
        return True


class ThemeCliTests(unittest.TestCase):

    def setUp(self):
        self.palette = parse_theme(fixture())

    def invoke(self, *args, palette=None):
        output = io.StringIO()
        errors = io.StringIO()

        with (
            patch(
                "textengine.resolve_theme",
                return_value=palette,
                create=True,
            ) as resolver,
            patch("textengine.present") as presenter,
            contextlib.redirect_stdout(output),
            contextlib.redirect_stderr(errors),
        ):
            try:
                code = textengine.main(list(args))
            except SystemExit as error:
                code = error.code

        return (
            code,
            resolver,
            presenter,
            output.getvalue(),
            errors.getvalue(),
        )

    def assert_presentation(
        self,
        arguments,
        color,
        *,
        palette=None,
    ):
        code, resolver, presenter, output, errors = (
            self.invoke(
                *arguments,
                palette=palette,
            )
        )

        self.assertEqual(code, 0, errors)
        presenter.assert_called_once()

        self.assertEqual(
            presenter.call_args.kwargs["color"],
            color,
        )

        self.assertEqual(
            presenter.call_args.kwargs.get("palette"),
            palette,
        )

        return resolver, presenter

    def test_help_documents_theme(self):
        code, _, _, output, errors = self.invoke("--help")

        self.assertEqual(code, 0, errors)
        self.assertIn("--theme", output)
        self.assertIn("--theme-info", output)

    def test_default_does_not_discover_theme(self):
        resolver, _ = self.assert_presentation(
            ["--text", "READY"],
            "none",
        )

        resolver.assert_not_called()

    def test_explicit_none_does_not_discover_theme(self):
        resolver, _ = self.assert_presentation(
            [
                "--text", "READY",
                "--theme", "none",
                "--preset", "banner",
            ],
            "cyan",
        )

        resolver.assert_not_called()

    def test_automatic_theme_resolution(self):
        resolver, _ = self.assert_presentation(
            [
                "--text", "READY",
                "--theme", "auto",
                "--color", "accent",
            ],
            "accent",
            palette=self.palette,
        )

        resolver.assert_called_once_with("auto")

    def test_explicit_theme_resolution(self):
        resolver, _ = self.assert_presentation(
            [
                "--text", "READY",
                "--theme", "nord",
                "--color", "accent",
            ],
            "accent",
            palette=self.palette,
        )

        resolver.assert_called_once_with("nord")

    def test_all_theme_aware_presets(self):
        for preset, color in PRESET_ROLES.items():
            with self.subTest(preset=preset):
                self.assert_presentation(
                    [
                        "--text", "READY",
                        "--preset", preset,
                        "--theme", "auto",
                    ],
                    color,
                    palette=self.palette,
                )

    def test_all_legacy_presets_unchanged(self):
        for preset, color in LEGACY_PRESETS.items():
            with self.subTest(preset=preset):
                resolver, _ = self.assert_presentation(
                    [
                        "--text", "READY",
                        "--preset", preset,
                    ],
                    color,
                )

                resolver.assert_not_called()

    def test_all_theme_aware_status_levels(self):
        for level, color in STATUS_ROLES.items():
            with self.subTest(level=level):
                self.assert_presentation(
                    [
                        "--text", "Ready",
                        "--status", level,
                        "--theme", "auto",
                    ],
                    color,
                    palette=self.palette,
                )

    def test_all_legacy_status_levels_unchanged(self):
        for level, color in LEGACY_STATUS.items():
            with self.subTest(level=level):
                self.assert_presentation(
                    [
                        "--text", "Ready",
                        "--status", level,
                    ],
                    color,
                )

    def test_automatic_fallback_for_presets(self):
        resolver, _ = self.assert_presentation(
            [
                "--text", "READY",
                "--preset", "banner",
                "--theme", "auto",
            ],
            "accent",
        )

        resolver.assert_called_once_with("auto")

    def test_automatic_fallback_for_status(self):
        self.assert_presentation(
            [
                "--text", "Ready",
                "--status", "ok",
                "--theme", "auto",
            ],
            "success",
        )

    def test_explicit_ansi_overrides_preset(self):
        self.assert_presentation(
            [
                "--text", "READY",
                "--preset", "banner",
                "--theme", "auto",
                "--color", "red",
            ],
            "red",
            palette=self.palette,
        )

    def test_explicit_semantic_overrides_preset(self):
        self.assert_presentation(
            [
                "--text", "READY",
                "--preset", "banner",
                "--theme", "auto",
                "--color", "secondary",
            ],
            "secondary",
            palette=self.palette,
        )

    def test_explicit_none_overrides_preset(self):
        self.assert_presentation(
            [
                "--text", "READY",
                "--preset", "banner",
                "--theme", "auto",
                "--color", "none",
            ],
            "none",
            palette=self.palette,
        )

    def test_explicit_ansi_overrides_status(self):
        self.assert_presentation(
            [
                "--text", "Ready",
                "--status", "ok",
                "--theme", "auto",
                "--color", "magenta",
            ],
            "magenta",
            palette=self.palette,
        )

    def test_explicit_semantic_overrides_status(self):
        self.assert_presentation(
            [
                "--text", "Ready",
                "--status", "ok",
                "--theme", "auto",
                "--color", "accent",
            ],
            "accent",
            palette=self.palette,
        )

    def test_explicit_none_overrides_status(self):
        self.assert_presentation(
            [
                "--text", "Ready",
                "--status", "ok",
                "--theme", "auto",
                "--color", "none",
            ],
            "none",
            palette=self.palette,
        )

    def test_standalone_semantic_color(self):
        resolver, _ = self.assert_presentation(
            [
                "--text", "READY",
                "--color", "accent",
            ],
            "accent",
        )

        resolver.assert_not_called()

    def test_plain_theme_remains_uncolored(self):
        self.assert_presentation(
            [
                "--text", "READY",
                "--theme", "auto",
            ],
            "none",
            palette=self.palette,
        )

    def test_unknown_explicit_theme_fails(self):
        output = io.StringIO()
        errors = io.StringIO()

        with (
            patch(
                "textengine.resolve_theme",
                side_effect=ValueError(
                    "Unable to resolve requested theme"
                ),
                create=True,
            ),
            patch("textengine.present") as presenter,
            contextlib.redirect_stdout(output),
            contextlib.redirect_stderr(errors),
        ):
            try:
                code = textengine.main([
                    "--text", "READY",
                    "--theme", "missing-theme",
                ])
            except SystemExit as error:
                code = error.code

        self.assertEqual(code, 1)
        self.assertIn(
            "Unable to resolve requested theme",
            errors.getvalue(),
        )
        self.assertEqual(output.getvalue(), "")
        presenter.assert_not_called()

    def test_theme_info_active(self):
        code, resolver, presenter, output, errors = (
            self.invoke(
                "--theme", "auto",
                "--theme-info",
                palette=self.palette,
            )
        )

        self.assertEqual(code, 0, errors)
        resolver.assert_called_once_with("auto")
        presenter.assert_not_called()

        self.assertIn("nord", output)
        self.assertIn("Nord", output)

        for role, value in self.palette.items():
            if role not in ("THEME_ID", "THEME_NAME"):
                self.assertIn(role, output)
                self.assertIn(value, output)

        self.assertNotIn("\x1b", output)

    def test_theme_info_explicit(self):
        code, resolver, presenter, output, errors = (
            self.invoke(
                "--theme", "nord",
                "--theme-info",
                palette=self.palette,
            )
        )

        self.assertEqual(code, 0, errors)
        resolver.assert_called_once_with("nord")
        presenter.assert_not_called()
        self.assertIn("Nord", output)

    def test_theme_info_defaults_to_auto(self):
        code, resolver, presenter, output, errors = (
            self.invoke(
                "--theme-info",
                palette=self.palette,
            )
        )

        self.assertEqual(code, 0, errors)
        resolver.assert_called_once_with("auto")
        presenter.assert_not_called()
        self.assertIn("Nord", output)

    def test_theme_info_standalone(self):
        code, resolver, presenter, output, errors = (
            self.invoke(
                "--theme", "none",
                "--theme-info",
            )
        )

        self.assertEqual(code, 0, errors)
        resolver.assert_not_called()
        presenter.assert_not_called()
        self.assertIn("standalone", output.lower())

    def test_theme_info_automatic_fallback(self):
        code, resolver, presenter, output, errors = (
            self.invoke(
                "--theme", "auto",
                "--theme-info",
            )
        )

        self.assertEqual(code, 0, errors)
        resolver.assert_called_once_with("auto")
        presenter.assert_not_called()
        self.assertIn("fallback", output.lower())

    def test_theme_info_rejects_text_source(self):
        code, _, presenter, _, errors = self.invoke(
            "--theme-info",
            "--text", "READY",
        )

        self.assertNotEqual(code, 0)
        self.assertIn("theme-info", errors.lower())
        presenter.assert_not_called()

    def test_theme_info_rejects_file_source(self):
        code, _, presenter, _, errors = self.invoke(
            "--theme-info",
            "--file", "unused.txt",
        )

        self.assertNotEqual(code, 0)
        self.assertIn("theme-info", errors.lower())
        presenter.assert_not_called()

    def test_theme_info_rejects_status(self):
        code, _, presenter, _, errors = self.invoke(
            "--theme-info",
            "--status", "ok",
        )

        self.assertNotEqual(code, 0)
        self.assertIn("theme-info", errors.lower())
        presenter.assert_not_called()

    def test_theme_info_rejects_preset(self):
        code, _, presenter, _, errors = self.invoke(
            "--theme-info",
            "--preset", "banner",
        )

        self.assertNotEqual(code, 0)
        self.assertIn("theme-info", errors.lower())
        presenter.assert_not_called()

    def test_theme_option_order_independent(self):
        self.assert_presentation(
            [
                "--color", "secondary",
                "--theme", "auto",
                "--preset", "banner",
                "--text", "READY",
            ],
            "secondary",
            palette=self.palette,
        )

    def test_theme_does_not_change_timestamp_behavior(self):
        _, presenter = self.assert_presentation(
            [
                "--text", "Ready",
                "--status", "ok",
                "--theme", "auto",
                "--utc",
            ],
            "success",
            palette=self.palette,
        )

        text = presenter.call_args.args[0]

        self.assertIn(" UTC]", text)
        self.assertIn("[ OK ] Ready", text)

    def test_theme_does_not_change_preset_effect(self):
        _, presenter = self.assert_presentation(
            [
                "--text", "READY",
                "--preset", "dramatic",
                "--theme", "auto",
            ],
            "secondary",
            palette=self.palette,
        )

        self.assertEqual(
            presenter.call_args.kwargs["effect"],
            "typewriter",
        )

        self.assertEqual(
            presenter.call_args.kwargs["delay"],
            0.025,
        )

    def test_real_renderer_receives_palette(self):
        stream = Terminal()

        with (
            patch(
                "textengine.resolve_theme",
                return_value=self.palette,
                create=True,
            ),
            patch.dict(
                os.environ,
                {"TERM": "xterm-256color"},
                clear=True,
            ),
            contextlib.redirect_stdout(stream),
        ):
            try:
                code = textengine.main([
                    "--text", "Ready",
                    "--status", "ok",
                    "--theme", "auto",
                ])
            except SystemExit as error:
                code = error.code

        self.assertEqual(code, 0)

        self.assertEqual(
            stream.getvalue(),
            "\x1b[38;2;163;190;140m"
            "[ OK ] Ready"
            "\x1b[0m\n",
        )

    def test_real_renderer_respects_no_color(self):
        stream = Terminal()

        with (
            patch(
                "textengine.resolve_theme",
                return_value=self.palette,
                create=True,
            ),
            patch.dict(
                os.environ,
                {"NO_COLOR": "1"},
            ),
            contextlib.redirect_stdout(stream),
        ):
            try:
                code = textengine.main([
                    "--text", "Ready",
                    "--status", "ok",
                    "--theme", "auto",
                ])
            except SystemExit as error:
                code = error.code

        self.assertEqual(code, 0)
        self.assertEqual(
            stream.getvalue(),
            "[ OK ] Ready\n",
        )

    def test_redirected_theme_output_is_static_and_plain(self):
        environment = dict(os.environ)

        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)

            environment["LOCALAPPDATA"] = str(home)
            environment["XDG_CONFIG_HOME"] = str(home)
            environment["XDG_DATA_HOME"] = str(home)

            if sys.platform == "win32":
                runtime = home / "Typezero/ThemeEngine"
            else:
                runtime = home / "typezero/themeengine"

            definition = (
                runtime / "themes/nord/theme.conf"
            )

            definition.parent.mkdir(parents=True)

            definition.write_text(
                fixture(),
                encoding="utf-8",
            )

            (runtime / "current-theme").write_text(
                "nord\n",
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    "-X", "utf8",
                    str(ROOT / "textengine.py"),
                    "--text", "Ready",
                    "--status", "ok",
                    "--theme", "auto",
                    "--effect", "typewriter",
                    "--delay", "60",
                ],
                env=environment,
                capture_output=True,
                text=True,
                encoding="utf-8",
                timeout=10,
            )

        self.assertEqual(
            result.returncode,
            0,
            result.stderr,
        )

        self.assertEqual(
            result.stdout,
            "[ OK ] Ready\n",
        )


if __name__ == "__main__":
    unittest.main()

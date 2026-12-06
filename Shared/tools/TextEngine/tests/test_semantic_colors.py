"""Acceptance tests for semantic ThemeEngine presentation."""

import io
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from test_theme_parser import fixture

from theme import parse_theme

from presentation import (
    ANSI_RESET,
    ANSI_COLORS,
    COLORS,
    SEMANTIC_COLORS,
    resolve_color,
    present,
)


EXPECTED_ROLES = {
    "accent": "ACCENT",
    "accent-bright": "ACCENT_BRIGHT",
    "success": "SUCCESS",
    "warning": "WARNING",
    "error": "ERROR",
    "secondary": "SECONDARY",
    "info": "INFO",
    "text": "TEXT",
    "muted": "MUTED",
    "bright": "BRIGHT",
}


FALLBACKS = {
    "accent": 36,
    "accent-bright": 36,
    "success": 32,
    "warning": 33,
    "error": 31,
    "secondary": 35,
    "info": 36,
    "text": 37,
    "muted": 37,
    "bright": 37,
}


class Terminal(io.StringIO):

    def isatty(self):
        return True


class SemanticColorTests(unittest.TestCase):

    def setUp(self):
        self.palette = parse_theme(fixture())

        environment = patch.dict(
            os.environ,
            {"TERM": "xterm-256color"},
            clear=True,
        )

        environment.start()
        self.addCleanup(environment.stop)

    def test_all_semantic_roles_registered(self):
        self.assertEqual(
            dict(SEMANTIC_COLORS),
            EXPECTED_ROLES,
        )

    def test_semantic_colors_available(self):
        for role in EXPECTED_ROLES:
            with self.subTest(role=role):
                self.assertIn(role, COLORS)

    def test_existing_ansi_colors_available(self):
        for color in ANSI_COLORS:
            with self.subTest(color=color):
                self.assertIn(color, COLORS)

        self.assertIn("none", COLORS)

    def test_no_color_resolution(self):
        self.assertEqual(
            resolve_color("none", palette=self.palette),
            "",
        )

    def test_ansi_colors_without_theme(self):
        for color, code in ANSI_COLORS.items():
            with self.subTest(color=color):
                self.assertEqual(
                    resolve_color(color),
                    f"\x1b[{code}m",
                )

    def test_ansi_colors_preserved_with_theme(self):
        for color, code in ANSI_COLORS.items():
            with self.subTest(color=color):
                self.assertEqual(
                    resolve_color(
                        color,
                        palette=self.palette,
                    ),
                    f"\x1b[{code}m",
                )

    def test_all_semantic_rgb_values(self):
        for color, role in EXPECTED_ROLES.items():
            with self.subTest(color=color):
                value = self.palette[role]

                red = int(value[1:3], 16)
                green = int(value[3:5], 16)
                blue = int(value[5:7], 16)

                expected = (
                    f"\x1b[38;2;{red};{green};{blue}m"
                )

                self.assertEqual(
                    resolve_color(
                        color,
                        palette=self.palette,
                    ),
                    expected,
                )

    def test_all_semantic_fallback_colors(self):
        for color, code in FALLBACKS.items():
            with self.subTest(color=color):
                self.assertEqual(
                    resolve_color(color),
                    f"\x1b[{code}m",
                )

    def test_rgb_boundaries(self):
        for value, expected in (
            ("#000000", "\x1b[38;2;0;0;0m"),
            ("#FFFFFF", "\x1b[38;2;255;255;255m"),
        ):
            with self.subTest(value=value):
                palette = dict(self.palette)
                palette["ACCENT"] = value

                self.assertEqual(
                    resolve_color(
                        "accent",
                        palette=palette,
                    ),
                    expected,
                )

    def test_lowercase_rgb(self):
        palette = dict(self.palette)
        palette["ACCENT"] = "#abcdef"

        self.assertEqual(
            resolve_color(
                "accent",
                palette=palette,
            ),
            "\x1b[38;2;171;205;239m",
        )

    def test_unknown_color_rejected(self):
        with self.assertRaises(ValueError):
            resolve_color(
                "unknown-color",
                palette=self.palette,
            )

    def test_invalid_rgb_rejected(self):
        for value in (
            "",
            "#123",
            "#GGGGGG",
            "#12345678",
            "\x1b[31m",
            "#123456\n",
        ):
            with self.subTest(value=repr(value)):
                palette = dict(self.palette)
                palette["ACCENT"] = value

                with self.assertRaises(ValueError):
                    resolve_color(
                        "accent",
                        palette=palette,
                    )

    def test_missing_semantic_role_rejected(self):
        palette = dict(self.palette)
        del palette["ACCENT"]

        with self.assertRaises(ValueError):
            resolve_color(
                "accent",
                palette=palette,
            )

    def test_palette_not_modified(self):
        original = dict(self.palette)

        for color in EXPECTED_ROLES:
            resolve_color(
                color,
                palette=self.palette,
            )

        self.assertEqual(self.palette, original)

    def test_rgb_static_presentation(self):
        stream = Terminal()

        present(
            "READY",
            color="accent",
            palette=self.palette,
            stream=stream,
        )

        self.assertEqual(
            stream.getvalue(),
            "\x1b[38;2;129;161;193m"
            "READY"
            + ANSI_RESET
            + "\n",
        )

    def test_rgb_row_animation(self):
        stream = Terminal()
        delays = []

        present(
            "ONE\nTWO\nTHREE",
            effect="rows",
            delay=0.1,
            color="accent",
            palette=self.palette,
            stream=stream,
            sleep=delays.append,
        )

        self.assertEqual(delays, [0.1, 0.1])

        self.assertEqual(
            stream.getvalue(),
            "\x1b[38;2;129;161;193m"
            "ONE\nTWO\nTHREE"
            + ANSI_RESET
            + "\n",
        )

    def test_rgb_typewriter_animation(self):
        stream = Terminal()
        delays = []

        present(
            "ABC",
            effect="typewriter",
            delay=0.05,
            color="success",
            palette=self.palette,
            stream=stream,
            sleep=delays.append,
        )

        self.assertEqual(delays, [0.05, 0.05])

        self.assertEqual(
            stream.getvalue(),
            "\x1b[38;2;163;190;140m"
            "ABC"
            + ANSI_RESET
            + "\n",
        )

    def test_semantic_fallback_presentation(self):
        stream = Terminal()

        present(
            "READY",
            color="success",
            stream=stream,
        )

        self.assertEqual(
            stream.getvalue(),
            "\x1b[32mREADY"
            + ANSI_RESET
            + "\n",
        )

    def test_explicit_ansi_presentation(self):
        stream = Terminal()

        present(
            "READY",
            color="red",
            palette=self.palette,
            stream=stream,
        )

        self.assertEqual(
            stream.getvalue(),
            "\x1b[31mREADY"
            + ANSI_RESET
            + "\n",
        )

    def test_explicit_none_with_palette(self):
        stream = Terminal()

        present(
            "READY",
            color="none",
            palette=self.palette,
            stream=stream,
        )

        self.assertEqual(
            stream.getvalue(),
            "READY\n",
        )

    def test_redirected_rgb_output_is_plain(self):
        stream = io.StringIO()

        def unexpected_sleep(delay):
            raise AssertionError(
                "Redirected output must not animate"
            )

        present(
            "READY",
            color="accent",
            palette=self.palette,
            effect="typewriter",
            delay=60,
            stream=stream,
            sleep=unexpected_sleep,
        )

        self.assertEqual(
            stream.getvalue(),
            "READY\n",
        )

    def test_no_color_suppresses_rgb(self):
        stream = Terminal()

        with patch.dict(
            os.environ,
            {"NO_COLOR": "1"},
        ):
            present(
                "READY",
                color="success",
                palette=self.palette,
                stream=stream,
            )

        self.assertEqual(
            stream.getvalue(),
            "READY\n",
        )

    def test_dumb_terminal_suppresses_rgb(self):
        stream = Terminal()

        with patch.dict(
            os.environ,
            {"TERM": "dumb"},
        ):
            present(
                "READY",
                color="error",
                palette=self.palette,
                stream=stream,
            )

        self.assertEqual(
            stream.getvalue(),
            "READY\n",
        )

    def test_empty_rgb_output(self):
        stream = Terminal()

        present(
            "",
            color="accent",
            palette=self.palette,
            stream=stream,
        )

        self.assertEqual(
            stream.getvalue(),
            "\n",
        )

    def test_rgb_reset_after_interruption(self):
        stream = Terminal()

        def interrupted(delay):
            raise KeyboardInterrupt

        with self.assertRaises(KeyboardInterrupt):
            present(
                "ABC",
                color="accent",
                palette=self.palette,
                effect="typewriter",
                delay=0.1,
                stream=stream,
                sleep=interrupted,
            )

        self.assertEqual(
            stream.getvalue(),
            "\x1b[38;2;129;161;193m"
            "A"
            + ANSI_RESET,
        )

    def test_invalid_rgb_writes_no_output(self):
        stream = Terminal()

        palette = dict(self.palette)
        palette["ACCENT"] = "invalid"

        with self.assertRaises(ValueError):
            present(
                "READY",
                color="accent",
                palette=palette,
                stream=stream,
            )

        self.assertEqual(stream.getvalue(), "")

    def test_invalid_rgb_redirected_rejected(self):
        stream = io.StringIO()

        palette = dict(self.palette)
        palette["ACCENT"] = "invalid"

        with self.assertRaises(ValueError):
            present(
                "READY",
                color="accent",
                palette=palette,
                stream=stream,
            )

        self.assertEqual(stream.getvalue(), "")

    def test_all_repository_palettes_render(self):
        repository = ROOT.parents[2]
        themes = repository / "ThemeEngine" / "themes"

        paths = sorted(themes.glob("*/theme.conf"))

        self.assertGreaterEqual(len(paths), 11)

        for path in paths:
            palette = parse_theme(
                path.read_text(encoding="utf-8-sig")
            )

            for color in EXPECTED_ROLES:
                with self.subTest(
                    theme=path.parent.name,
                    color=color,
                ):
                    stream = Terminal()

                    prefix = resolve_color(
                        color,
                        palette=palette,
                    )

                    present(
                        "READY",
                        color=color,
                        palette=palette,
                        stream=stream,
                    )

                    self.assertTrue(
                        prefix.startswith("\x1b[38;2;")
                    )

                    self.assertEqual(
                        stream.getvalue(),
                        prefix
                        + "READY"
                        + ANSI_RESET
                        + "\n",
                    )


if __name__ == "__main__":
    unittest.main()

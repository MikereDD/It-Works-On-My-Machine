"""ANSI color acceptance tests for TextEngine."""

import io
import os
import re
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from presentation import present


class TerminalBuffer(io.StringIO):

    def isatty(self):
        return True


class ColorTests(unittest.TestCase):

    def setUp(self):
        environment = patch.dict(
            os.environ,
            {"TERM": "xterm-256color"},
            clear=True,
        )
        environment.start()
        self.addCleanup(environment.stop)

    def test_default_output_is_uncolored(self):
        stream = TerminalBuffer()

        present("HELLO", stream=stream)

        self.assertEqual(stream.getvalue(), "HELLO\n")

    def test_explicit_no_color(self):
        stream = TerminalBuffer()

        present("HELLO", color="none", stream=stream)

        self.assertEqual(stream.getvalue(), "HELLO\n")

    def test_standard_ansi_colors(self):
        colors = {
            "red": 31,
            "green": 32,
            "yellow": 33,
            "blue": 34,
            "magenta": 35,
            "cyan": 36,
            "white": 37,
        }

        for color, code in colors.items():
            with self.subTest(color=color):
                stream = TerminalBuffer()

                present(
                    "HELLO",
                    color=color,
                    stream=stream,
                )

                self.assertEqual(
                    stream.getvalue(),
                    f"\x1b[{code}mHELLO\x1b[0m\n",
                )

    def test_redirected_output_has_no_color(self):
        stream = io.StringIO()

        present(
            "HELLO",
            color="red",
            stream=stream,
        )

        self.assertEqual(stream.getvalue(), "HELLO\n")

    def test_no_color_environment(self):
        stream = TerminalBuffer()

        with patch.dict(os.environ, {"NO_COLOR": "1"}):
            present(
                "HELLO",
                color="red",
                stream=stream,
            )

        self.assertEqual(stream.getvalue(), "HELLO\n")

    def test_dumb_terminal_has_no_color(self):
        stream = TerminalBuffer()

        with patch.dict(os.environ, {"TERM": "dumb"}):
            present(
                "HELLO",
                color="red",
                stream=stream,
            )

        self.assertEqual(stream.getvalue(), "HELLO\n")

    def test_invalid_color_rejected(self):
        stream = TerminalBuffer()

        with self.assertRaises(ValueError):
            present(
                "HELLO",
                color="invalid",
                stream=stream,
            )

        self.assertEqual(stream.getvalue(), "")

    def test_colored_row_animation(self):
        stream = TerminalBuffer()
        sleeper = Mock()

        present(
            "ABC\nDEF\nGHI",
            color="cyan",
            effect="rows",
            delay=0.1,
            stream=stream,
            sleep=sleeper,
        )

        output = stream.getvalue()

        self.assertTrue(output.startswith("\x1b[36m"))
        self.assertTrue(output.endswith("\x1b[0m\n"))

        self.assertEqual(
            re.sub(r"\x1b\[[0-9;]*m", "", output),
            "ABC\nDEF\nGHI\n",
        )

        self.assertEqual(sleeper.call_count, 2)

    def test_colored_typewriter_animation(self):
        stream = TerminalBuffer()
        sleeper = Mock()

        present(
            "ABC",
            color="green",
            effect="typewriter",
            delay=0.1,
            stream=stream,
            sleep=sleeper,
        )

        self.assertEqual(
            stream.getvalue(),
            "\x1b[32mABC\x1b[0m\n",
        )

        self.assertEqual(sleeper.call_count, 2)

    def test_color_reset_after_interruption(self):
        stream = TerminalBuffer()
        sleeper = Mock(side_effect=KeyboardInterrupt)

        with self.assertRaises(KeyboardInterrupt):
            present(
                "ABC",
                color="red",
                effect="typewriter",
                delay=0.1,
                stream=stream,
                sleep=sleeper,
            )

        self.assertTrue(
            stream.getvalue().endswith("\x1b[0m")
        )

    def test_empty_output_has_no_color(self):
        stream = TerminalBuffer()

        present(
            "",
            color="red",
            stream=stream,
        )

        self.assertEqual(stream.getvalue(), "\n")

    def test_color_does_not_change_typography(self):
        plain = TerminalBuffer()
        colored = TerminalBuffer()
        text = "  ABC\n\n    DEF"

        present(text, stream=plain)

        present(
            text,
            color="yellow",
            stream=colored,
        )

        self.assertEqual(
            re.sub(
                r"\x1b\[[0-9;]*m",
                "",
                colored.getvalue(),
            ),
            plain.getvalue(),
        )


if __name__ == "__main__":
    unittest.main()

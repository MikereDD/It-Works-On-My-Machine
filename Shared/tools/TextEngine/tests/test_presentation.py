"""Acceptance tests for TextEngine presentation effects."""

import io
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from presentation import present


class TerminalBuffer(io.StringIO):

    def isatty(self):
        return True


class PresentationTests(unittest.TestCase):

    def test_static_output(self):
        stream = TerminalBuffer()
        sleeper = Mock()

        present("HELLO", stream=stream, sleep=sleeper)

        self.assertEqual(stream.getvalue(), "HELLO\n")
        sleeper.assert_not_called()

    def test_multiline_static_output(self):
        stream = TerminalBuffer()

        present("ABC\nDEF", stream=stream)

        self.assertEqual(stream.getvalue(), "ABC\nDEF\n")

    def test_row_reveal(self):
        stream = TerminalBuffer()
        sleeper = Mock()

        present(
            "ABC\nDEF\nGHI",
            effect="rows",
            delay=0.1,
            stream=stream,
            sleep=sleeper,
        )

        self.assertEqual(
            stream.getvalue(),
            "ABC\nDEF\nGHI\n",
        )

        self.assertEqual(sleeper.call_count, 2)

    def test_typewriter(self):
        stream = TerminalBuffer()
        sleeper = Mock()

        present(
            "ABC",
            effect="typewriter",
            delay=0.1,
            stream=stream,
            sleep=sleeper,
        )

        self.assertEqual(stream.getvalue(), "ABC\n")
        self.assertEqual(sleeper.call_count, 2)

    def test_redirected_output_is_static(self):
        stream = io.StringIO()
        sleeper = Mock()

        present(
            "ABC\nDEF",
            effect="rows",
            delay=1,
            stream=stream,
            sleep=sleeper,
        )

        self.assertEqual(
            stream.getvalue(),
            "ABC\nDEF\n",
        )

        sleeper.assert_not_called()

    def test_redirected_typewriter_is_static(self):
        stream = io.StringIO()
        sleeper = Mock()

        present(
            "ABC",
            effect="typewriter",
            delay=1,
            stream=stream,
            sleep=sleeper,
        )

        self.assertEqual(stream.getvalue(), "ABC\n")
        sleeper.assert_not_called()

    def test_zero_delay(self):
        stream = TerminalBuffer()
        sleeper = Mock()

        present(
            "ABC",
            effect="typewriter",
            delay=0,
            stream=stream,
            sleep=sleeper,
        )

        self.assertEqual(stream.getvalue(), "ABC\n")
        sleeper.assert_not_called()

    def test_invalid_effect(self):
        stream = TerminalBuffer()

        with self.assertRaises(ValueError):
            present(
                "ABC",
                effect="invalid",
                stream=stream,
            )

        self.assertEqual(stream.getvalue(), "")

    def test_invalid_delay(self):
        for delay in (-1, float("inf"), float("nan")):
            with self.subTest(delay=delay):
                stream = TerminalBuffer()

                with self.assertRaises(ValueError):
                    present(
                        "ABC",
                        delay=delay,
                        stream=stream,
                    )

                self.assertEqual(stream.getvalue(), "")

    def test_empty_output(self):
        stream = TerminalBuffer()
        sleeper = Mock()

        present(
            "",
            effect="rows",
            stream=stream,
            sleep=sleeper,
        )

        self.assertEqual(stream.getvalue(), "\n")
        sleeper.assert_not_called()

    def test_no_terminal_escape_sequences(self):
        stream = TerminalBuffer()

        present(
            "ABC",
            effect="rows",
            delay=0,
            stream=stream,
        )

        self.assertNotIn("\x1b", stream.getvalue())


if __name__ == "__main__":
    unittest.main()

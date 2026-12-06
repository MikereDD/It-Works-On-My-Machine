"""Status message control-character regression tests."""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from presentation import format_status


class StatusControlTests(unittest.TestCase):

    def test_escape_character_is_visible(self):
        self.assertEqual(
            format_status("Before\x1bAfter"),
            r"[INFO] Before\x1bAfter",
        )

    def test_bell_is_visible(self):
        self.assertEqual(
            format_status("Ready\x07"),
            r"[INFO] Ready\x07",
        )

    def test_backspace_is_visible(self):
        self.assertEqual(
            format_status("A\x08B"),
            r"[INFO] A\x08B",
        )

    def test_null_is_visible(self):
        self.assertEqual(
            format_status("A\x00B"),
            r"[INFO] A\x00B",
        )

    def test_delete_is_visible(self):
        self.assertEqual(
            format_status("A\x7fB"),
            r"[INFO] A\x7fB",
        )

    def test_c0_control_characters(self):
        for code in range(32):
            if code in (9, 10, 13):
                continue

            with self.subTest(code=code):
                self.assertEqual(
                    format_status("A" + chr(code) + "B"),
                    f"[INFO] A\\x{code:02x}B",
                )

    def test_c1_control_characters(self):
        for code in range(0x7f, 0xa0):
            with self.subTest(code=code):
                self.assertEqual(
                    format_status("A" + chr(code) + "B"),
                    f"[INFO] A\\x{code:02x}B",
                )

    def test_tabs_preserved(self):
        self.assertEqual(
            format_status("A\tB"),
            "[INFO] A\tB",
        )

    def test_crlf_normalized(self):
        self.assertEqual(
            format_status("First\r\nSecond"),
            "[INFO] First\n[INFO] Second",
        )

    def test_carriage_return_normalized(self):
        self.assertEqual(
            format_status("First\rSecond"),
            "[INFO] First\n[INFO] Second",
        )

    def test_unicode_preserved(self):
        message = "Typezer\u2205 \u2713 \u00e9"

        self.assertEqual(
            format_status(message),
            "[INFO] " + message,
        )

    def test_existing_literal_escape_preserved(self):
        self.assertEqual(
            format_status(r"Literal \x1b"),
            r"[INFO] Literal \x1b",
        )


if __name__ == "__main__":
    unittest.main()

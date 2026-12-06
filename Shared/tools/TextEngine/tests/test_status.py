"""Acceptance tests for timestamped status messages."""

import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from presentation import (
    STATUS_LEVELS,
    STATUS_COLORS,
    format_status,
)


class StatusTests(unittest.TestCase):

    def setUp(self):
        self.now = datetime(
            2026, 12, 5, 20, 30, 45,
            tzinfo=timezone(timedelta(hours=-6)),
        )

    def test_supported_levels(self):
        self.assertEqual(
            STATUS_LEVELS,
            ("info", "ok", "warn", "fail", "debug"),
        )

    def test_status_color_mapping(self):
        self.assertEqual(
            STATUS_COLORS,
            {
                "info": "cyan",
                "ok": "green",
                "warn": "yellow",
                "fail": "red",
                "debug": "magenta",
            },
        )

    def test_default_status(self):
        self.assertEqual(
            format_status("Ready"),
            "[INFO] Ready",
        )

    def test_all_status_labels(self):
        expected = {
            "info": "[INFO]",
            "ok": "[ OK ]",
            "warn": "[WARN]",
            "fail": "[FAIL]",
            "debug": "[DBUG]",
        }

        for level, label in expected.items():
            with self.subTest(level=level):
                self.assertEqual(
                    format_status("Ready", level=level),
                    f"{label} Ready",
                )

    def test_labels_have_uniform_width(self):
        for level in STATUS_LEVELS:
            with self.subTest(level=level):
                result = format_status(
                    "MESSAGE", level=level
                )

                self.assertEqual(
                    result.index("MESSAGE"), 7
                )

    def test_local_timestamp(self):
        self.assertEqual(
            format_status(
                "Ready",
                level="ok",
                timestamp=True,
                now=self.now,
            ),
            "[2026-12-05 20:30:45] [ OK ] Ready",
        )

    def test_utc_timestamp(self):
        self.assertEqual(
            format_status(
                "Ready",
                level="ok",
                timestamp=True,
                utc=True,
                now=self.now,
            ),
            "[2026-12-06 02:30:45 UTC] [ OK ] Ready",
        )

    def test_utc_implies_timestamp(self):
        self.assertEqual(
            format_status(
                "Ready",
                utc=True,
                now=self.now,
            ),
            "[2026-12-06 02:30:45 UTC] [INFO] Ready",
        )

    def test_timestamp_disabled_by_default(self):
        self.assertEqual(
            format_status("Ready", now=self.now),
            "[INFO] Ready",
        )

    def test_timestamp_omits_microseconds(self):
        now = self.now.replace(microsecond=123456)

        result = format_status(
            "Ready",
            timestamp=True,
            now=now,
        )

        self.assertNotIn("123456", result)

    def test_live_timestamp(self):
        result = format_status(
            "Ready",
            timestamp=True,
        )

        self.assertRegex(
            result,
            r"^\[\d{4}-\d{2}-\d{2} "
            r"\d{2}:\d{2}:\d{2}\] "
            r"\[INFO\] Ready$",
        )

    def test_invalid_level_rejected(self):
        with self.assertRaises(ValueError):
            format_status("Ready", level="invalid")

    def test_empty_message(self):
        self.assertEqual(
            format_status("", level="ok"),
            "[ OK ]",
        )

    def test_unicode_message_preserved(self):
        self.assertEqual(
            format_status("Typezer\u2205 ready"),
            "[INFO] Typezer\u2205 ready",
        )

    def test_multiline_message(self):
        self.assertEqual(
            format_status(
                "First\nSecond",
                level="warn",
            ),
            "[WARN] First\n[WARN] Second",
        )

    def test_multiline_timestamp_is_consistent(self):
        self.assertEqual(
            format_status(
                "First\nSecond",
                timestamp=True,
                now=self.now,
            ),
            "[2026-12-05 20:30:45] [INFO] First\n"
            "[2026-12-05 20:30:45] [INFO] Second",
        )

    def test_no_ansi_sequences(self):
        for level in STATUS_LEVELS:
            with self.subTest(level=level):
                result = format_status(
                    "Ready",
                    level=level,
                    timestamp=True,
                    now=self.now,
                )

                self.assertNotIn("\x1b", result)

    def test_message_spacing_preserved(self):
        self.assertEqual(
            format_status("  Ready   now"),
            "[INFO]   Ready   now",
        )

    def test_blank_line_preserved(self):
        self.assertEqual(
            format_status("First\n\nSecond"),
            "[INFO] First\n[INFO]\n[INFO] Second",
        )


if __name__ == "__main__":
    unittest.main()

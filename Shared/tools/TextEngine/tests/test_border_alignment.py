"""Independent geometric acceptance tests for framed alignment."""

import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class BorderAlignmentTests(unittest.TestCase):

    def cli(self, *args):
        result = subprocess.run(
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

        self.assertEqual(
            result.returncode, 0, result.stderr
        )

        return result.stdout.splitlines()

    def margins(self, rows):
        interior = [
            row[1:-1] for row in rows[1:-1]
            if row[1:-1].strip()
        ]

        self.assertTrue(interior)

        left = min(
            len(row) - len(row.lstrip(" "))
            for row in interior
        )

        right = min(
            len(row) - len(row.rstrip(" "))
            for row in interior
        )

        return left, right

    def test_center_alignment_is_balanced(self):
        for font in ("block", "classic", "compact"):
            with self.subTest(font=font):
                rows = self.cli(
                    "--text", "WELCOME",
                    "--font", font,
                    "--width", "80",
                    "--border", "ascii",
                    "--padding", "2",
                    "--align", "center",
                )

                left, right = self.margins(rows)

                self.assertLessEqual(
                    abs(left - right), 1
                )

    def test_center_frame_uses_requested_width(self):
        rows = self.cli(
            "--text", "HELLO",
            "--font", "compact",
            "--width", "60",
            "--border", "rounded",
            "--padding", "2",
            "--align", "center",
        )

        self.assertTrue(
            all(len(row) == 60 for row in rows)
        )

    def test_right_frame_uses_requested_width(self):
        rows = self.cli(
            "--text", "HELLO",
            "--font", "compact",
            "--width", "60",
            "--border", "double",
            "--padding", "2",
            "--align", "right",
        )

        self.assertTrue(
            all(len(row) == 60 for row in rows)
        )

    def test_right_alignment_respects_padding(self):
        rows = self.cli(
            "--text", "HELLO",
            "--font", "compact",
            "--width", "60",
            "--border", "ascii",
            "--padding", "3",
            "--align", "right",
        )

        left, right = self.margins(rows)

        self.assertEqual(right, 3)
        self.assertGreater(left, right)

    def test_left_alignment_remains_fitted(self):
        rows = self.cli(
            "--text", "HELLO",
            "--font", "compact",
            "--width", "80",
            "--border", "ascii",
            "--padding", "2",
            "--align", "left",
        )

        left, right = self.margins(rows)

        self.assertEqual(left, 2)
        self.assertEqual(right, 2)
        self.assertLess(len(rows[0]), 80)

    def test_center_alignment_with_odd_width(self):
        rows = self.cli(
            "--text", "WELCOME",
            "--font", "compact",
            "--width", "61",
            "--border", "single",
            "--padding", "2",
            "--align", "center",
        )

        left, right = self.margins(rows)

        self.assertLessEqual(abs(left - right), 1)
        self.assertTrue(
            all(len(row) == 61 for row in rows)
        )

    def test_center_alignment_multiline(self):
        rows = self.cli(
            "--text", "HELLO\nWORLD",
            "--font", "compact",
            "--width", "60",
            "--border", "double",
            "--padding", "2",
            "--align", "center",
        )

        self.assertTrue(
            all(len(row) == 60 for row in rows)
        )

        blocks = []
        current = []

        for row in rows[1:-1]:
            if row[1:-1].strip():
                current.append(row)
            elif current:
                blocks.append(current)
                current = []

        if current:
            blocks.append(current)

        self.assertEqual(len(blocks), 2)

        for block in blocks:
            left, right = self.margins(
                ["", *block, ""]
            )

            self.assertLessEqual(
                abs(left - right), 1
            )


if __name__ == "__main__":
    unittest.main()

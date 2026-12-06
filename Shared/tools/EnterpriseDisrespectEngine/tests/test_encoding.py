"""EDE Unicode output and environment regression tests."""

import os
import shutil
import subprocess
import sys
import unittest

from pathlib import Path
from unittest.mock import patch


APP = Path(__file__).resolve().parents[1]
ENTRY = APP / "ede.py"

sys.path.insert(0, str(APP))

from ede import child_environment


class EncodingEnvironmentTests(unittest.TestCase):

    def test_child_output_encoding_is_utf8(self):

        with patch.dict(
            os.environ,
            {"PYTHONIOENCODING": "cp1252"},
        ):
            with child_environment(False):
                self.assertEqual(
                    os.environ["PYTHONIOENCODING"],
                    "utf-8",
                )

            self.assertEqual(
                os.environ["PYTHONIOENCODING"],
                "cp1252",
            )

    def test_absent_encoding_variable_restored(self):

        with patch.dict(os.environ, {}, clear=True):

            with child_environment(False):
                self.assertEqual(
                    os.environ["PYTHONIOENCODING"],
                    "utf-8",
                )

            self.assertNotIn(
                "PYTHONIOENCODING",
                os.environ,
            )

    def test_empty_encoding_variable_restored(self):

        with patch.dict(
            os.environ,
            {"PYTHONIOENCODING": ""},
        ):
            with child_environment(True):
                self.assertEqual(
                    os.environ["PYTHONIOENCODING"],
                    "utf-8",
                )

            self.assertEqual(
                os.environ["PYTHONIOENCODING"],
                "",
            )

    def test_encoding_restored_after_exception(self):

        with patch.dict(
            os.environ,
            {"PYTHONIOENCODING": "ascii"},
        ):
            with self.assertRaises(RuntimeError):
                with child_environment(False):
                    raise RuntimeError("fixture")

            self.assertEqual(
                os.environ["PYTHONIOENCODING"],
                "ascii",
            )


class UnicodeProcessTests(unittest.TestCase):

    arguments = [
        "--quick",
        "--message=READY",
        "--theme=none",
        "--width=68",
        "--instant",
    ]

    def execute(
        self,
        *,
        encoding=None,
        utf8_mode="0",
        launcher=False,
        arguments=None,
    ):

        environment = os.environ.copy()

        environment.update({
            "PYTHONUTF8": utf8_mode,
            "PYTHONDONTWRITEBYTECODE": "1",
            "NO_COLOR": "1",
        })

        if encoding is None:
            environment.pop(
                "PYTHONIOENCODING", None
            )
        else:
            environment["PYTHONIOENCODING"] = encoding

        if launcher:

            command = [
                shutil.which("pwsh"),
                "-NoLogo",
                "-NoProfile",
                "-File",
                str(APP / "ede.ps1"),
            ]

        else:

            command = [
                sys.executable,
                "-B",
                str(ENTRY),
            ]

        return subprocess.run(
            command + (
                self.arguments
                if arguments is None
                else arguments
            ),
            env=environment,
            capture_output=True,
            timeout=30,
            check=False,
        )

    def assert_unicode_output(self, result):

        self.assertEqual(
            result.returncode, 0,
            result.stderr,
        )

        self.assertFalse(result.stderr)

        output = result.stdout.decode(
            "utf-8", errors="strict"
        )

        self.assertIn("\u2588", output)
        self.assertNotIn("\x1b", output)

    def test_explicit_cp1252_direct(self):

        self.assert_unicode_output(
            self.execute(encoding="cp1252")
        )

    def test_explicit_ascii_direct(self):

        self.assert_unicode_output(
            self.execute(encoding="ascii")
        )

    def test_utf8_mode_disabled_direct(self):

        self.assert_unicode_output(
            self.execute()
        )

    def test_utf8_reference_equivalence(self):

        reference = self.execute(
            encoding="utf-8",
            utf8_mode="1",
        )

        legacy = self.execute(
            encoding="cp1252",
        )

        self.assert_unicode_output(reference)
        self.assert_unicode_output(legacy)

        self.assertEqual(
            reference.stdout,
            legacy.stdout,
        )

    @unittest.skipUnless(
        os.name == "nt" and shutil.which("pwsh"),
        "Native Windows PowerShell required",
    )
    def test_explicit_cp1252_native_launcher(self):

        self.assert_unicode_output(
            self.execute(
                encoding="cp1252",
                launcher=True,
            )
        )

    def test_help_under_ascii(self):

        result = self.execute(
            encoding="ascii",
            arguments=["--help"],
        )

        self.assertEqual(
            result.returncode, 0,
            result.stderr,
        )

        self.assertIn(
            b"--enterprise", result.stdout
        )

        self.assertFalse(result.stderr)

    def test_invalid_configuration_under_ascii(self):

        result = self.execute(
            encoding="ascii",
            arguments=["--width=0"],
        )

        self.assertEqual(result.returncode, 2)
        self.assertFalse(result.stdout)
        self.assertIn(
            b"EDE configuration:",
            result.stderr,
        )


if __name__ == "__main__":
    unittest.main()

"""Native PowerShell launcher environment regression tests."""

import json
import os
import shutil
import subprocess
import tempfile
import unittest

from pathlib import Path


APP = Path(__file__).resolve().parents[1]
LAUNCHER = APP / "ede.ps1"


@unittest.skipUnless(
    os.name == "nt" and shutil.which("pwsh"),
    "Native Windows PowerShell required",
)
class EnvironmentRestorationTests(unittest.TestCase):

    def exercise(self, utf8, bytecode, failure):

        with tempfile.TemporaryDirectory(
            prefix="EDE environment regression "
        ) as directory:

            work = Path(directory)
            launcher = work / "ede.ps1"
            entry = work / "ede.py"

            shutil.copyfile(LAUNCHER, launcher)

            entry.write_text(
                "import json, os, sys\n"
                "print(json.dumps({\n"
                "    'utf8': os.environ.get('PYTHONUTF8'),\n"
                "    'bytecode': os.environ.get('PYTHONDONTWRITEBYTECODE'),\n"
                "}))\n"
                "raise SystemExit(7 if '--fixture-fail' in sys.argv else 0)\n",
                encoding="utf-8",
            )

            environment = os.environ.copy()

            for key, value in (
                ("PYTHONUTF8", utf8),
                ("PYTHONDONTWRITEBYTECODE", bytecode),
            ):
                if value is None:
                    environment.pop(key, None)
                else:
                    environment[key] = value

            script = str(launcher).replace("'", "''")

            argument = (
                "--fixture-fail"
                if failure
                else "--version"
            )

            snapshot = (
                "@{ "
                "utf8 = $env:PYTHONUTF8; "
                "bytecode = $env:PYTHONDONTWRITEBYTECODE; "
                "utf8_exists = (Test-Path Env:PYTHONUTF8); "
                "bytecode_exists = (Test-Path Env:PYTHONDONTWRITEBYTECODE) "
                "}"
            )

            command = (
                "$ErrorActionPreference = 'Stop'; "
                "$PSNativeCommandUseErrorActionPreference = $true; "
                f"$before = {snapshot}; "
                f"& '{script}' {argument}; "
                "$code = $LASTEXITCODE; "
                f"$after = {snapshot}; "
                "@{ before = $before; after = $after; code = $code } "
                "| ConvertTo-Json -Compress -Depth 4"
            )

            result = subprocess.run(
                [
                    shutil.which("pwsh"),
                    "-NoLogo",
                    "-NoProfile",
                    "-Command",
                    command,
                ],
                cwd=work,
                env=environment,
                capture_output=True,
                timeout=30,
                check=False,
            )

            self.assertEqual(
                result.returncode, 0,
                result.stderr,
            )

            lines = result.stdout.decode(
                "utf-8"
            ).splitlines()

            self.assertEqual(len(lines), 2, lines)

            child = json.loads(lines[0])
            receipt = json.loads(lines[1])

            self.assertEqual(
                child,
                {"utf8": "1", "bytecode": "1"},
            )

            self.assertEqual(
                receipt["code"],
                7 if failure else 0,
            )

            self.assertEqual(
                receipt["before"],
                receipt["after"],
            )

    def test_absent_success(self):
        self.exercise(None, None, False)

    def test_absent_failure(self):
        self.exercise(None, None, True)

    def test_existing_success(self):
        self.exercise("0", "original", False)

    def test_existing_failure(self):
        self.exercise("0", "original", True)

    def test_mixed_success(self):
        self.exercise(None, "original", False)

    def test_mixed_failure(self):
        self.exercise("0", None, True)

    def test_empty_success(self):
        self.exercise("", "", False)

    def test_empty_failure(self):
        self.exercise("", "", True)


if __name__ == "__main__":
    unittest.main()

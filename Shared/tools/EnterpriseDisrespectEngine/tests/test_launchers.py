import os
import shutil
import subprocess
import sys
import tempfile
import unittest

from pathlib import Path


APP = Path(__file__).resolve().parents[1]
ENTRY = APP / "ede.py"
POWERSHELL = APP / "ede.ps1"
BASH = APP / "ede.sh"


class LauncherSourceTests(unittest.TestCase):

    def test_powershell_launcher_exists(self):
        self.assertTrue(POWERSHELL.is_file())

    def test_bash_launcher_exists(self):
        self.assertTrue(BASH.is_file())

    def test_launcher_encoding(self):
        for path in (POWERSHELL, BASH):
            with self.subTest(path=path.name):
                data = path.read_bytes()

                self.assertFalse(
                    data.startswith(b"\xef\xbb\xbf")
                )

                self.assertNotIn(b"\r", data)
                self.assertTrue(data.endswith(b"\n"))

                data.decode("utf-8", errors="strict")

    def test_bash_shebang(self):
        self.assertTrue(
            BASH.read_bytes().startswith(
                b"#!/usr/bin/env bash\n"
            )
        )


@unittest.skipUnless(
    os.name == "nt" and shutil.which("pwsh"),
    "Native Windows PowerShell required",
)
class PowerShellLauncherTests(unittest.TestCase):

    def setUp(self):
        self.environment = os.environ.copy()

        self.environment.update({
            "PYTHONIOENCODING": "utf-8",
            "PYTHONDONTWRITEBYTECODE": "1",
            "NO_COLOR": "1",
        })

    def launch(self, arguments, cwd=None):
        return subprocess.run(
            [
                shutil.which("pwsh"),
                "-NoLogo",
                "-NoProfile",
                "-File",
                str(POWERSHELL),
                *arguments,
            ],
            cwd=cwd,
            env=self.environment,
            capture_output=True,
            timeout=30,
            check=False,
        )

    def direct(self, arguments):
        return subprocess.run(
            [
                sys.executable,
                "-B",
                str(ENTRY),
                *arguments,
            ],
            env=self.environment,
            capture_output=True,
            timeout=30,
            check=False,
        )

    def test_version(self):
        result = self.launch(["--version"])

        self.assertEqual(
            result.returncode, 0,
            result.stderr,
        )
        self.assertEqual(
            result.stdout.strip(), b"3.0.0"
        )

    def test_help(self):
        result = self.launch(["--help"])

        self.assertEqual(result.returncode, 0)
        self.assertIn(b"--enterprise", result.stdout)

    def test_exact_presentation(self):
        arguments = [
            "--silent",
            "--message=EDE READY",
            "--theme=none",
            "--width=68",
            "--ink=#",
            "--border=ascii",
        ]

        launched = self.launch(arguments)
        direct = self.direct(arguments)

        self.assertEqual(launched.returncode, 0)
        self.assertEqual(direct.returncode, 0)

        self.assertEqual(
            launched.stdout.splitlines(),
            direct.stdout.splitlines(),
        )

    def test_leading_hyphen_message(self):
        arguments = [
            "--quick",
            "--message=-READY",
            "--theme=none",
            "--width=68",
            "--ink=#",
            "--border=ascii",
        ]

        launched = self.launch(arguments)
        direct = self.direct(arguments)

        self.assertEqual(launched.returncode, 0)
        self.assertEqual(direct.returncode, 0)

        self.assertEqual(
            launched.stdout.splitlines(),
            direct.stdout.splitlines(),
        )

    def test_invalid_configuration_status(self):
        result = self.launch(["--width=0"])

        self.assertEqual(result.returncode, 2)
        self.assertFalse(result.stdout)
        self.assertTrue(result.stderr)

    def test_conflicting_modes(self):
        result = self.launch([
            "--quick", "--silent",
        ])

        self.assertEqual(result.returncode, 2)
        self.assertFalse(result.stdout)

    def test_caller_directory_preserved(self):
        with tempfile.TemporaryDirectory(
            prefix="EDE launcher "
        ) as directory:

            result = self.launch(
                ["--version"],
                cwd=directory,
            )

            self.assertEqual(result.returncode, 0)
            self.assertEqual(
                result.stdout.strip(), b"3.0.0"
            )

            self.assertFalse(
                any(Path(directory).iterdir())
            )

    def test_parent_shell_survives_failure(self):
        script = str(POWERSHELL).replace(
            "'", "''"
        )

        command = (
            "$ErrorActionPreference = 'Stop'; "
            "$PSNativeCommandUseErrorActionPreference = $true; "
            f"& '{script}' --width=0; "
            "$code = $LASTEXITCODE; "
            "Write-Output \"SURVIVED:$code\""
        )

        result = subprocess.run(
            [
                shutil.which("pwsh"),
                "-NoLogo",
                "-NoProfile",
                "-Command",
                command,
            ],
            env=self.environment,
            capture_output=True,
            timeout=30,
            check=False,
        )

        self.assertIn(
            b"SURVIVED:2", result.stdout
        )

    def test_powershell_parser_accepts_launcher(self):
        script = str(POWERSHELL).replace(
            "'", "''"
        )

        command = (
            "$tokens = $null; "
            "$errors = $null; "
            "[System.Management.Automation.Language.Parser]"
            "::ParseFile("
            f"'{script}',"
            "[ref]$tokens,[ref]$errors"
            ") | Out-Null; "
            "if ($errors.Count -ne 0) { "
            "$errors; exit 1 "
            "}; Write-Output 'SYNTAX-OK'"
        )

        result = subprocess.run(
            [
                shutil.which("pwsh"),
                "-NoLogo",
                "-NoProfile",
                "-Command",
                command,
            ],
            env=self.environment,
            capture_output=True,
            timeout=30,
            check=False,
        )

        self.assertEqual(result.returncode, 0)
        self.assertIn(
            b"SYNTAX-OK", result.stdout
        )


if __name__ == "__main__":
    unittest.main()

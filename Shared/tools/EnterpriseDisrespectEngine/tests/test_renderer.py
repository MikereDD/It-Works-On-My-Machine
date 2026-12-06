import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

APP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP))

from renderer import (
    Renderer,
    RendererError,
    EXPECTED_VERSION,
    resolve_runtime,
)


class RuntimeDiscoveryTests(unittest.TestCase):

    def test_sibling_runtime_discovery(self):
        expected = (
            APP.parent / "TextEngine" / "textengine.py"
        )

        self.assertEqual(resolve_runtime(), expected)

    def test_expected_version(self):
        self.assertEqual(EXPECTED_VERSION, "0.4.0")

    def test_missing_runtime(self):
        with tempfile.TemporaryDirectory() as directory:
            missing = Path(directory) / "missing.py"

            with self.assertRaises(RendererError):
                Renderer(missing)

    def test_directory_is_not_runtime(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(RendererError):
                Renderer(Path(directory))


class RendererContractTests(unittest.TestCase):

    def setUp(self):
        self.renderer = Renderer()

    def completed(self, code=0, stdout="", stderr=""):
        return subprocess.CompletedProcess(
            args=[],
            returncode=code,
            stdout=stdout,
            stderr=stderr,
        )

    @patch("renderer.subprocess.run")
    def test_version_probe(self, run):
        run.return_value = self.completed(stdout="0.4.0\n")

        self.assertEqual(
            self.renderer.verify_version(),
            "0.4.0",
        )

        args = run.call_args.args[0]

        self.assertEqual(args[0], sys.executable)
        self.assertEqual(args[1], str(resolve_runtime()))
        self.assertEqual(args[2:], ["--version"])

        self.assertFalse(run.call_args.kwargs["shell"])
        self.assertTrue(run.call_args.kwargs["capture_output"])

    @patch("renderer.subprocess.run")
    def test_incompatible_version(self, run):
        run.return_value = self.completed(stdout="9.9.9\n")

        with self.assertRaises(RendererError):
            self.renderer.verify_version()

    @patch("renderer.subprocess.run")
    def test_failed_version_probe(self, run):
        run.return_value = self.completed(
            code=1,
            stderr="fixture failure",
        )

        with self.assertRaises(RendererError):
            self.renderer.verify_version()

    @patch("renderer.subprocess.run")
    def test_version_probe_timeout(self, run):
        run.side_effect = subprocess.TimeoutExpired(
            cmd=["fixture"],
            timeout=5,
        )

        with self.assertRaises(RendererError):
            self.renderer.verify_version()

    @patch("renderer.subprocess.run")
    def test_version_probe_os_error(self, run):
        run.side_effect = OSError("fixture failure")

        with self.assertRaises(RendererError):
            self.renderer.verify_version()

    @patch("renderer.subprocess.run")
    def test_exact_argument_preservation(self, run):
        run.return_value = self.completed()

        message = 'Hello "world"; $HOME & | !'

        self.renderer.render(
            ["--text", message, "--color", "none"]
        )

        args = run.call_args.args[0]

        self.assertEqual(
            args,
            [
                sys.executable,
                str(resolve_runtime()),
                "--text",
                message,
                "--color",
                "none",
            ],
        )

        self.assertFalse(run.call_args.kwargs["shell"])

    @patch("renderer.subprocess.run")
    def test_terminal_streams_inherited(self, run):
        run.return_value = self.completed()

        self.renderer.render(["--text", "READY"])

        kwargs = run.call_args.kwargs

        self.assertNotIn("stdout", kwargs)
        self.assertNotIn("stderr", kwargs)
        self.assertNotIn("capture_output", kwargs)

    @patch("renderer.subprocess.run")
    def test_renderer_failure_propagates(self, run):
        run.return_value = self.completed(code=7)

        with self.assertRaises(RendererError) as error:
            self.renderer.render(["--text", "READY"])

        self.assertEqual(error.exception.returncode, 7)

    @patch("renderer.subprocess.run")
    def test_renderer_os_error(self, run):
        run.side_effect = OSError("fixture failure")

        with self.assertRaises(RendererError):
            self.renderer.render(["--text", "READY"])

    @patch("renderer.subprocess.run")
    def test_keyboard_interrupt_propagates(self, run):
        run.side_effect = KeyboardInterrupt

        with self.assertRaises(KeyboardInterrupt):
            self.renderer.render(["--text", "READY"])

    @patch("renderer.subprocess.run")
    def test_empty_arguments_rejected(self, run):
        with self.assertRaises(RendererError):
            self.renderer.render([])

        run.assert_not_called()

    @patch("renderer.subprocess.run")
    def test_invalid_argument_type_rejected(self, run):
        with self.assertRaises(RendererError):
            self.renderer.render(["--width", 80])

        run.assert_not_called()

    @patch("renderer.subprocess.run")
    def test_bare_string_rejected(self, run):
        with self.assertRaises(RendererError):
            self.renderer.render("--version")

        run.assert_not_called()

    @patch("renderer.subprocess.run")
    def test_nul_argument_rejected(self, run):
        with self.assertRaises(RendererError):
            self.renderer.render(["--text", "a\x00b"])

        run.assert_not_called()

    @patch("renderer.subprocess.run")
    def test_paths_containing_spaces(self, run):
        with tempfile.TemporaryDirectory(
            prefix="ede runtime "
        ) as directory:
            runtime = Path(directory) / "textengine.py"
            runtime.write_text("", encoding="utf-8")

            renderer = Renderer(runtime)

            run.return_value = self.completed()

            renderer.render(["--text", "READY"])

            self.assertEqual(
                run.call_args.args[0][1],
                str(runtime.resolve()),
            )

    def test_real_runtime_version(self):
        self.assertEqual(
            self.renderer.verify_version(),
            EXPECTED_VERSION,
        )


if __name__ == "__main__":
    unittest.main()

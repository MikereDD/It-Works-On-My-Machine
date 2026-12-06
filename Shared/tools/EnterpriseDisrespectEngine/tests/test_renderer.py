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

    @patch("renderer.run_capture")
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

    @patch("renderer.run_capture")
    def test_incompatible_version(self, run):
        run.return_value = self.completed(stdout="9.9.9\n")

        with self.assertRaises(RendererError):
            self.renderer.verify_version()

    @patch("renderer.run_capture")
    def test_failed_version_probe(self, run):
        run.return_value = self.completed(
            code=1,
            stderr="fixture failure",
        )

        with self.assertRaises(RendererError):
            self.renderer.verify_version()

    @patch("renderer.run_capture")
    def test_version_probe_timeout(self, run):
        run.side_effect = subprocess.TimeoutExpired(
            cmd=["fixture"],
            timeout=5,
        )

        with self.assertRaises(RendererError):
            self.renderer.verify_version()

    @patch("renderer.run_capture")
    def test_version_probe_os_error(self, run):
        run.side_effect = OSError("fixture failure")

        with self.assertRaises(RendererError):
            self.renderer.verify_version()

    @patch("renderer.subprocess.Popen")
    def test_exact_argument_preservation(self, popen):
        popen.return_value.wait.return_value = 0

        message = 'Hello "world"; $HOME & | !'

        self.renderer.render(
            ["--text", message, "--color", "none"]
        )

        args = popen.call_args.args[0]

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

        self.assertFalse(popen.call_args.kwargs["shell"])

    @patch("renderer.subprocess.Popen")
    def test_terminal_streams_inherited(self, popen):
        popen.return_value.wait.return_value = 0

        self.renderer.render(["--text", "READY"])

        kwargs = popen.call_args.kwargs

        self.assertNotIn("stdout", kwargs)
        self.assertNotIn("stderr", kwargs)
        self.assertNotIn("capture_output", kwargs)

    @patch("renderer.subprocess.Popen")
    def test_renderer_failure_propagates(self, popen):
        popen.return_value.wait.return_value = 7

        with self.assertRaises(RendererError) as error:
            self.renderer.render(["--text", "READY"])

        self.assertEqual(error.exception.returncode, 7)

    @patch("renderer.subprocess.Popen")
    def test_renderer_os_error(self, popen):
        popen.side_effect = OSError("fixture failure")

        with self.assertRaises(RendererError):
            self.renderer.render(["--text", "READY"])

    @patch("renderer.subprocess.Popen")
    def test_keyboard_interrupt_propagates(self, popen):
        popen.side_effect = KeyboardInterrupt

        with self.assertRaises(KeyboardInterrupt):
            self.renderer.render(["--text", "READY"])

    @patch("renderer.subprocess.Popen")
    def test_empty_arguments_rejected(self, popen):
        with self.assertRaises(RendererError):
            self.renderer.render([])

        popen.assert_not_called()

    @patch("renderer.subprocess.Popen")
    def test_invalid_argument_type_rejected(self, popen):
        with self.assertRaises(RendererError):
            self.renderer.render(["--width", 80])

        popen.assert_not_called()

    @patch("renderer.subprocess.Popen")
    def test_bare_string_rejected(self, popen):
        with self.assertRaises(RendererError):
            self.renderer.render("--version")

        popen.assert_not_called()

    @patch("renderer.subprocess.Popen")
    def test_nul_argument_rejected(self, popen):
        with self.assertRaises(RendererError):
            self.renderer.render(["--text", "a\x00b"])

        popen.assert_not_called()

    @patch("renderer.subprocess.Popen")
    def test_paths_containing_spaces(self, popen):
        with tempfile.TemporaryDirectory(
            prefix="ede runtime "
        ) as directory:
            runtime = Path(directory) / "textengine.py"
            runtime.write_text("", encoding="utf-8")

            renderer = Renderer(runtime)

            popen.return_value.wait.return_value = 0

            renderer.render(["--text", "READY"])

            self.assertEqual(
                popen.call_args.args[0][1],
                str(runtime.resolve()),
            )


    @patch("renderer.subprocess.Popen")
    def test_delivery_wait_uses_bounded_polling(self, popen):

        process = popen.return_value
        process.wait.return_value = 0

        self.renderer.render(["--text", "READY"])

        process.wait.assert_called_once_with(
            timeout=0.1
        )

        process.kill.assert_not_called()

    @patch("renderer.subprocess.Popen")
    def test_delivery_poll_timeout_is_retried(self, popen):

        process = popen.return_value

        process.wait.side_effect = [
            subprocess.TimeoutExpired(
                cmd=["fixture"],
                timeout=0.1,
            ),
            subprocess.TimeoutExpired(
                cmd=["fixture"],
                timeout=0.1,
            ),
            0,
        ]

        self.renderer.render(["--text", "READY"])

        self.assertEqual(
            process.wait.call_count,
            3,
        )

        for invocation in process.wait.call_args_list:
            self.assertEqual(
                invocation.kwargs,
                {"timeout": 0.1},
            )

        process.kill.assert_not_called()

    @patch("renderer.subprocess.Popen")
    def test_active_renderer_killed_on_interrupt(self, popen):

        process = popen.return_value

        process.poll.return_value = None

        process.wait.side_effect = [
            KeyboardInterrupt,
            subprocess.TimeoutExpired(cmd=["fixture"], timeout=0.2),
            130,
        ]

        with self.assertRaises(KeyboardInterrupt):
            self.renderer.render(["--text", "READY"])

        process.kill.assert_called_once_with()

        self.assertEqual(
            process.wait.call_count,
            3,
        )

        self.assertGreater(process.wait.call_args.kwargs["timeout"], 0)
        self.assertLessEqual(process.wait.call_args.kwargs["timeout"], 5)

    @patch("renderer.subprocess.Popen")
    def test_exited_renderer_not_killed_on_interrupt(self, popen):

        process = popen.return_value

        process.poll.return_value = 0

        process.wait.side_effect = [
            KeyboardInterrupt,
            0,
        ]

        with self.assertRaises(KeyboardInterrupt):
            self.renderer.render(["--text", "READY"])

        process.kill.assert_not_called()

        self.assertGreater(process.wait.call_args.kwargs["timeout"], 0)
        self.assertLessEqual(process.wait.call_args.kwargs["timeout"], 5)

    @patch("renderer.subprocess.Popen")
    def test_interrupt_after_poll_timeout(self, popen):

        process = popen.return_value

        process.poll.return_value = None

        process.wait.side_effect = [
            subprocess.TimeoutExpired(
                cmd=["fixture"],
                timeout=0.1,
            ),
            KeyboardInterrupt,
            subprocess.TimeoutExpired(cmd=["fixture"], timeout=0.2),
            130,
        ]

        with self.assertRaises(KeyboardInterrupt):
            self.renderer.render(["--text", "READY"])

        process.kill.assert_called_once_with()

        self.assertEqual(
            process.wait.call_count,
            4,
        )

        self.assertGreater(process.wait.call_args.kwargs["timeout"], 0)
        self.assertLessEqual(process.wait.call_args.kwargs["timeout"], 5)

    @patch("renderer.subprocess.Popen")
    def test_failed_delivery_does_not_kill_exited_process(self, popen):

        process = popen.return_value
        process.wait.return_value = 7

        with self.assertRaises(RendererError) as error:
            self.renderer.render(["--text", "READY"])

        self.assertEqual(
            error.exception.returncode,
            7,
        )

        process.kill.assert_not_called()

    def test_real_runtime_version(self):
        self.assertEqual(
            self.renderer.verify_version(),
            EXPECTED_VERSION,
        )


if __name__ == "__main__":
    unittest.main()

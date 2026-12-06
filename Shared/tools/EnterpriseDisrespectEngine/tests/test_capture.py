"""Interruptible renderer capture regression tests."""

import subprocess
import sys
import unittest

from pathlib import Path
from unittest.mock import patch


APP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP))

from renderer import run_capture


class CaptureTests(unittest.TestCase):

    @patch("renderer.subprocess.Popen")
    def test_capture_preserves_output_and_status(self, popen):

        process = popen.return_value

        process.communicate.return_value = (
            b"output",
            b"diagnostic",
        )

        process.returncode = 7

        result = run_capture(
            ["fixture"],
            timeout=5,
            shell=False,
            capture_output=True,
            check=False,
        )

        self.assertEqual(result.returncode, 7)
        self.assertEqual(result.stdout, b"output")
        self.assertEqual(result.stderr, b"diagnostic")

        popen.assert_called_once_with(
            ["fixture"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            shell=False,
        )

        process.kill.assert_not_called()

    @patch("renderer.subprocess.Popen")
    def test_capture_preserves_text_mode(self, popen):

        process = popen.return_value

        process.communicate.return_value = (
            "0.4.0",
            "",
        )

        process.returncode = 0

        result = run_capture(
            ["fixture"],
            timeout=5,
            shell=False,
            text=True,
            encoding="utf-8",
        )

        self.assertEqual(result.stdout, "0.4.0")
        self.assertTrue(popen.call_args.kwargs["text"])

        self.assertEqual(
            popen.call_args.kwargs["encoding"],
            "utf-8",
        )

    @patch("renderer.subprocess.Popen")
    def test_capture_retries_short_poll_timeout(self, popen):

        process = popen.return_value

        process.communicate.side_effect = [
            subprocess.TimeoutExpired(
                ["fixture"],
                0.1,
            ),
            (b"output", b""),
        ]

        process.returncode = 0

        result = run_capture(
            ["fixture"],
            timeout=5,
        )

        self.assertEqual(result.stdout, b"output")

        self.assertEqual(
            process.communicate.call_count,
            2,
        )

        for call in process.communicate.call_args_list:
            self.assertGreater(
                call.kwargs["timeout"],
                0,
            )

            self.assertLessEqual(
                call.kwargs["timeout"],
                0.1,
            )

        process.kill.assert_not_called()

    @patch("renderer.subprocess.Popen")
    def test_capture_interrupt_terminates_owned_process(
        self,
        popen,
    ):

        process = popen.return_value

        process.communicate.side_effect = KeyboardInterrupt

        process.poll.return_value = None

        with self.assertRaises(KeyboardInterrupt):
            run_capture(
                ["fixture"],
                timeout=5,
            )

        process.kill.assert_called_once_with()

        process.wait.assert_called_once()
        self.assertGreater(process.wait.call_args.kwargs["timeout"], 0)
        self.assertLessEqual(process.wait.call_args.kwargs["timeout"], 5)

    @patch("renderer.subprocess.Popen")
    def test_capture_interrupt_does_not_kill_exited_process(
        self,
        popen,
    ):

        process = popen.return_value

        process.communicate.side_effect = KeyboardInterrupt

        process.poll.return_value = 0

        with self.assertRaises(KeyboardInterrupt):
            run_capture(
                ["fixture"],
                timeout=5,
            )

        process.kill.assert_not_called()

        process.wait.assert_called_once()
        self.assertGreater(process.wait.call_args.kwargs["timeout"], 0)
        self.assertLessEqual(process.wait.call_args.kwargs["timeout"], 5)

    @patch("renderer.time.monotonic")
    @patch("renderer.subprocess.Popen")
    def test_capture_total_timeout_is_bounded(
        self,
        popen,
        clock,
    ):

        process = popen.return_value

        process.communicate.side_effect = (
            subprocess.TimeoutExpired(
                ["fixture"],
                0.1,
            )
        )

        process.poll.return_value = None

        clock.side_effect = [
            0.0,
            0.0,
            5.1,
            5.1,  # separate monotonic cleanup budget starts here
            5.1,
        ]

        with self.assertRaises(
            subprocess.TimeoutExpired
        ) as error:

            run_capture(
                ["fixture"],
                timeout=5,
            )

        self.assertEqual(
            error.exception.timeout,
            5,
        )

        process.kill.assert_called_once_with()

        process.wait.assert_called_once()
        self.assertGreater(process.wait.call_args.kwargs["timeout"], 0)
        self.assertLessEqual(process.wait.call_args.kwargs["timeout"], 5)

    @patch("renderer.subprocess.Popen")
    def test_capture_spawn_failure_propagates(self, popen):

        popen.side_effect = OSError(
            "fixture spawn failure"
        )

        with self.assertRaises(OSError):
            run_capture(
                ["fixture"],
                timeout=5,
            )

    @patch("renderer.subprocess.Popen")
    def test_capture_environment_forwarded(self, popen):

        process = popen.return_value

        process.communicate.return_value = (
            b"",
            b"",
        )

        process.returncode = 0

        environment = {
            "PYTHONIOENCODING": "utf-8",
            "NO_COLOR": "1",
        }

        run_capture(
            ["fixture"],
            timeout=10,
            env=environment,
            shell=False,
        )

        self.assertEqual(
            popen.call_args.kwargs["env"],
            environment,
        )


if __name__ == "__main__":
    unittest.main()

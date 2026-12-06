"""Real and mocked captured-process resource lifecycle tests."""

import subprocess
import sys
import time
import unittest

from pathlib import Path
from unittest.mock import patch


APP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP))

from renderer import run_capture


class CaptureResourceTests(unittest.TestCase):

    def test_large_capture_closes_both_pipes(self):

        processes = []
        real_popen = subprocess.Popen

        def spawn(*args, **kwargs):

            process = real_popen(*args, **kwargs)
            processes.append(process)

            return process

        with patch(
            "renderer.subprocess.Popen",
            side_effect=spawn,
        ):

            result = run_capture(
                [
                    sys.executable,
                    "-B",
                    "-c",
                    (
                        "import sys; "
                        "sys.stdout.buffer.write(b'A' * 262144); "
                        "sys.stderr.buffer.write(b'B' * 262144); "
                        "raise SystemExit(7)"
                    ),
                ],
                timeout=10,
                shell=False,
            )

        self.assertEqual(len(processes), 1)

        process = processes[0]

        try:

            self.assertEqual(result.returncode, 7)
            self.assertEqual(result.stdout, b"A" * 262144)
            self.assertEqual(result.stderr, b"B" * 262144)

            self.assertEqual(process.poll(), 7)

            self.assertTrue(process.stdout.closed)
            self.assertTrue(process.stderr.closed)

        finally:

            process.stdout.close()
            process.stderr.close()

    def test_timeout_closes_owned_process_pipes(self):

        processes = []
        real_popen = subprocess.Popen

        def spawn(*args, **kwargs):

            process = real_popen(*args, **kwargs)
            processes.append(process)

            return process

        started = time.monotonic()

        try:

            with patch(
                "renderer.subprocess.Popen",
                side_effect=spawn,
            ):

                with self.assertRaises(
                    subprocess.TimeoutExpired
                ):

                    run_capture(
                        [
                            sys.executable,
                            "-B",
                            "-c",
                            "import time; time.sleep(30)",
                        ],
                        timeout=1,
                        shell=False,
                    )

            self.assertEqual(len(processes), 1)

            process = processes[0]

            self.assertLess(
                time.monotonic() - started,
                8,
            )

            self.assertIsNotNone(process.poll())

            self.assertTrue(
                process.stdout.closed,
                "Captured stdout remained open after timeout",
            )

            self.assertTrue(
                process.stderr.closed,
                "Captured stderr remained open after timeout",
            )

        finally:

            for process in processes:

                if process.poll() is None:
                    process.kill()

                process.wait(timeout=5)

                process.stdout.close()
                process.stderr.close()

    @patch("renderer.subprocess.Popen")
    def test_interrupt_closes_both_pipes(self, popen):

        process = popen.return_value

        process.communicate.side_effect = KeyboardInterrupt

        process.poll.return_value = None
        process.wait.return_value = 130

        with self.assertRaises(KeyboardInterrupt):

            run_capture(
                ["fixture"],
                timeout=5,
            )

        process.kill.assert_called_once_with()

        process.wait.assert_called_once()
        self.assertGreater(process.wait.call_args.kwargs["timeout"], 0)
        self.assertLessEqual(process.wait.call_args.kwargs["timeout"], 5)

        process.stdout.close.assert_called_once_with()
        process.stderr.close.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()

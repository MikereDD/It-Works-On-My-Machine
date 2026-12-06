"""Owned capture cleanup regressions: real children, injected operation failures."""
import pathlib
import subprocess
import sys
import time
import unittest
from unittest.mock import patch

APP = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP))
import renderer


class CleanupRegressions(unittest.TestCase):
    def exercise(self, failure):
        real_popen = subprocess.Popen
        owned = []
        primary = KeyboardInterrupt("primary cancellation")
        calls = []

        class CloseProxy:
            def __init__(self, stream, name):
                self.stream, self.name = stream, name
            def __getattr__(self, key):
                return getattr(self.stream, key)
            def close(self):
                calls.append(self.name)
                self.stream.close()
                if failure == self.name:
                    raise OSError(self.name + " closure reported failure")

        class ProcessProxy:
            def __init__(self, process):
                self.process = process
                self.waits = 0
                self.stdout = CloseProxy(process.stdout, "stdout")
                self.stderr = CloseProxy(process.stderr, "stderr")
            def __getattr__(self, key):
                return getattr(self.process, key)
            def communicate(self, **kwargs):
                raise primary
            def kill(self):
                calls.append("kill")
                if failure == "kill":
                    raise OSError("injected kill failure")
                self.process.kill()
            def terminate(self):
                calls.append("terminate")
                self.process.terminate()
            def wait(self, **kwargs):
                self.waits += 1
                if self.waits == 1 and failure == "wait-interrupt":
                    raise KeyboardInterrupt("additional cleanup interruption")
                if self.waits == 1 and failure == "wait-error":
                    raise OSError("injected wait failure")
                return self.process.wait(**kwargs)

        def spawn(*args, **kwargs):
            process = real_popen(*args, **kwargs)
            owned.append(process)
            return ProcessProxy(process)

        started = time.monotonic()
        caught = None
        try:
            with patch.object(renderer.subprocess, "Popen", spawn):
                try:
                    renderer.run_capture(
                        [sys.executable, "-B", "-c", "import time;time.sleep(30)"],
                        timeout=3,
                        shell=False,
                    )
                except BaseException as error:
                    caught = error
            self.assertIs(caught, primary, "cleanup replaced primary cancellation")
            self.assertLess(time.monotonic() - started, 7)
            self.assertIsNotNone(owned[0].poll(), "owned child not reaped")
            self.assertTrue(owned[0].stdout.closed, "stdout not independently closed")
            self.assertTrue(owned[0].stderr.closed, "stderr not independently closed")
            self.assertIn("stdout", calls)
            self.assertIn("stderr", calls)
            if failure in {"kill", "wait-error", "stdout", "stderr"}:
                self.assertTrue(getattr(caught, "__notes__", []), "secondary failure not retained")
        finally:
            for process in owned:
                if process.poll() is None:
                    process.kill()
                process.wait(timeout=5)
                process.stdout.close()
                process.stderr.close()

    def test_additional_interrupt_during_reaping(self):
        self.exercise("wait-interrupt")

    def test_failed_kill_falls_back_and_preserves_primary(self):
        self.exercise("kill")

    def test_failed_wait_still_reaps_and_closes_streams(self):
        self.exercise("wait-error")

    def test_stdout_close_failure_does_not_skip_stderr(self):
        self.exercise("stdout")

    def test_stderr_close_failure_does_not_replace_primary(self):
        self.exercise("stderr")


if __name__ == "__main__":
    unittest.main(verbosity=2)

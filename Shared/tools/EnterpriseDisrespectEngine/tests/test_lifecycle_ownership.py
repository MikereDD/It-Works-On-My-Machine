"""Cancellation requests at real subprocess ownership boundaries."""
import json
import pathlib
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

APP = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP))
import renderer


class OwnershipRegressions(unittest.TestCase):
    def exercise(self, delivery, timing):
        real_popen = subprocess.Popen
        real_signal = signal.signal
        owned = []
        before = signal.getsignal(signal.SIGINT)
        requested = []
        force_kills = []
        processing = []
        caught = None
        installed = False

        def request():
            handler = signal.getsignal(signal.SIGINT)
            if not callable(handler):
                raise AssertionError("expected callable cancellation handler")
            handler(signal.SIGINT, None)
            requested.append("returned-without-unwind")

        def install(sig, handler):
            nonlocal installed
            previous = real_signal(sig, handler)
            if sig == signal.SIGINT and callable(handler) and not installed:
                installed = True
                if timing == "before":
                    request()
            return previous

        class Proxy:
            def __init__(self, process):
                self.process = process
            def __getattr__(self, name):
                return getattr(self.process, name)
            def communicate(self, **kwargs):
                processing.append("communicate")
                return self.process.communicate(**kwargs)
            def kill(self):
                force_kills.append(self.process.pid)
                if timing == "cleanup":
                    for _ in range(12):
                        request()
                self.process.kill()

        def spawn(*args, **kwargs):
            if timing == "during-before-start":
                request()
            if timing == "cleanup":
                # This test specifically exercises repeated requests
                # inside forced cleanup. Establish signal resistance
                # before delivering cancellation to the parent.
                with tempfile.TemporaryDirectory() as directory:
                    ready = pathlib.Path(directory) / "ready"
                    child_code = (
                        "import pathlib,signal,time\n"
                        "signal.signal(signal.SIGINT, signal.SIG_IGN)\n"
                        "pathlib.Path(" + repr(str(ready)) + ").touch()\n"
                        "time.sleep(30)\n"
                    )
                    args = (
                        [sys.executable, "-B", "-c", child_code],
                        *args[1:],
                    )
                    process = real_popen(*args, **kwargs)
                    owned.append(process)

                    deadline = time.monotonic() + 5

                    while not ready.exists():
                        if process.poll() is not None:
                            raise AssertionError(
                                "cleanup fixture exited before readiness"
                            )
                        if time.monotonic() >= deadline:
                            raise AssertionError(
                                "cleanup fixture readiness timed out"
                            )
                        time.sleep(0.01)
            else:
                if timing != "before":
                    args = ([sys.executable, "-B", "-c", "import time;time.sleep(30)"], *args[1:])
                process = real_popen(*args, **kwargs)
                owned.append(process)
            if timing in {"during-after-start", "cleanup"}:
                request()
            return Proxy(process)

        try:
            with patch.object(signal, "signal", install), patch.object(renderer.subprocess, "Popen", spawn):
                try:
                    if delivery:
                        renderer.Renderer().render(["--text=READY", "--color=none"])
                    else:
                        renderer.run_capture(
                            [sys.executable, "-B", "-c", "print('READY')"],
                            timeout=3,
                            shell=False,
                        )
                except BaseException as error:
                    caught = error
            self.assertIsInstance(caught, KeyboardInterrupt, "request did not produce cancellation at safe point")
            self.assertTrue(requested, "signal handler unwound ownership transfer")
            self.assertEqual(len(owned), 0 if timing == "before" else 1)
            self.assertFalse(processing, "ordinary capture began despite pending creation cancellation")
            for process in owned:
                self.assertIsNotNone(process.poll(), "started renderer survived supported creation cancellation")
                if process.stdout is not None:
                    self.assertTrue(process.stdout.closed)
                    self.assertTrue(process.stderr.closed)
            if timing == "cleanup":
                self.assertGreaterEqual(len(requested), 13, "repeated cleanup requests unwound kill")
                self.assertEqual(force_kills, [owned[0].pid],
                                 "exact owned child was not force-killed")
            self.assertIs(signal.getsignal(signal.SIGINT), before)
            print("OWNERSHIP " + json.dumps({"delivery": delivery, "timing": timing, "requests": len(requested), "processes": [{"pid": p.pid, "returncode": p.poll()} for p in owned]}))
        finally:
            real_signal(signal.SIGINT, before)
            for process in owned:
                if process.poll() is None:
                    process.kill()
                process.wait(timeout=5)
                if process.stdout:
                    process.stdout.close()
                if process.stderr:
                    process.stderr.close()

    def test_capture_cancel_before_creation(self):
        self.exercise(False, "before")
    def test_delivery_cancel_before_creation(self):
        self.exercise(True, "before")
    def test_capture_cancel_during_creation_before_os_start(self):
        self.exercise(False, "during-before-start")
    def test_delivery_cancel_during_creation_before_os_start(self):
        self.exercise(True, "during-before-start")
    def test_capture_cancel_after_os_start_before_handle_return(self):
        self.exercise(False, "during-after-start")
    def test_delivery_cancel_after_os_start_before_handle_return(self):
        self.exercise(True, "during-after-start")
    def test_capture_repeated_requests_during_cleanup(self):
        self.exercise(False, "cleanup")
    def test_delivery_repeated_requests_during_cleanup(self):
        self.exercise(True, "cleanup")

    def test_capture_spawn_failure_keeps_original_error(self):
        failure = OSError("no owned process")
        with patch.object(renderer.subprocess, "Popen", side_effect=failure):
            with self.assertRaises(OSError) as caught:
                renderer.run_capture(["not-started"], timeout=1)
        self.assertIs(caught.exception, failure)

    def test_delivery_spawn_failure_is_renderer_error(self):
        with patch.object(renderer.subprocess, "Popen", side_effect=OSError("no owned process")):
            with self.assertRaises(renderer.RendererError) as caught:
                renderer.Renderer().render(["--text=READY"])
        self.assertIsInstance(caught.exception.__cause__, OSError)


if __name__ == "__main__":
    unittest.main(verbosity=2)

"""Delivery cancellation: cooperative/forced cleanup and parent terminal policy."""
import contextlib
import io
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

APP = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP))
import renderer
import ede


class Terminal(io.StringIO):
    def __init__(self, tty=True, failure=None):
        super().__init__()
        self.tty, self.failure = tty, failure
    def isatty(self):
        return self.tty
    def write(self, value):
        if self.failure == "write":
            raise OSError("terminal recovery write failed")
        return super().write(value)
    def flush(self):
        if self.failure == "flush":
            raise OSError("terminal recovery flush failed")
        return super().flush()


class TerminalRegressions(unittest.TestCase):
    def exercise(self, *, cooperative=False, tty=True, color="red", environment=None, failure=None, status=False):
        real_popen = subprocess.Popen
        processes = []
        primary = KeyboardInterrupt("presentation cancellation")
        stream = Terminal(tty, failure)
        child_prefix = []
        force_kills = []
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            stop = root / "stop"
            child = root / "fixture.py"
            # Forced fixtures deliberately resist POSIX cooperation.
            # Cooperative fixtures accept SIGINT or the Windows stop marker.
            child.write_text(
                "import sys,time,pathlib,signal\n"
                "cancelled = False\n"
                "def request_stop(signum, frame):\n"
                " global cancelled\n"
                " cancelled = True\n"
                + (
                    "signal.signal(signal.SIGINT, request_stop)\n"
                    if cooperative else
                    "signal.signal(signal.SIGINT, signal.SIG_IGN)\n"
                )
                + "sys.stdout.write('\\x1b[31mACTIVE\\n');sys.stdout.flush()\n"
                "try:\n"
                " while not cancelled and not pathlib.Path(" + repr(str(stop)) + ").exists():time.sleep(.01)\n"
                "finally:sys.stdout.write('\\x1b[0m');sys.stdout.flush()\n"
                "raise SystemExit(130)\n", encoding="utf8")

            class Proxy:
                # Delivery inherits console streams in production; fixture-only
                # observation pipes remain owned by this test, not the adapter.
                stdout = None
                stderr = None
                def __init__(self, process):
                    self.process, self.first = process, True
                def __getattr__(self, name):
                    return getattr(self.process, name)
                def wait(self, **kwargs):
                    if self.first:
                        self.first = False
                        child_prefix.append(self.process.stdout.readline())
                        # Windows uses a fixture stop marker.
                        # POSIX uses the production SIGINT path.
                        # Never trigger both shutdown mechanisms.
                        if cooperative and os.name == "nt":
                            stop.touch()
                        raise primary
                    return self.process.wait(**kwargs)
                def kill(self):
                    force_kills.append(self.process.pid)
                    self.process.kill()

            def spawn(*args, **kwargs):
                kwargs.update(stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                process = real_popen(*args, **kwargs)
                processes.append(process)
                return Proxy(process)

            arguments = ["--text=READY", "--status=ok"] if status else ["--text=READY", "--color=" + color]
            caught = None
            env = {"TERM": "xterm-256color", **(environment or {})}
            try:
                with patch.dict(os.environ, env, clear=True), patch.object(renderer.subprocess, "Popen", spawn), contextlib.redirect_stdout(stream):
                    try:
                        renderer.Renderer(child).render(arguments)
                    except BaseException as error:
                        caught = error
                self.assertIs(caught, primary)
                self.assertIsNotNone(processes[0].poll(), "owned presentation survived cancellation")
                rest, errors = processes[0].communicate(timeout=5)
                self.assertFalse(errors)
                allowed = tty and color != "none" and not env.get("NO_COLOR") and env.get("TERM", "").lower() != "dumb"
                if failure:
                    self.assertTrue(getattr(caught, "__notes__", []), "terminal failure was lost")
                else:
                    self.assertEqual(stream.getvalue(), "\x1b[0m" if allowed else "")
                if cooperative:
                    self.assertFalse(force_kills, "cooperative child was force-killed")
                    self.assertEqual(processes[0].returncode, 130)
                    self.assertIn(b"\x1b[0m", rest)
                else:
                    self.assertEqual(force_kills, [processes[0].pid])
                    self.assertNotIn(b"\x1b[0m", rest)
            finally:
                for process in processes:
                    if process.poll() is None:
                        process.kill()
                    process.wait(timeout=5)
                    process.stdout.close()
                    process.stderr.close()

    def test_forced_colored_tty_restores_parent(self):
        self.exercise()
    def test_cooperative_child_and_parent_restore(self):
        self.exercise(cooperative=True)
    def test_redirected_parent_has_no_recovery_ansi(self):
        self.exercise(tty=False)
    def test_explicit_none_has_no_recovery_ansi(self):
        self.exercise(color="none")
    def test_no_color_has_no_recovery_ansi(self):
        self.exercise(environment={"NO_COLOR": "1"})
    def test_empty_no_color_matches_textengine_policy(self):
        self.exercise(environment={"NO_COLOR": ""})
    def test_dumb_terminal_has_no_recovery_ansi(self):
        self.exercise(environment={"TERM": "DuMb"})
    def test_status_automatic_color_restored(self):
        self.exercise(status=True)
    def test_recovery_write_failure_preserves_cancellation(self):
        self.exercise(failure="write")
    def test_recovery_flush_failure_preserves_cancellation(self):
        self.exercise(failure="flush")
    def test_successful_subsequent_real_presentation(self):
        self.exercise()
        result = subprocess.run([sys.executable, "-B", str(APP / "ede.py"), "--quick", "--theme=none", "--message=RECOVERED"], capture_output=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(result.stdout)
        self.assertNotIn(b"\x1b", result.stdout)

    def test_cli_surfaces_cleanup_notes_without_losing_130(self):
        failure = KeyboardInterrupt("primary")
        failure.add_note("EDE cleanup injected secondary failure")
        output = io.StringIO()
        with patch.object(ede, "Renderer", side_effect=failure), contextlib.redirect_stderr(output):
            code = ede.main(["--quick"])
        self.assertEqual(code, 130)
        self.assertEqual(output.getvalue().count("EDE cancelled."), 1)
        self.assertIn("injected secondary failure", output.getvalue())


if __name__ == "__main__":
    unittest.main(verbosity=2)

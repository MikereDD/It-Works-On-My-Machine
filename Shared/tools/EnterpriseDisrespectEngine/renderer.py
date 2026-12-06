"""Public CLI adapter for TextEngine v0.4.0."""

from __future__ import annotations

import os
import signal
import threading
from contextlib import contextmanager

import subprocess
import time
import sys
from pathlib import Path
from typing import Sequence


EXPECTED_VERSION = "0.4.0"
VERSION_TIMEOUT = 5


class RendererError(RuntimeError):
    """TextEngine runtime or execution failure."""

    def __init__(
        self,
        message: str,
        returncode: int | None = None,
    ) -> None:
        super().__init__(message)
        self.returncode = returncode


def resolve_runtime() -> Path:
    """Locate the sibling TextEngine source runtime."""

    return (
        Path(__file__).resolve().parent.parent
        / "TextEngine"
        / "textengine.py"
    )



CLEANUP_TIMEOUT = 5
COOPERATIVE_TIMEOUT = 0.2


def _cleanup_owned(process, primary, *, cooperative=False):
    """Bound reaping retries and independently attempt both pipe closures."""
    errors = []
    deadline = time.monotonic() + CLEANUP_TIMEOUT

    def attempt(name, operation):
        for _ in range(3):
            try:
                return True, operation()
            except BaseException as error:
                errors.append(f"EDE cleanup {name}: {type(error).__name__}: {error}")
                if not isinstance(error, KeyboardInterrupt):
                    break
        return False, None

    try:
        ok, code = attempt("poll", process.poll)
        active = not ok or code is None
        if active and cooperative:
            # Windows foreground events may already reach the child. Never
            # broadcast console signals or change presentation process groups.
            if os.name != "nt":
                attempt("cooperative signal", lambda: process.send_signal(signal.SIGINT))
            try:
                process.wait(timeout=min(COOPERATIVE_TIMEOUT, max(0, deadline - time.monotonic())))
                active = False
            except subprocess.TimeoutExpired:
                pass
            except BaseException as error:
                errors.append(f"EDE cleanup cooperative wait: {type(error).__name__}: {error}")
        if active:
            killed, _ = attempt("kill", process.kill)
            if not killed:
                attempt("terminate", process.terminate)
        # Retry an injected transient failure; real signal requests will be
        # deferred by the ownership boundary introduced in the next slice.
        for _ in range(3):
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                errors.append("EDE cleanup: reaping deadline expired")
                break
            ok, _ = attempt("wait", lambda: process.wait(timeout=remaining))
            if ok:
                break
        else:
            errors.append("EDE cleanup: child reaping not confirmed")
    finally:
        for name in ("stdout", "stderr"):
            ok, stream = attempt(name + " lookup", lambda: getattr(process, name, None))
            if ok and stream is not None:
                attempt(name, stream.close)
    for detail in dict.fromkeys(errors):
        primary.add_note(detail)


def _restore_terminal(command, primary):
    """Best-effort parent reset only for a color-enabled EDE delivery TTY."""
    try:
        color = None
        status = False
        for index, value in enumerate(command):
            if value == "--color" and index + 1 < len(command):
                color = command[index + 1]
            elif value.startswith("--color="):
                color = value.split("=", 1)[1]
            elif value == "--status" or value.startswith("--status="):
                status = True
        enabled = (color != "none" and (color is not None or status))
        if (
            enabled
            and sys.stdout is not None
            and sys.stdout.isatty()
            and not os.environ.get("NO_COLOR")
            and os.environ.get("TERM", "").lower() != "dumb"
        ):
            sys.stdout.write("\x1b[0m")
            sys.stdout.flush()
    except BaseException as error:
        primary.add_note(f"EDE cleanup terminal reset: {type(error).__name__}: {error}")


class Cancellation:
    """Record signals; raise only at explicit ownership-safe checkpoints."""

    def __init__(self):
        self.requested = False
        self.requests = 0
        self.phase = "idle"
        self.previous = {}

    def request(self, signum=None, frame=None):
        self.requested = True
        self.requests += 1

    def check(self):
        if self.requested:
            raise KeyboardInterrupt

    def __enter__(self):
        if threading.current_thread() is threading.main_thread():
            try:
                for sig in (signal.SIGINT, getattr(signal, "SIGBREAK", None)):
                    if sig is not None:
                        self.previous[sig] = signal.getsignal(sig)
                        signal.signal(sig, self.request)
            except BaseException as error:
                self.__exit__(type(error), error, error.__traceback__)
                raise
        return self

    def __exit__(self, exc_type, primary, traceback):
        """Restore saved handlers and hand off pending cancellation.

        Retry interrupted restoration without abandoning subsequent
        handlers. Preserve an existing primary exception; otherwise
        propagate restoration failure or recorded cancellation.
        """
        failures = []
        interruption = None

        for sig, handler in self.previous.items():
            for _ in range(3):
                try:
                    signal.signal(sig, handler)
                    break
                except KeyboardInterrupt as error:
                    self.request()
                    if interruption is None:
                        interruption = error
                except BaseException as error:
                    failures.append((sig, error))
                    break
            else:
                failures.append((
                    sig,
                    RuntimeError("signal restoration retry limit exhausted"),
                ))

        outcome = primary

        if outcome is None:
            if failures:
                outcome = failures[0][1]
            elif interruption is not None:
                outcome = interruption
            elif self.requested:
                outcome = KeyboardInterrupt()

        if outcome is not None:
            if primary is not None and interruption is not None:
                outcome.add_note(
                    "EDE cleanup: cancellation during signal restoration"
                )

            for sig, error in failures:
                if error is not outcome:
                    outcome.add_note(
                        f"EDE cleanup restore {sig}: "
                        f"{type(error).__name__}: {error}"
                    )

        if primary is None and outcome is not None:
            raise outcome

        return False


@contextmanager
def _owned_process(command, *, delivery=False, **kwargs):
    """Transfer a normal Popen handle under deferred signal delivery.

    A constructor which starts a process and conceals its handle by raising
    is outside this ownership protocol; its caller cannot recover that handle.
    """
    with Cancellation() as cancellation:
        process = None
        try:
            cancellation.check()
            cancellation.phase = "creating"
            process = subprocess.Popen(command, **kwargs)
            cancellation.phase = "owned"
            cancellation.check()
            cancellation.phase = "running"
            yield process, cancellation
            cancellation.check()
        except BaseException as error:
            cancellation.phase = "cleaning"
            if process is not None:
                try:
                    _cleanup_owned(process, error, cooperative=delivery)
                finally:
                    if delivery:
                        _restore_terminal(command, error)
            raise
        finally:
            cancellation.phase = "released"


def run_capture(
    command,
    *,
    timeout,
    capture_output=True,
    check=False,
    **kwargs,
):
    """Capture renderer output with interruptible bounded waits."""

    if not capture_output or check:
        raise ValueError(
            "Unsupported renderer capture policy."
        )

    deadline = time.monotonic() + timeout

    with _owned_process(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        **kwargs,
    ) as (process, cancellation):
        while True:
            cancellation.check()
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise subprocess.TimeoutExpired(command, timeout)
            try:
                stdout, stderr = process.communicate(timeout=min(0.1, remaining))
                cancellation.check()
                break
            except subprocess.TimeoutExpired:
                continue
        return subprocess.CompletedProcess(command, process.returncode, stdout, stderr)


class Renderer:
    """Invoke TextEngine without shell interpolation."""

    def __init__(
        self,
        runtime: Path | None = None,
    ) -> None:

        self.runtime = (
            resolve_runtime()
            if runtime is None
            else Path(runtime).resolve()
        )

        if not self.runtime.is_file():
            raise RendererError(
                f"TextEngine runtime not found: {self.runtime}"
            )

    def _command(
        self,
        arguments: Sequence[str],
    ) -> list[str]:

        if isinstance(arguments, (str, bytes)):
            raise RendererError(
                "Renderer arguments must be a sequence of strings."
            )

        values = list(arguments)

        if not values:
            raise RendererError(
                "Renderer arguments must not be empty."
            )

        if any(
            not isinstance(value, str)
            for value in values
        ):
            raise RendererError(
                "Every renderer argument must be a string."
            )

        if any("\x00" in value for value in values):
            raise RendererError(
                "Renderer arguments must not contain NUL."
            )

        return [
            sys.executable,
            str(self.runtime),
            *values,
        ]

    def verify_version(self) -> str:
        """Validate the exact supported renderer version."""

        command = self._command(["--version"])

        try:
            result = run_capture(
                command,
                shell=False,
                capture_output=True,
                text=True,
                encoding="utf-8",
                timeout=VERSION_TIMEOUT,
                check=False,
            )

        except subprocess.TimeoutExpired as error:
            raise RendererError(
                "TextEngine version check timed out."
            ) from error

        except (OSError, UnicodeError) as error:
            raise RendererError(
                f"Unable to inspect TextEngine: {error}"
            ) from error

        if result.returncode != 0:
            raise RendererError(
                "TextEngine version check failed.",
                returncode=result.returncode,
            )

        version = result.stdout.strip()

        if version != EXPECTED_VERSION:
            raise RendererError(
                f"Unsupported TextEngine version: {version!r}; "
                f"expected {EXPECTED_VERSION}."
            )

        return version

    def render(self, arguments: Sequence[str]) -> None:

        command = self._command(arguments)

        try:
            with _owned_process(command, delivery=True, shell=False) as (process, cancellation):
                while True:
                    cancellation.check()
                    try:
                        code = process.wait(timeout=0.1)
                        cancellation.check()
                        break
                    except subprocess.TimeoutExpired:
                        continue
                if code != 0:
                    raise RendererError(
                        f"TextEngine exited with status {code}.",
                        returncode=code,
                    )
        except OSError as error:
            failure = RendererError(f"Unable to execute TextEngine: {error}")
            for note in getattr(error, "__notes__", ()):
                failure.add_note(note)
            raise failure from error

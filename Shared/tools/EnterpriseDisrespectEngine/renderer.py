"""Public CLI adapter for TextEngine v0.4.0."""

from __future__ import annotations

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

    process = subprocess.Popen(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        **kwargs,
    )

    try:
        while True:
            remaining = deadline - time.monotonic()

            if remaining <= 0:
                raise subprocess.TimeoutExpired(
                    command,
                    timeout,
                )

            try:
                stdout, stderr = process.communicate(
                    timeout=min(0.1, remaining)
                )
                break

            except subprocess.TimeoutExpired:
                continue

    except BaseException:
        if process.poll() is None:
            process.kill()

        process.wait(timeout=5)

        try:
            process.stdout.close()
        finally:
            process.stderr.close()

        raise

    return subprocess.CompletedProcess(
        command,
        process.returncode,
        stdout,
        stderr,
    )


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
            process = subprocess.Popen(
                command,
                shell=False,
            )

        except OSError as error:
            raise RendererError(
                f"Unable to execute TextEngine: {error}"
            ) from error

        try:

            while True:

                try:
                    code = process.wait(timeout=0.1)
                    break

                except subprocess.TimeoutExpired:
                    continue

        except KeyboardInterrupt:

            if process.poll() is None:
                process.kill()

            process.wait(timeout=5)
            raise

        if code != 0:
            raise RendererError(
                f"TextEngine exited with status {code}.",
                returncode=code,
            )

"""Enterprise Disrespect Engine command-line application."""

from __future__ import annotations

import argparse
import os
import signal
import subprocess
from renderer import run_capture
import sys
import textwrap

from contextlib import contextmanager
from dataclasses import replace

from configuration import (
    VERSION,
    ApplicationConfig,
    ResolvedConfig,
    resolve_configuration,
)

from messages import build_review_board

from renderer import Renderer, RendererError

from sequence import (
    BORDERS,
    COLORS,
    EFFECTS,
    FONTS,
    INKS,
    BannerStep,
    PauseStep,
    SequenceError,
    SequenceRunner,
    StatusStep,
    Step,
    validate_step,
)


def build_parser() -> argparse.ArgumentParser:

    parser = argparse.ArgumentParser(
        prog="ede",
        description=(
            "Enterprise Disrespect Engine: "
            "fictional terminal presentations."
        ),
        allow_abbrev=False,
    )

    modes = parser.add_mutually_exclusive_group()

    for mode in (
        "standard",
        "enterprise",
        "quick",
        "silent",
        "diagnostic",
    ):
        modes.add_argument(
            "--" + mode,
            dest="mode",
            action="store_const",
            const=mode,
        )

    parser.set_defaults(mode="standard")

    defaults = ApplicationConfig()

    parser.add_argument("--message")

    parser.add_argument(
        "--clean",
        dest="profanity",
        action="store_false",
        help="Use a nonprofane default message.",
    )

    parser.add_argument(
        "--font",
        choices=sorted(FONTS),
        default=defaults.font,
    )

    parser.add_argument(
        "--ink",
        choices=sorted(INKS),
        default=defaults.ink,
    )

    parser.add_argument("--width", type=int)

    parser.add_argument(
        "--border",
        choices=sorted(BORDERS),
        default=defaults.border,
    )

    parser.add_argument(
        "--effect",
        choices=sorted(EFFECTS),
        default=defaults.effect,
    )

    parser.add_argument(
        "--delay",
        type=float,
        default=defaults.delay,
    )

    parser.add_argument(
        "--pause",
        type=float,
        default=defaults.pause,
    )

    parser.add_argument(
        "--color",
        choices=sorted(COLORS),
        default=defaults.color,
    )

    parser.add_argument(
        "--theme",
        default=defaults.theme,
    )

    parser.add_argument("--instant", action="store_true")
    parser.add_argument("--no-color", action="store_true")
    parser.add_argument("--timestamp", action="store_true")

    parser.add_argument(
        "--version",
        action="version",
        version=VERSION,
    )

    return parser


def terminal_context() -> tuple[bool, int]:

    interactive = sys.stdout.isatty()

    if not interactive:
        return False, 0

    try:
        columns = os.get_terminal_size(
            sys.stdout.fileno()
        ).columns

    except (OSError, ValueError):
        columns = 0

    return True, columns


@contextmanager
def child_environment(color_enabled: bool):

    changes = {
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTHONIOENCODING": "utf-8",
    }

    if not color_enabled:
        changes["NO_COLOR"] = "1"

    previous = {
        key: os.environ.get(key)
        for key in changes
    }

    try:
        os.environ.update(changes)
        yield

    finally:
        for key, value in previous.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value


def build_presentation(
    config: ResolvedConfig,
) -> tuple[Step, ...]:

    final = BannerStep(
        text=config.message,
        font=config.font,
        ink=config.ink,
        width=config.width,
        border=config.border,
        effect=config.effect,
        delay=config.delay,
        color=config.color,
        theme=config.theme,
    )

    if config.mode == "diagnostic":
        return ()

    if config.mode == "quick":
        return (final,)

    if config.mode == "silent":
        return (
            replace(final, effect="static", delay=0),
        )

    def status(text: str, level: str = "info"):
        return StatusStep(
            text=text,
            level=level,
            theme=config.theme,
            timestamp=config.timestamp,
        )

    steps: list[Step] = [
        replace(
            final,
            text="EDE 3.0",
            border="single",
            color=(
                "secondary"
                if config.color_enabled
                else "none"
            ),
        ),
        status(
            "Enterprise Disrespect Engine initialized.",
            "ok",
        ),
        status(
            "Presentation subsystem operational.",
            "ok",
        ),
    ]

    if config.pacing and config.pause > 0:
        steps.append(PauseStep(config.pause))

    steps.extend(
        build_review_board(
            enterprise=config.mode == "enterprise",
            theme=config.theme,
            timestamp=config.timestamp,
            pause=config.pause if config.pacing else 0,
        )
    )

    if config.pacing and config.pause > 0:
        steps.append(PauseStep(config.pause))

    steps.extend([
        final,
        status(
            "Enterprise disrespect successfully delivered.",
            "ok",
        ),
        status(
            "External AI calls: 0. Presentation complete."
        ),
    ])

    return tuple(steps)


def probe(
    renderer: Renderer,
    arguments: list[str],
) -> bytes:
    """Perform a bounded, noninteractive renderer preflight."""

    environment = os.environ.copy()
    environment["PYTHONIOENCODING"] = "utf-8"
    environment["PYTHONDONTWRITEBYTECODE"] = "1"
    environment["NO_COLOR"] = "1"

    try:
        result = run_capture(
            [
                sys.executable,
                str(renderer.runtime),
                *arguments,
            ],
            shell=False,
            capture_output=True,
            env=environment,
            timeout=10,
            check=False,
        )

    except (OSError, subprocess.TimeoutExpired) as error:
        raise RendererError(
            f"TextEngine preflight failed: {error}"
        ) from error

    if result.returncode != 0:
        detail = result.stderr.decode(
            "utf-8",
            errors="replace",
        ).strip()

        raise RendererError(
            "TextEngine preflight rejected the presentation"
            + (f": {detail}" if detail else ".")
        )

    return result.stdout


def probe_banner(
    renderer: Renderer,
    step: BannerStep,
) -> None:

    probe(renderer, [
        "--text=" + step.text,
        "--font", step.font,
        "--ink", step.ink,
        "--width", str(step.width),
        "--align", "center",
        "--border", step.border,
        "--effect", "static",
        "--delay", "0",
        "--color", "none",
        "--theme", step.theme,
    ])


class PreparedRenderer:
    """Validate runtime and banners before sequence delivery."""

    def __init__(
        self,
        renderer: Renderer,
        config: ResolvedConfig,
        steps: tuple[Step, ...],
    ):
        self.renderer = renderer
        self.config = config
        self.steps = steps

    def verify_version(self) -> str:

        version = self.renderer.verify_version()

        if self.config.theme != "none":
            probe(self.renderer, [
                "--theme-info",
                "--theme", self.config.theme,
            ])

        for step in self.steps:
            if isinstance(step, BannerStep):
                probe_banner(self.renderer, step)

        return version

    def render(self, arguments: list[str]) -> None:
        self.renderer.render(arguments)


def report_cleanup_notes(error: BaseException) -> None:
    """Do not hide secondary recovery failures behind the primary status."""
    for note in getattr(error, "__notes__", ()):
        print(note, file=sys.stderr)


def main(argv: list[str] | None = None) -> int:

    args = build_parser().parse_args(argv)

    try:
        interactive, columns = terminal_context()

        config = resolve_configuration(
            ApplicationConfig(**vars(args)),
            interactive=interactive,
            columns=columns,
            environment=os.environ,
        )

        renderer = Renderer()

        with child_environment(config.color_enabled):

            if config.mode == "diagnostic":
                version = renderer.verify_version()

                if config.theme != "none":
                    theme = probe(renderer, [
                        "--theme-info",
                        "--theme", config.theme,
                    ])
                else:
                    theme = b"Theme: disabled\n"

                print(f"EDE version: {VERSION}")
                print(f"TextEngine version: {version}")
                print(f"Runtime: {renderer.runtime}")
                print(f"Interactive: {interactive}")
                print(f"Resolved width: {config.width}")
                print(f"Color enabled: {config.color_enabled}")
                print(theme.decode(
                    "utf-8", errors="replace"
                ).rstrip())

                return 0

            if config.plain_fallback or config.width < 12:

                PreparedRenderer(
                    renderer,
                    config,
                    (),
                ).verify_version()

                print(textwrap.fill(
                    config.message,
                    width=max(1, config.width),
                ))

                return 0

            steps = build_presentation(config)

            for step in steps:
                validate_step(step)

            prepared = PreparedRenderer(
                renderer,
                config,
                steps,
            )

            SequenceRunner(
                prepared,
                pacing=config.pacing,
            ).run(steps)

            return 0

    except SequenceError as error:
        print(f"EDE configuration: {error}", file=sys.stderr)
        return 2

    except RendererError as error:
        print(f"EDE renderer: {error}", file=sys.stderr)
        report_cleanup_notes(error)

        code = error.returncode

        return (
            code
            if isinstance(code, int) and 1 <= code <= 125
            else 1
        )

    except KeyboardInterrupt as error:
        print("\nEDE cancelled.", file=sys.stderr)
        report_cleanup_notes(error)
        return 130

    except (OSError, UnicodeError) as error:
        print(f"EDE output: {error}", file=sys.stderr)
        report_cleanup_notes(error)
        return 1


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if (
            stream is not None
            and not stream.isatty()
            and hasattr(stream, "reconfigure")
        ):
            stream.reconfigure(
                encoding="utf-8",
                errors="strict",
            )


    def request_cancellation(signum, frame):
        raise KeyboardInterrupt

    signal.signal(
        signal.SIGINT,
        request_cancellation,
    )

    if hasattr(signal, "SIGBREAK"):
        signal.signal(
            signal.SIGBREAK,
            request_cancellation,
        )

    try:
        raise SystemExit(main())
    except KeyboardInterrupt as error:
        report_cleanup_notes(error)
        print(
            "EDE cancelled.",
            file=sys.stderr,
        )
        raise SystemExit(130)

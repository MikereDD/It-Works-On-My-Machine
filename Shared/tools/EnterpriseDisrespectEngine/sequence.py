"""Validated, ordered Enterprise Disrespect Engine sequences."""

from __future__ import annotations

import math
import time
import unicodedata

from dataclasses import dataclass
from typing import Callable, Iterable

from renderer import Renderer


STATUS_LEVELS = frozenset({
    "info", "ok", "warn", "fail", "debug",
})

FONTS = frozenset({
    "block", "classic", "compact",
})

INKS = frozenset({
    "#", "*", "+", "@", "\u2588",
})

BORDERS = frozenset({
    "none", "ascii", "single", "double", "rounded",
})

EFFECTS = frozenset({
    "static", "rows", "typewriter",
})

COLORS = frozenset({
    "none", "red", "green", "yellow",
    "blue", "magenta", "cyan", "white",
    "accent", "accent-bright", "success",
    "warning", "error", "secondary",
    "info", "text", "muted", "bright",
})


class SequenceError(ValueError):
    """Invalid application sequence or step configuration."""


@dataclass(frozen=True)
class StatusStep:
    text: str
    level: str = "info"
    theme: str = "auto"
    timestamp: bool = False


@dataclass(frozen=True)
class BannerStep:
    text: str
    font: str = "block"
    ink: str = "#"
    width: int = 80
    border: str = "single"
    effect: str = "static"
    delay: float = 0.05
    color: str = "error"
    theme: str = "auto"


@dataclass(frozen=True)
class PauseStep:
    seconds: float


Step = StatusStep | BannerStep | PauseStep


def validate_message(text: str) -> None:

    if not isinstance(text, str) or not text.strip():
        raise SequenceError(
            "Messages must contain non-whitespace text."
        )

    if any(
        unicodedata.category(character).startswith("C")
        or character in "\u2028\u2029"
        for character in text
    ):
        raise SequenceError(
            "Messages must not contain control characters."
        )


def validate_choice(value, choices, name: str) -> None:

    if not isinstance(value, str) or value not in choices:
        raise SequenceError(
            f"Unsupported {name}: {value!r}."
        )


def validate_number(
    value,
    minimum: float,
    maximum: float,
    name: str,
) -> None:

    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not minimum <= value <= maximum
        or not math.isfinite(value)
    ):
        raise SequenceError(
            f"{name} must be between "
            f"{minimum} and {maximum}."
        )


def validate_theme(theme: str) -> None:

    validate_message(theme)

    if theme != theme.strip():
        raise SequenceError(
            "Theme names must not contain surrounding whitespace."
        )


def validate_step(step: Step) -> None:

    if isinstance(step, StatusStep):

        validate_message(step.text)
        validate_choice(
            step.level, STATUS_LEVELS, "status level"
        )
        validate_theme(step.theme)

        if not isinstance(step.timestamp, bool):
            raise SequenceError(
                "Timestamp must be a boolean."
            )

    elif isinstance(step, BannerStep):

        validate_message(step.text)
        validate_choice(step.font, FONTS, "font")
        validate_choice(step.ink, INKS, "ink")
        validate_choice(step.border, BORDERS, "border")
        validate_choice(step.effect, EFFECTS, "effect")
        validate_choice(step.color, COLORS, "color")
        validate_theme(step.theme)

        if (
            type(step.width) is not int
            or not 8 <= step.width <= 500
        ):
            raise SequenceError(
                "Banner width must be an integer "
                "between 8 and 500."
            )

        validate_number(
            step.delay, 0, 2, "Animation delay"
        )

    elif isinstance(step, PauseStep):

        validate_number(
            step.seconds, 0, 60, "Sequence pause"
        )

    else:
        raise SequenceError(
            f"Unsupported sequence step: "
            f"{type(step).__name__}."
        )


class SequenceRunner:
    """Execute a fully validated sequence through TextEngine."""

    def __init__(
        self,
        renderer: Renderer,
        *,
        sleeper: Callable[[float], None] = time.sleep,
        pacing: bool = True,
    ) -> None:

        self.renderer = renderer
        self.sleeper = sleeper
        self.pacing = pacing

    def run(self, steps: Iterable[Step]) -> None:

        sequence = tuple(steps)

        if not sequence:
            raise SequenceError(
                "A sequence must contain at least one step."
            )

        for step in sequence:
            validate_step(step)

        self.renderer.verify_version()

        for step in sequence:

            if isinstance(step, StatusStep):

                arguments = [
                    "--text=" + step.text,
                    "--status", step.level,
                    "--theme", step.theme,
                ]

                if step.timestamp:
                    arguments.append("--timestamp")

                self.renderer.render(arguments)

            elif isinstance(step, BannerStep):

                self.renderer.render([
                    "--text=" + step.text,
                    "--font", step.font,
                    "--ink", step.ink,
                    "--width", str(step.width),
                    "--align", "center",
                    "--border", step.border,
                    "--effect", step.effect,
                    "--delay", str(step.delay),
                    "--color", step.color,
                    "--theme", step.theme,
                ])

            elif isinstance(step, PauseStep):

                if self.pacing and step.seconds > 0:
                    self.sleeper(step.seconds)

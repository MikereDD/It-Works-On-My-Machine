"""Validated Enterprise Disrespect Engine configuration."""

from __future__ import annotations

import re

from dataclasses import dataclass
from typing import Mapping

from messages import default_message

from sequence import (
    BORDERS,
    COLORS,
    EFFECTS,
    FONTS,
    INKS,
    SequenceError,
    validate_choice,
    validate_message,
    validate_number,
    validate_theme,
)


VERSION = "3.0.0"

MODES = frozenset({
    "standard",
    "enterprise",
    "quick",
    "silent",
    "diagnostic",
})

DEFAULT_WIDTH = 80
MINIMUM_WIDTH = 8
MAXIMUM_WIDTH = 500

THEME_ID = re.compile(
    r"[a-z0-9][a-z0-9_-]*",
    re.ASCII,
)


@dataclass(frozen=True)
class ApplicationConfig:
    """Requested application settings."""

    mode: str = "standard"
    message: str | None = None
    profanity: bool = True

    font: str = "block"
    ink: str = "\u2588"
    width: int | None = None
    border: str = "double"

    effect: str = "rows"
    delay: float = 0.08
    pause: float = 0.35

    color: str = "error"
    theme: str = "auto"

    instant: bool = False
    no_color: bool = False
    timestamp: bool = False


@dataclass(frozen=True)
class ResolvedConfig:
    """Validated settings adjusted for terminal capabilities."""

    mode: str
    message: str

    font: str
    ink: str
    width: int
    border: str

    effect: str
    delay: float
    pause: float
    pacing: bool

    color: str
    color_enabled: bool
    theme: str

    timestamp: bool
    plain_fallback: bool


def resolve_configuration(
    config: ApplicationConfig,
    *,
    interactive: bool,
    columns: int,
    environment: Mapping[str, str],
) -> ResolvedConfig:
    """Resolve all settings before presentation begins."""

    if not isinstance(config, ApplicationConfig):
        raise SequenceError(
            "Expected an ApplicationConfig instance."
        )

    if type(interactive) is not bool:
        raise SequenceError(
            "Interactive terminal state must be boolean."
        )

    if type(columns) is not int or columns < 0:
        raise SequenceError(
            "Terminal columns must be a nonnegative integer."
        )

    validate_choice(config.mode, MODES, "mode")

    for name in (
        "profanity",
        "instant",
        "no_color",
        "timestamp",
    ):
        if type(getattr(config, name)) is not bool:
            raise SequenceError(
                f"{name} must be a boolean."
            )

    message = (
        default_message(config.profanity)
        if config.message is None
        else config.message
    )

    validate_message(message)

    validate_choice(config.font, FONTS, "font")
    validate_choice(config.ink, INKS, "ink")
    validate_choice(config.border, BORDERS, "border")
    validate_choice(config.effect, EFFECTS, "effect")
    validate_choice(config.color, COLORS, "color")

    validate_number(
        config.delay, 0, 2, "Animation delay"
    )

    validate_number(
        config.pause, 0, 60, "Sequence pause"
    )

    validate_theme(config.theme)

    if not THEME_ID.fullmatch(config.theme):
        raise SequenceError(
            "Invalid theme identifier."
        )

    if config.width is not None:
        if (
            type(config.width) is not int
            or not MINIMUM_WIDTH <= config.width <= MAXIMUM_WIDTH
        ):
            raise SequenceError(
                "Width must be an integer "
                "between 8 and 500."
            )

    if interactive:
        terminal_width = (
            columns if columns > 0 else DEFAULT_WIDTH
        )

        requested_width = (
            terminal_width
            if config.width is None
            else config.width
        )

        width = min(
            requested_width,
            terminal_width,
            MAXIMUM_WIDTH,
        )

    else:
        width = (
            DEFAULT_WIDTH
            if config.width is None
            else config.width
        )

    plain_fallback = width < MINIMUM_WIDTH

    dumb_terminal = (
        environment.get("TERM", "").lower() == "dumb"
    )

    static_output = (
        not interactive
        or dumb_terminal
        or config.instant
        or config.mode == "silent"
        or plain_fallback
    )

    color_enabled = (
        interactive
        and not dumb_terminal
        and not config.no_color
        and "NO_COLOR" not in environment
        and config.color != "none"
    )

    return ResolvedConfig(
        mode=config.mode,
        message=message,

        font=config.font,
        ink=config.ink,
        width=width,
        border=config.border,

        effect=(
            "static"
            if static_output
            else config.effect
        ),

        delay=(
            0
            if static_output
            else config.delay
        ),

        pause=(
            0
            if static_output
            else config.pause
        ),

        pacing=not static_output,

        color=(
            config.color
            if color_enabled
            else "none"
        ),

        color_enabled=color_enabled,
        theme=config.theme,

        timestamp=config.timestamp,
        plain_fallback=plain_fallback,
    )

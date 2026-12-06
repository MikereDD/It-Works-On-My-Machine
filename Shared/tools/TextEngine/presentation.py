"""TextEngine terminal presentation effects."""

from __future__ import annotations

import math
import os
import sys
import time
from typing import Callable, TextIO


EFFECTS = ("static", "rows", "typewriter")
DEFAULT_DELAY = 0.05

ANSI_COLORS = {
    "red": 31,
    "green": 32,
    "yellow": 33,
    "blue": 34,
    "magenta": 35,
    "cyan": 36,
    "white": 37,
}

COLORS = ("none", *ANSI_COLORS)
ANSI_RESET = "\x1b[0m"


def color_enabled(
    stream: TextIO,
    color: str,
) -> bool:
    """Determine whether ANSI color should be emitted."""

    return (
        color != "none"
        and stream.isatty()
        and not os.environ.get("NO_COLOR")
        and os.environ.get("TERM", "").lower() != "dumb"
    )


def present(
    text: str,
    *,
    effect: str = "static",
    delay: float = DEFAULT_DELAY,
    color: str = "none",
    stream: TextIO | None = None,
    sleep: Callable[[float], None] = time.sleep,
) -> None:
    """Present typography with optional animation and color."""

    if effect not in EFFECTS:
        raise ValueError(f"Unsupported effect: {effect}")

    if not math.isfinite(delay) or delay < 0:
        raise ValueError(
            "Delay must be finite and nonnegative"
        )

    if color not in COLORS:
        raise ValueError(f"Unsupported color: {color}")

    if stream is None:
        stream = sys.stdout

    interactive = stream.isatty()

    use_color = bool(text) and color_enabled(
        stream,
        color,
    )

    animate = (
        interactive
        and delay > 0
        and bool(text)
        and effect != "static"
    )

    try:
        if use_color:
            stream.write(
                f"\x1b[{ANSI_COLORS[color]}m"
            )
            stream.flush()

        if not animate:
            stream.write(text)

        elif effect == "rows":
            rows = text.split("\n")

            for index, row in enumerate(rows):
                stream.write(row)

                if index < len(rows) - 1:
                    stream.write("\n")
                    stream.flush()
                    sleep(delay)

        elif effect == "typewriter":
            for index, character in enumerate(text):
                stream.write(character)
                stream.flush()

                if index < len(text) - 1:
                    sleep(delay)

    finally:
        if use_color:
            stream.write(ANSI_RESET)
            stream.flush()

    stream.write("\n")
    stream.flush()

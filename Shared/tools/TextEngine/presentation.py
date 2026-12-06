"""TextEngine terminal presentation effects."""

from __future__ import annotations

import math
import os
import sys
import time
from collections.abc import Mapping
from datetime import datetime, timezone
from types import MappingProxyType
from typing import Callable, TextIO

from theme import hex_to_rgb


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

SEMANTIC_COLORS = MappingProxyType({
    "accent": "ACCENT",
    "accent-bright": "ACCENT_BRIGHT",
    "success": "SUCCESS",
    "warning": "WARNING",
    "error": "ERROR",
    "secondary": "SECONDARY",
    "info": "INFO",
    "text": "TEXT",
    "muted": "MUTED",
    "bright": "BRIGHT",
})

SEMANTIC_FALLBACKS = MappingProxyType({
    "accent": "cyan",
    "accent-bright": "cyan",
    "success": "green",
    "warning": "yellow",
    "error": "red",
    "secondary": "magenta",
    "info": "cyan",
    "text": "white",
    "muted": "white",
    "bright": "white",
})

COLORS = (
    "none",
    *ANSI_COLORS,
    *SEMANTIC_COLORS,
)

ANSI_RESET = "\x1b[0m"


BORDER_STYLES = {
    "ascii": ("+", "+", "+", "+", "-", "|"),
    "single": ("┌", "┐", "└", "┘", "─", "│"),
    "double": ("╔", "╗", "╚", "╝", "═", "║"),
    "rounded": ("╭", "╮", "╰", "╯", "─", "│"),
}

BORDERS = ("none", *BORDER_STYLES)
DEFAULT_PADDING = 2


def frame(
    text: str,
    *,
    border: str = "none",
    padding: int = DEFAULT_PADDING,
    width: int | None = None,
) -> str:
    """Surround rendered typography with a decorative frame."""

    if border not in BORDERS:
        raise ValueError(f"Unsupported border: {border}")

    if type(padding) is not int or padding < 0:
        raise ValueError(
            "Padding must be a nonnegative integer"
        )

    if width is not None and (
        type(width) is not int or width < 1
    ):
        raise ValueError(
            "Frame content width must be a positive integer"
        )

    if border == "none" or not text:
        return text

    top_left, top_right, bottom_left, bottom_right, horizontal, vertical = (
        BORDER_STYLES[border]
    )

    rows = text.split("\n")
    content_width = max(len(row) for row in rows)

    if width is not None:
        if content_width > width:
            raise ValueError(
                "Rendered content exceeds frame width"
            )

        content_width = width

    interior_width = content_width + 2 * padding

    margin = " " * padding
    rule = horizontal * interior_width

    framed = [top_left + rule + top_right]

    for row in rows:
        framed.append(
            vertical
            + margin
            + row.ljust(content_width)
            + margin
            + vertical
        )

    framed.append(
        bottom_left + rule + bottom_right
    )

    return "\n".join(framed)


STATUS_LABELS = {
    "info": "[INFO]",
    "ok": "[ OK ]",
    "warn": "[WARN]",
    "fail": "[FAIL]",
    "debug": "[DBUG]",
}

STATUS_LEVELS = tuple(STATUS_LABELS)

STATUS_COLORS = {
    "info": "cyan",
    "ok": "green",
    "warn": "yellow",
    "fail": "red",
    "debug": "magenta",
}


def format_status(
    message: str,
    *,
    level: str = "info",
    timestamp: bool = False,
    utc: bool = False,
    now: datetime | None = None,
) -> str:
    """Format a status message without terminal escape sequences."""

    if level not in STATUS_LEVELS:
        raise ValueError(f"Unsupported status level: {level}")

    prefix = STATUS_LABELS[level]

    if timestamp or utc:
        current = now

        if current is None:
            current = datetime.now().astimezone()

        if utc:
            current = current.astimezone(timezone.utc)

        stamp = current.strftime("%Y-%m-%d %H:%M:%S")

        if utc:
            stamp += " UTC"

        prefix = f"[{stamp}] {prefix}"

    message = message.replace("\r\n", "\n").replace("\r", "\n")

    # Preserve tabs and normalized line breaks while making
    # other C0, DEL and C1 control characters visible.
    message = "".join(
        f"\\x{ord(character):02x}"
        if (
            ord(character) < 32
            and character not in "\t\n"
        ) or 0x7f <= ord(character) <= 0x9f
        else character
        for character in message
    )

    return "\n".join(
        f"{prefix} {line}" if line else prefix
        for line in message.split("\n")
    )


def resolve_color(
    color: str,
    *,
    palette: Mapping[str, str] | None = None,
) -> str:
    """Resolve a standard or semantic foreground color."""

    if not isinstance(color, str) or color not in COLORS:
        raise ValueError(f"Unsupported color: {color!r}")

    if color == "none":
        return ""

    if color in ANSI_COLORS:
        return f"\x1b[{ANSI_COLORS[color]}m"

    if palette is None:
        fallback = SEMANTIC_FALLBACKS[color]
        return f"\x1b[{ANSI_COLORS[fallback]}m"

    if not isinstance(palette, Mapping):
        raise ValueError("Theme palette must be a mapping")

    role = SEMANTIC_COLORS[color]

    if role not in palette:
        raise ValueError(f"Missing semantic color: {role}")

    red, green, blue = hex_to_rgb(palette[role])

    return f"\x1b[38;2;{red};{green};{blue}m"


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
    palette: Mapping[str, str] | None = None,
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

    # Validate before writing anything, even when output
    # coloring will be suppressed.
    color_prefix = resolve_color(
        color,
        palette=palette,
    )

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
            stream.write(color_prefix)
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

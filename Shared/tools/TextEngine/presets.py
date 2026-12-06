"""Reusable TextEngine presentation configurations."""

from __future__ import annotations

import math
from collections.abc import Mapping

from configuration import VALID_INK
from presentation import (
    BORDERS,
    COLORS,
    DEFAULT_DELAY,
    DEFAULT_PADDING,
    EFFECTS,
)


_DEFAULTS = {
    "font": "block",
    "border": "none",
    "color": "none",
    "align": "left",
    "effect": "static",
    "delay": DEFAULT_DELAY,
    "padding": DEFAULT_PADDING,
    "ink": "#",
}


_PRESETS = {
    "plain": {},
    "banner": {
        "font": "compact",
        "border": "double",
        "color": "cyan",
        "align": "center",
        "effect": "rows",
        "delay": 0.1,
    },
    "classic": {
        "font": "classic",
        "border": "ascii",
    },
    "success": {
        "font": "compact",
        "border": "rounded",
        "color": "green",
        "align": "center",
        "effect": "rows",
        "delay": 0.1,
    },
    "warning": {
        "font": "compact",
        "border": "single",
        "color": "yellow",
        "align": "center",
    },
    "error": {
        "font": "classic",
        "border": "double",
        "color": "red",
        "align": "center",
    },
    "dramatic": {
        "font": "classic",
        "border": "double",
        "color": "magenta",
        "align": "center",
        "effect": "typewriter",
        "delay": 0.025,
    },
    "motd": {
        "font": "compact",
        "border": "single",
        "color": "cyan",
        "align": "center",
        "effect": "static",
        "delay": 0,
    },
}


def list_presets() -> tuple[str, ...]:
    """Return available preset names in sorted order."""

    return tuple(sorted(_PRESETS))


def get_preset(name: str) -> dict:
    """Return an independent, complete preset configuration."""

    if not isinstance(name, str) or name not in _PRESETS:
        raise ValueError(f"Unknown preset: {name}")

    return {
        **_DEFAULTS,
        **_PRESETS[name],
    }


def _validate(
    configuration: dict,
    *,
    fonts: Mapping | None = None,
) -> None:
    """Validate a resolved presentation configuration."""

    if fonts is None:
        from textengine import discover_fonts

        fonts = discover_fonts()

    choices = {
        "font": tuple(fonts),
        "border": BORDERS,
        "color": COLORS,
        "align": ("left", "center", "right"),
        "effect": EFFECTS,
        "ink": VALID_INK,
    }

    for key, allowed in choices.items():
        value = configuration[key]

        if not isinstance(value, str) or value not in allowed:
            raise ValueError(
                f"Invalid preset {key}: {value!r}"
            )

    padding = configuration["padding"]

    if type(padding) is not int or padding < 0:
        raise ValueError(
            "Preset padding must be a nonnegative integer"
        )

    delay = configuration["delay"]

    if (
        type(delay) not in (int, float)
        or delay < 0
    ):
        raise ValueError(
            "Preset delay must be finite and nonnegative"
        )

    try:
        finite = math.isfinite(delay)
    except OverflowError:
        finite = False

    if not finite:
        raise ValueError(
            "Preset delay must be finite and nonnegative"
        )


def resolve_preset(
    name: str,
    overrides: Mapping | None = None,
    *,
    fonts: Mapping | None = None,
) -> dict:
    """Resolve a preset with validated explicit overrides."""

    configuration = get_preset(name)

    if overrides is not None:
        if not isinstance(overrides, Mapping):
            raise ValueError(
                "Preset overrides must be a mapping"
            )

        for key, value in overrides.items():
            if key not in _DEFAULTS:
                raise ValueError(
                    f"Unknown preset option: {key}"
                )

            if value is not None:
                configuration[key] = value

    _validate(configuration, fonts=fonts)

    return configuration

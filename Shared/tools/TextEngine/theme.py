"""Read-only ThemeEngine configuration parsing."""

from __future__ import annotations

import os
import re
import sys
from collections.abc import Mapping
from pathlib import Path


REQUIRED_ROLES = (
    "ACCENT",
    "ACCENT_BRIGHT",
    "SUCCESS",
    "WARNING",
    "ERROR",
    "SECONDARY",
    "INFO",
    "TEXT",
    "MUTED",
    "BRIGHT",
)

_KEY_PATTERN = re.compile(r"[A-Z_][A-Z0-9_]*")

_THEME_ID_PATTERN = re.compile(
    r"[a-z0-9]+(?:-[a-z0-9]+)*"
)

_HEX_PATTERN = re.compile(
    r"#[0-9A-Fa-f]{6}"
)


def hex_to_rgb(value: str) -> tuple[int, int, int]:
    """Convert a validated hexadecimal color into RGB."""

    if (
        not isinstance(value, str)
        or not _HEX_PATTERN.fullmatch(value)
    ):
        raise ValueError(
            "Expected a six-digit hexadecimal RGB color"
        )

    return (
        int(value[1:3], 16),
        int(value[3:5], 16),
        int(value[5:7], 16),
    )


def _contains_controls(value: str) -> bool:
    """Identify C0, DEL and C1 control characters."""

    return any(
        ord(character) < 32
        or 0x7f <= ord(character) <= 0x9f
        for character in value
    )


def _parse_value(value: str, number: int) -> str:
    """Remove matching outer quotes without evaluating data."""

    value = value.strip(" \t")

    if not value:
        return value

    if value[0] in "\"'":
        if len(value) < 2 or value[-1] != value[0]:
            raise ValueError(
                f"Line {number}: unmatched quotation mark"
            )

        value = value[1:-1]

    elif value[-1] in "\"'":
        raise ValueError(
            f"Line {number}: unmatched quotation mark"
        )

    if _contains_controls(value):
        raise ValueError(
            f"Line {number}: control character in value"
        )

    return value


def parse_theme(source: str) -> dict[str, str]:
    """Parse ThemeEngine assignments as inert configuration data."""

    if not isinstance(source, str):
        raise ValueError(
            "Theme definition must be text"
        )

    source = source.removeprefix("\ufeff")
    source = source.replace("\r\n", "\n")

    values: dict[str, str] = {}

    for number, raw in enumerate(
        source.split("\n"),
        1,
    ):
        line = raw.strip(" \t")

        if not line or line.startswith("#"):
            continue

        if "=" not in line:
            raise ValueError(
                f"Line {number}: expected KEY=VALUE assignment"
            )

        key, value = line.split("=", 1)
        key = key.strip(" \t")

        if not _KEY_PATTERN.fullmatch(key):
            raise ValueError(
                f"Line {number}: invalid configuration key"
            )

        if key in values:
            raise ValueError(
                f"Line {number}: duplicate key {key}"
            )

        values[key] = _parse_value(value, number)

    identifier = values.get("THEME_ID", "")

    if not _THEME_ID_PATTERN.fullmatch(identifier):
        raise ValueError(
            "Invalid or missing THEME_ID"
        )

    name = values.get("THEME_NAME", "")

    if not name.strip():
        raise ValueError(
            "Missing or empty THEME_NAME"
        )

    for role in REQUIRED_ROLES:
        value = values.get(role, "")

        if not _HEX_PATTERN.fullmatch(value):
            raise ValueError(
                f"Invalid or missing semantic color: {role}"
            )

    return values


def load_theme(path: str | Path) -> dict[str, str]:
    """Load a UTF-8 theme definition without modifying it."""

    path = Path(path)

    # Read bytes explicitly to preserve the parser's
    # control-character and line-ending validation.
    source = path.read_bytes().decode("utf-8-sig")

    values = parse_theme(source)

    if values["THEME_ID"] != path.parent.name:
        raise ValueError(
            "THEME_ID does not match the containing directory"
        )

    return values


def _absolute_path(value: str | None) -> Path | None:
    """Accept only nonempty absolute runtime paths."""

    if not value:
        return None

    if _contains_controls(value):
        return None

    path = Path(value)

    if not path.is_absolute():
        return None

    return path


def discover_theme_roots(
    *,
    platform: str | None = None,
    environ: Mapping[str, str] | None = None,
    home: str | Path | None = None,
) -> tuple[Path, Path] | None:
    """Locate ThemeEngine state and installed data directories."""

    if platform is None:
        platform = sys.platform

    if environ is None:
        environ = os.environ

    if platform == "win32":
        localappdata = _absolute_path(
            environ.get("LOCALAPPDATA")
        )

        if localappdata is None:
            return None

        root = (
            localappdata
            / "Typezero"
            / "ThemeEngine"
        )

        return root, root

    if platform.startswith("linux"):
        if home is None:
            home = Path.home()
        else:
            home = Path(home)

        if not home.is_absolute():
            return None

        config = _absolute_path(
            environ.get("XDG_CONFIG_HOME")
        )

        data = _absolute_path(
            environ.get("XDG_DATA_HOME")
        )

        if config is None:
            config = home / ".config"

        if data is None:
            data = home / ".local" / "share"

        return (
            config / "typezero" / "themeengine",
            data / "typezero" / "themeengine",
        )

    return None


def _contained_path(
    root: Path,
    candidate: Path,
) -> Path:
    """Reject paths resolving outside their runtime directory."""

    resolved_root = root.resolve(strict=True)
    resolved_candidate = candidate.resolve(strict=True)

    if not resolved_candidate.is_relative_to(
        resolved_root
    ):
        raise ValueError(
            "Theme path escapes its runtime directory"
        )

    if not resolved_candidate.is_file():
        raise ValueError(
            "Expected a regular theme configuration file"
        )

    return resolved_candidate


def resolve_theme(
    selection: str = "none",
    *,
    platform: str | None = None,
    environ: Mapping[str, str] | None = None,
    home: str | Path | None = None,
) -> dict[str, str] | None:
    """Resolve an installed theme without modifying runtime state."""

    if not isinstance(selection, str):
        raise ValueError(
            "Theme selection must be text"
        )

    if selection == "none":
        return None

    automatic = selection == "auto"

    if (
        not automatic
        and not _THEME_ID_PATTERN.fullmatch(selection)
    ):
        raise ValueError(
            "Invalid theme identifier"
        )

    try:
        roots = discover_theme_roots(
            platform=platform,
            environ=environ,
            home=home,
        )

        if roots is None:
            raise ValueError(
                "ThemeEngine runtime is unavailable"
            )

        state, data = roots

        if automatic:
            selector = _contained_path(
                state,
                state / "current-theme",
            )

            identifier = selector.read_bytes().decode(
                "utf-8-sig"
            ).strip()

        else:
            identifier = selection

        if not _THEME_ID_PATTERN.fullmatch(identifier):
            raise ValueError(
                "Invalid active theme identifier"
            )

        themes = data / "themes"

        definition = _contained_path(
            data,
            themes / identifier / "theme.conf",
        )

        palette = load_theme(definition)

        if palette["THEME_ID"] != identifier:
            raise ValueError(
                "Resolved theme identifier mismatch"
            )

        return palette

    except (OSError, ValueError, RuntimeError) as error:
        if automatic:
            return None

        raise ValueError(
            f"Unable to resolve theme '{selection}'"
        ) from error

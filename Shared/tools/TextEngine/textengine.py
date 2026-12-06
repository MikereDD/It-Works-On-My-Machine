#!/usr/bin/env python3
"""TextEngine - Typezero terminal typography renderer."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import unicodedata
from pathlib import Path

from configuration import VALID_INK
from presentation import (
    BORDERS,
    COLORS,
    DEFAULT_DELAY,
    DEFAULT_PADDING,
    EFFECTS,
    STATUS_COLORS,
    STATUS_LEVELS,
    format_status,
    frame,
    present,
)

from presets import list_presets, resolve_preset
from theme import REQUIRED_ROLES, resolve_theme


VERSION = "0.4.0"
ROOT = Path(__file__).resolve().parent
FONT_DIR = ROOT / "fonts"

Glyph = tuple[str, ...]



class Font(dict[str, Glyph]):
    """Glyph mapping with font-specific rendering metadata."""

    def __init__(
        self,
        glyphs: dict[str, Glyph],
        *,
        name: str,
        kind: str,
        height: int,
        spacing: int,
    ) -> None:
        super().__init__(glyphs)
        self.name = name
        self.kind = kind
        self.height = height
        self.spacing = spacing

    def glyph(self, character: str) -> Glyph:
        if character in self:
            return self[character]

        return self.get(character.upper(), self["?"])

    def glyph_width(self, character: str) -> int:
        return len(self.glyph(character)[0])

    def measure(self, text: str) -> int:
        if not text:
            return 0

        return (
            sum(self.glyph_width(char) for char in text)
            + self.spacing * (len(text) - 1)
        )


def validate_glyphs(
    glyphs: dict[str, Glyph],
    height: int,
    kind: str,
) -> None:
    if "?" not in glyphs:
        raise ValueError("Font has no fallback glyph")

    if " " not in glyphs:
        raise ValueError("Font has no space glyph")

    for character, rows in glyphs.items():
        if len(character) != 1 or not character.isprintable():
            raise ValueError("Invalid glyph character")

        if len(rows) != height:
            raise ValueError(
                f"Invalid height for glyph {character!r}"
            )

        if not rows[0]:
            raise ValueError(
                f"Empty glyph {character!r}"
            )

        width = len(rows[0])

        if any(len(row) != width for row in rows):
            raise ValueError(
                f"Inconsistent width for glyph {character!r}"
            )

        if kind == "bitmap":
            if any(set(row) - {"0", "1"} for row in rows):
                raise ValueError(
                    f"Invalid bitmap for glyph {character!r}"
                )

        elif kind == "literal":
            for row in rows:
                for cell in row:
                    if (
                        not cell.isprintable()
                        or unicodedata.category(cell).startswith("M")
                        or unicodedata.east_asian_width(cell)
                        in {"W", "F"}
                    ):
                        raise ValueError(
                            f"Unsupported literal cell: {cell!r}"
                        )


def load_bitmap_font(path: Path) -> Font:
    glyphs: dict[str, Glyph] = {}

    for number, line in enumerate(
        path.read_text(encoding="utf-8-sig").splitlines(), 1
    ):
        if not line.strip():
            continue

        parts = line.split()

        if len(parts) != 6:
            raise ValueError(f"Invalid glyph at line {number}")

        character, *rows = parts

        if len(character) != 1:
            raise ValueError(f"Invalid character at line {number}")

        if character in glyphs:
            raise ValueError(f"Duplicate glyph at line {number}")

        if any(
            len(row) != 5 or set(row) - {"0", "1"}
            for row in rows
        ):
            raise ValueError(f"Invalid bitmap at line {number}")

        glyphs[character] = tuple(rows)

    glyphs[" "] = ("00000",) * 5

    validate_glyphs(glyphs, 5, "bitmap")

    return Font(
        glyphs,
        name=path.stem,
        kind="bitmap",
        height=5,
        spacing=1,
    )


def reject_duplicate_keys(pairs):
    result = {}

    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key!r}")

        result[key] = value

    return result


def load_json_font(path: Path) -> Font:
    definition = json.loads(
        path.read_text(encoding="utf-8-sig"),
        object_pairs_hook=reject_duplicate_keys,
    )

    if not isinstance(definition, dict):
        raise ValueError("Invalid font definition")

    name = definition.get("name")
    kind = definition.get("format")
    height = definition.get("height")
    spacing = definition.get("spacing")
    raw_glyphs = definition.get("glyphs")

    if not isinstance(name, str) or not name.strip():
        raise ValueError("Invalid font name")

    if kind not in ("bitmap", "literal"):
        raise ValueError("Unsupported font format")

    if type(height) is not int or height < 1:
        raise ValueError("Invalid font height")

    if type(spacing) is not int or spacing < 0:
        raise ValueError("Invalid font spacing")

    if not isinstance(raw_glyphs, dict):
        raise ValueError("Invalid glyph mapping")

    glyphs: dict[str, Glyph] = {}

    for character, rows in raw_glyphs.items():
        if not isinstance(rows, list) or not all(
            isinstance(row, str) for row in rows
        ):
            raise ValueError(
                f"Invalid rows for glyph {character!r}"
            )

        glyphs[character] = tuple(rows)

    validate_glyphs(glyphs, height, kind)

    return Font(
        glyphs,
        name=name,
        kind=kind,
        height=height,
        spacing=spacing,
    )


def load_font(path: Path) -> Font:
    path = Path(path)

    if path.suffix.lower() == ".json":
        return load_json_font(path)

    if path.suffix.lower() == ".txt":
        return load_bitmap_font(path)

    raise ValueError("Unsupported font file type")


def discover_fonts(directory: Path = FONT_DIR) -> dict[str, Path]:
    fonts: dict[str, Path] = {}

    for path in sorted(directory.iterdir()):
        if not path.is_file():
            continue

        if path.suffix.lower() not in {".txt", ".json"}:
            continue

        name = path.stem

        if not re.fullmatch(r"[a-zA-Z0-9_-]+", name):
            continue

        if name in fonts:
            raise ValueError(f"Duplicate font name: {name}")

        fonts[name] = path

    return fonts


def render_line(
    text: str,
    font: Font,
    ink: str = "#",
) -> list[str]:
    glyphs = [font.glyph(character) for character in text]
    separator = " " * font.spacing
    rows = []

    for index in range(font.height):
        parts = []

        for glyph in glyphs:
            row = glyph[index]

            if font.kind == "bitmap":
                row = row.replace("0", " ").replace("1", ink)

            parts.append(row)

        rows.append(separator.join(parts).rstrip())

    return rows


def split_long_word(
    word: str,
    font: Font,
    width: int,
) -> list[str]:
    chunks = []
    current = ""

    for character in word:
        if font.glyph_width(character) > width:
            raise ValueError(
                f"Glyph {character!r} exceeds available width"
            )

        candidate = current + character

        if current and font.measure(candidate) > width:
            chunks.append(current)
            current = character
        else:
            current = candidate

    if current:
        chunks.append(current)

    return chunks


def wrap_line(
    line: str,
    font: Font,
    width: int,
) -> list[str]:
    """Wrap text while retaining significant whitespace."""

    if width < 1:
        raise ValueError("Width must be positive")

    line = line.expandtabs(4).rstrip()

    if not line:
        return []

    chunks = []
    current = ""
    pending = ""
    first_word = True

    for token in re.findall(r"\s+|\S+", line):
        if token.isspace():
            pending += " " * len(token)
            continue

        word = token

        if font.measure(word) > width:
            if current:
                chunks.append(current)
                current = ""

            parts = split_long_word(word, font, width)
            chunks.extend(parts[:-1])
            current = parts[-1]

        else:
            if first_word:
                indentation = pending

                while indentation and (
                    font.measure(indentation + word) > width
                ):
                    indentation = indentation[:-1]

                current = indentation + word

            elif current:
                candidate = current + pending + word

                if font.measure(candidate) <= width:
                    current = candidate
                else:
                    chunks.append(current)
                    current = word

            else:
                current = word

        pending = ""
        first_word = False

    if current:
        chunks.append(current)

    return chunks


def render(
    text: str,
    font: Font,
    width: int = 80,
    align: str = "left",
    ink: str = "#",
) -> str:
    if width < 1:
        raise ValueError("Width must be positive")

    if align not in {"left", "center", "right"}:
        raise ValueError("Invalid alignment")

    if ink not in VALID_INK:
        raise ValueError("Invalid ink character")

    blocks = []

    for line in text.splitlines():
        line = line.expandtabs(4)

        if not line.strip():
            blocks.append("")
            continue

        for chunk in wrap_line(line, font, width):
            rows = render_line(chunk, font, ink)
            block_width = font.measure(chunk)

            if align == "center":
                padding = (width - block_width) // 2
            elif align == "right":
                padding = width - block_width
            else:
                padding = 0

            blocks.append(
                "\n".join(
                    " " * padding + row if row else ""
                    for row in rows
                )
            )

    return "\n\n".join(blocks)


_THEMED_PRESET_COLORS = {
    "plain": "none",
    "banner": "accent",
    "classic": "none",
    "success": "success",
    "warning": "warning",
    "error": "error",
    "dramatic": "secondary",
    "motd": "accent",
}

_THEMED_STATUS_COLORS = {
    "info": "info",
    "ok": "success",
    "warn": "warning",
    "fail": "error",
    "debug": "secondary",
}


def _show_theme_info(selection: str) -> None:
    """Display theme information without terminal escapes."""

    if selection == "none":
        print("Theme mode: standalone")
        print("Color mode: ANSI")
        return

    palette = resolve_theme(selection)

    if palette is None:
        print("Theme mode: automatic fallback")
        print("Color mode: ANSI")
        return

    print(f"Theme ID:   {palette['THEME_ID']}")
    print(f"Theme name: {palette['THEME_NAME']}")
    print("Color mode: semantic RGB")
    print()

    for role in REQUIRED_ROLES:
        print(f"{role:<16} {palette[role]}")


def main(argv: list[str] | None = None) -> int:
    try:
        fonts = discover_fonts()
    except (OSError, ValueError) as error:
        print(f"TextEngine: {error}", file=sys.stderr)
        return 1

    parser = argparse.ArgumentParser(
        description="Typezero TextEngine ASCII typography renderer."
    )

    source = parser.add_mutually_exclusive_group()

    source.add_argument("--text", help="Text to render")
    source.add_argument("--file", type=Path, help="UTF-8 text file")

    parser.add_argument(
        "--font",
        default=None,
        choices=sorted(fonts),
    )

    parser.add_argument(
        "--width",
        type=int,
        default=shutil.get_terminal_size((80, 24)).columns,
    )

    parser.add_argument(
        "--align",
        choices=["left", "center", "right"],
        default=None,
    )

    parser.add_argument(
        "--ink",
        choices=sorted(VALID_INK),
        default=None,
    )

    parser.add_argument(
        "--effect",
        choices=EFFECTS,
        default=None,
        help="Presentation effect (default: static)",
    )

    parser.add_argument(
        "--delay",
        type=float,
        default=None,
        help="Animation delay in seconds (default: 0.05)",
    )
    parser.add_argument(
        "--color",
        choices=COLORS,
        default=None,
        help=(
            "ANSI or semantic text color "
            "(default: none; automatic for status and presets)"
        ),
    )

    parser.add_argument(
        "--border",
        choices=BORDERS,
        default=None,
        help="Decorative border (default: none)",
    )

    parser.add_argument(
        "--padding",
        type=int,
        default=None,
        help="Horizontal border padding (default: 2)",
    )

    parser.add_argument(
        "--status",
        choices=STATUS_LEVELS,
        help="Render an ordinary status message instead of typography",
    )

    parser.add_argument(
        "--timestamp",
        action="store_true",
        help="Include a local timestamp in status output",
    )

    parser.add_argument(
        "--utc",
        action="store_true",
        help="Include a UTC timestamp in status output",
    )

    parser.add_argument(
        "--preset",
        choices=list_presets(),
        help="Apply a named typography presentation preset",
    )

    parser.add_argument(
        "--list-presets",
        action="store_true",
        help="List available presentation presets",
    )

    parser.add_argument("--list-fonts", action="store_true")
    parser.add_argument("--version", action="version", version=VERSION)

    parser.add_argument(
        "--theme",
        default=None,
        metavar="MODE",
        help=(
            "Theme selection: none (default), auto, "
            "or an installed theme ID"
        ),
    )

    parser.add_argument(
        "--theme-info",
        action="store_true",
        help="Inspect a theme without rendering text",
    )

    args = parser.parse_args(argv)

    if args.theme_info:
        if (
            args.text is not None
            or args.file is not None
            or args.status is not None
            or args.preset is not None
            or args.list_fonts
            or args.list_presets
            or args.timestamp
            or args.utc
        ):
            parser.error(
                "--theme-info cannot be combined with "
                "text sources, status, presets, timestamps "
                "or listing options"
            )

        try:
            selection = (
                args.theme
                if args.theme is not None
                else "auto"
            )

            _show_theme_info(selection)
            return 0

        except (OSError, ValueError, UnicodeError) as error:
            print(f"TextEngine: {error}", file=sys.stderr)
            return 1

    if args.list_presets:
        for name in list_presets():
            print(name)
        return 0

    if args.list_fonts:
        for name in sorted(fonts):
            print(name)
        return 0

    try:
        # Keep explicit color overrides separate from
        # values supplied by the preset registry.
        explicit_color = args.color is not None

        selection = (
            args.theme
            if args.theme is not None
            else "none"
        )

        themed = selection != "none"

        palette = (
            resolve_theme(selection)
            if themed
            else None
        )

        # Preserve the exact legacy presenter call when
        # theme integration is not requested.
        theme_options = (
            {"palette": palette}
            if themed
            else {}
        )

        if args.file is not None:
            text = args.file.read_text(encoding="utf-8-sig")
        elif args.text is not None:
            text = args.text
        else:
            parser.error("Specify --text or --file")

        if args.status is not None and args.preset is not None:
            raise ValueError(
                "Cannot combine --status with --preset"
            )

        if args.status is None:
            keys = (
                "font",
                "border",
                "color",
                "align",
                "effect",
                "delay",
                "padding",
                "ink",
            )

            overrides = {
                key: getattr(args, key)
                for key in keys
            }

            configuration = resolve_preset(
                args.preset or "plain",
                overrides,
                fonts=fonts,
            )

            for key, value in configuration.items():
                setattr(args, key, value)

            if themed and not explicit_color:
                args.color = _THEMED_PRESET_COLORS[
                    args.preset or "plain"
                ]

        else:
            # Status mode retains the original presentation
            # defaults without replacing automatic colors.
            if args.border is None:
                args.border = "none"

            if args.effect is None:
                args.effect = "static"

            if args.delay is None:
                args.delay = DEFAULT_DELAY

            if args.padding is None:
                args.padding = DEFAULT_PADDING

        if args.status is None and (args.timestamp or args.utc):
            raise ValueError(
                "Timestamp options require --status"
            )

        if args.status is not None:
            if args.border != "none":
                raise ValueError(
                    "Decorative borders are not supported in status mode"
                )

            if args.padding < 0:
                raise ValueError(
                    "Padding must be a nonnegative integer"
                )

            result = format_status(
                text,
                level=args.status,
                timestamp=args.timestamp,
                utc=args.utc,
            )

            status_colors = (
                _THEMED_STATUS_COLORS
                if themed
                else STATUS_COLORS
            )

            status_color = (
                args.color
                if explicit_color
                else status_colors[args.status]
            )

            present(
                result,
                effect=args.effect,
                delay=args.delay,
                color=status_color,
                **theme_options,
            )

            return 0

        if args.font not in fonts:
            raise ValueError(f"Font unavailable: {args.font}")

        font = load_font(fonts[args.font])

        if args.padding < 0:
            raise ValueError(
                "Padding must be a nonnegative integer"
            )

        content_width = args.width

        if args.border != "none":
            content_width -= 2 * args.padding + 2

        if content_width < 1:
            raise ValueError(
                "Insufficient width for the selected border and padding"
            )

        result = render(
            text,
            font,
            width=content_width,
            align=args.align,
            ink=args.ink,
        )

        frame_width = (
            content_width
            if args.border != "none"
            and args.align in {"center", "right"}
            else None
        )

        result = frame(
            result,
            border=args.border,
            padding=args.padding,
            width=frame_width,
        )

        present(
            result,
            effect=args.effect,
            delay=args.delay,
            color=args.color if args.color is not None else "none",
            **theme_options,
        )
        return 0

    except (OSError, ValueError, UnicodeError) as error:
        print(f"TextEngine: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        raise SystemExit(130)

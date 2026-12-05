#!/usr/bin/env python3
"""TextEngine - Typezero terminal typography renderer."""

from __future__ import annotations

import argparse
import shutil
import sys
import textwrap
from pathlib import Path

VERSION = "0.1.0"
ROOT = Path(__file__).resolve().parent
FONT_DIR = ROOT / "fonts"

Glyph = tuple[str, ...]
Font = dict[str, Glyph]


def load_font(path: Path) -> Font:
    glyphs: Font = {}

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

    if "?" not in glyphs:
        raise ValueError("Font has no fallback glyph")

    glyphs[" "] = ("00000",) * 5

    return glyphs


def render_line(
    text: str,
    font: Font,
    ink: str = "#",
) -> list[str]:
    glyphs = []

    for character in text:
        glyph = font.get(character)

        if glyph is None:
            glyph = font.get(character.upper(), font["?"])

        glyphs.append(glyph)

    rows = []

    for index in range(5):
        row = " ".join(
            glyph[index].replace("0", " ").replace("1", ink)
            for glyph in glyphs
        )

        rows.append(row.rstrip())

    return rows


def render(
    text: str,
    font: Font,
    width: int = 80,
    align: str = "left",
    ink: str = "#",
) -> str:
    if width < 5:
        raise ValueError("Width must be at least 5 columns")

    if align not in {"left", "center", "right"}:
        raise ValueError("Invalid alignment")

    if ink not in {"#", "*", "@", "+", "█"}:
        raise ValueError("Invalid ink character")

    capacity = (width + 1) // 6
    blocks = []

    for line in text.splitlines():
        line = line.expandtabs(4)

        if not line.strip():
            blocks.append("")
            continue

        chunks = textwrap.wrap(
            line,
            width=capacity,
            expand_tabs=False,
            replace_whitespace=False,
            drop_whitespace=True,
            break_long_words=True,
            break_on_hyphens=False,
        )

        for chunk in chunks:
            rows = render_line(chunk, font, ink)

            block_width = len(chunk) * 6 - 1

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


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Typezero TextEngine ASCII typography renderer."
    )

    source = parser.add_mutually_exclusive_group()

    source.add_argument("--text", help="Text to render")
    source.add_argument("--file", type=Path, help="UTF-8 text file")

    parser.add_argument(
        "--font",
        default="block",
        choices=["block"],
    )

    parser.add_argument(
        "--width",
        type=int,
        default=shutil.get_terminal_size((80, 24)).columns,
    )

    parser.add_argument(
        "--align",
        choices=["left", "center", "right"],
        default="left",
    )

    parser.add_argument(
        "--ink",
        choices=["#", "*", "@", "+", "█"],
        default="#",
    )

    parser.add_argument("--list-fonts", action="store_true")
    parser.add_argument("--version", action="version", version=VERSION)

    args = parser.parse_args(argv)

    if args.list_fonts:
        print("block")
        return 0

    try:
        if args.file is not None:
            text = args.file.read_text(encoding="utf-8-sig")
        elif args.text is not None:
            text = args.text
        else:
            parser.error("Specify --text or --file")

        font = load_font(FONT_DIR / f"{args.font}.txt")

        result = render(
            text,
            font,
            width=args.width,
            align=args.align,
            ink=args.ink,
        )

        print(result)
        return 0

    except (OSError, ValueError, UnicodeError) as error:
        print(f"TextEngine: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

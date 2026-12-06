"""Acceptance tests for ThemeEngine configuration parsing."""

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from theme import (
    REQUIRED_ROLES,
    parse_theme,
    load_theme,
    hex_to_rgb,
)


ROLES = {
    "ACCENT": "#81A1C1",
    "ACCENT_BRIGHT": "#88C0D0",
    "SUCCESS": "#A3BE8C",
    "WARNING": "#EBCB8B",
    "ERROR": "#BF616A",
    "SECONDARY": "#B48EAD",
    "INFO": "#8FBCBB",
    "TEXT": "#D8DEE9",
    "MUTED": "#4C566A",
    "BRIGHT": "#ECEFF4",
}


def fixture():
    values = [
        "THEME_ID=nord",
        'THEME_NAME="Nord"',
    ]

    values.extend(
        f"{key}={value}"
        for key, value in ROLES.items()
    )

    return "\n".join(values) + "\n"


class ThemeParserTests(unittest.TestCase):

    def test_required_roles(self):
        self.assertEqual(
            set(REQUIRED_ROLES),
            set(ROLES),
        )

    def test_valid_definition(self):
        result = parse_theme(fixture())

        self.assertEqual(result["THEME_ID"], "nord")
        self.assertEqual(result["THEME_NAME"], "Nord")

        for key, value in ROLES.items():
            self.assertEqual(result[key], value)

    def test_blank_lines_and_comments(self):
        result = parse_theme(
            "# Theme definition\n\n"
            + fixture()
            + "\n   # Comment\n"
        )

        self.assertEqual(result["ACCENT"], "#81A1C1")

    def test_hex_value_is_not_comment(self):
        result = parse_theme(fixture())

        self.assertEqual(result["ERROR"], "#BF616A")

    def test_assignment_whitespace(self):
        source = fixture().replace(
            "ACCENT=#81A1C1",
            "  ACCENT = #81A1C1  ",
        )

        result = parse_theme(source)

        self.assertEqual(result["ACCENT"], "#81A1C1")

    def test_double_quoted_display_name(self):
        source = fixture().replace(
            'THEME_NAME="Nord"',
            'THEME_NAME="Nord Custom Theme"',
        )

        self.assertEqual(
            parse_theme(source)["THEME_NAME"],
            "Nord Custom Theme",
        )

    def test_single_quoted_display_name(self):
        source = fixture().replace(
            'THEME_NAME="Nord"',
            "THEME_NAME='Nord Custom Theme'",
        )

        self.assertEqual(
            parse_theme(source)["THEME_NAME"],
            "Nord Custom Theme",
        )

    def test_apostrophe_in_display_name(self):
        source = fixture().replace(
            'THEME_NAME="Nord"',
            'THEME_NAME="Dusty\'s Pink AF Theme"',
        )

        self.assertEqual(
            parse_theme(source)["THEME_NAME"],
            "Dusty's Pink AF Theme",
        )

    def test_quoted_color(self):
        source = fixture().replace(
            "ACCENT=#81A1C1",
            'ACCENT="#81A1C1"',
        )

        self.assertEqual(
            parse_theme(source)["ACCENT"],
            "#81A1C1",
        )

    def test_lowercase_hex_accepted(self):
        source = fixture().replace(
            "#81A1C1",
            "#81a1c1",
        )

        self.assertEqual(
            parse_theme(source)["ACCENT"].upper(),
            "#81A1C1",
        )

    def test_unknown_metadata_preserved(self):
        source = fixture() + (
            'FONT_FAMILY="JetBrainsMono Nerd Font"\n'
            'XFT_FONT="Example:style=Medium:size=11"\n'
            "BAR_HEIGHT=32\n"
        )

        result = parse_theme(source)

        self.assertEqual(
            result["FONT_FAMILY"],
            "JetBrainsMono Nerd Font",
        )

        self.assertEqual(
            result["XFT_FONT"],
            "Example:style=Medium:size=11",
        )

        self.assertEqual(result["BAR_HEIGHT"], "32")

    def test_duplicate_key_rejected(self):
        with self.assertRaises(ValueError):
            parse_theme(
                fixture() + "ACCENT=#FFFFFF\n"
            )

    def test_duplicate_metadata_rejected(self):
        with self.assertRaises(ValueError):
            parse_theme(
                fixture() + "BAR_HEIGHT=32\nBAR_HEIGHT=40\n"
            )

    def test_missing_assignment_rejected(self):
        with self.assertRaises(ValueError):
            parse_theme(
                fixture() + "Invalid definition\n"
            )

    def test_invalid_key_rejected(self):
        for key in ("", "BAD KEY", "BAD-KEY", "1INVALID"):
            with self.subTest(key=key):
                with self.assertRaises(ValueError):
                    parse_theme(
                        fixture() + f"{key}=value\n"
                    )

    def test_missing_theme_identifier_rejected(self):
        with self.assertRaises(ValueError):
            parse_theme(
                fixture().replace("THEME_ID=nord\n", "")
            )

    def test_invalid_theme_identifiers_rejected(self):
        for identifier in (
            "",
            "../nord",
            "themes/nord",
            "themes\\nord",
            "/nord",
            "Nord",
            "nord theme",
            ".",
            "..",
            "-nord",
            "nord-",
        ):
            with self.subTest(identifier=identifier):
                with self.assertRaises(ValueError):
                    parse_theme(
                        fixture().replace(
                            "THEME_ID=nord",
                            f"THEME_ID={identifier}",
                        )
                    )

    def test_missing_display_name_rejected(self):
        with self.assertRaises(ValueError):
            parse_theme(
                fixture().replace(
                    'THEME_NAME="Nord"\n',
                    "",
                )
            )

    def test_empty_display_name_rejected(self):
        with self.assertRaises(ValueError):
            parse_theme(
                fixture().replace(
                    'THEME_NAME="Nord"',
                    'THEME_NAME=""',
                )
            )

    def test_unmatched_quote_rejected(self):
        with self.assertRaises(ValueError):
            parse_theme(
                fixture().replace(
                    'THEME_NAME="Nord"',
                    'THEME_NAME="Nord',
                )
            )

    def test_missing_required_roles_rejected(self):
        for role, value in ROLES.items():
            with self.subTest(role=role):
                with self.assertRaises(ValueError):
                    parse_theme(
                        fixture().replace(
                            f"{role}={value}\n",
                            "",
                        )
                    )

    def test_invalid_colors_rejected(self):
        for color in (
            "",
            "red",
            "#123",
            "#12345678",
            "#GGGGGG",
            "#12345Z",
            "123456",
            "#123456 # comment",
            "\x1b[31m",
        ):
            with self.subTest(color=color):
                with self.assertRaises(ValueError):
                    parse_theme(
                        fixture().replace(
                            "#81A1C1",
                            color,
                        )
                    )

    def test_unicode_display_name_preserved(self):
        result = parse_theme(
            fixture().replace(
                'THEME_NAME="Nord"',
                'THEME_NAME="Typezer\u2205 Nord"',
            )
        )

        self.assertEqual(
            result["THEME_NAME"],
            "Typezer\u2205 Nord",
        )

    def test_control_character_in_name_rejected(self):
        with self.assertRaises(ValueError):
            parse_theme(
                fixture().replace(
                    'THEME_NAME="Nord"',
                    'THEME_NAME="Nord\x1b"',
                )
            )

    def test_metadata_is_data_not_executable(self):
        literal = "$(example-command)"

        result = parse_theme(
            fixture() + f'CUSTOM="{literal}"\n'
        )

        self.assertEqual(result["CUSTOM"], literal)

    def test_windows_line_endings(self):
        result = parse_theme(
            fixture().replace("\n", "\r\n")
        )

        self.assertEqual(result["THEME_ID"], "nord")

    def test_parse_returns_independent_dictionary(self):
        first = parse_theme(fixture())
        first["ACCENT"] = "#FFFFFF"

        second = parse_theme(fixture())

        self.assertEqual(second["ACCENT"], "#81A1C1")

    def test_load_theme_file(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory) / "nord"
            folder.mkdir()

            path = folder / "theme.conf"
            path.write_text(fixture(), encoding="utf-8")

            result = load_theme(path)

            self.assertEqual(result["THEME_ID"], "nord")

    def test_utf8_bom_supported(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory) / "nord"
            folder.mkdir()

            path = folder / "theme.conf"

            path.write_text(
                fixture(),
                encoding="utf-8-sig",
            )

            result = load_theme(path)

            self.assertEqual(result["ACCENT"], "#81A1C1")

    def test_load_theme_rejects_directory_id_mismatch(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory) / "different-theme"
            folder.mkdir()

            path = folder / "theme.conf"
            path.write_text(fixture(), encoding="utf-8")

            with self.assertRaises(ValueError):
                load_theme(path)

    def test_missing_file_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "nord" / "theme.conf"

            with self.assertRaises(OSError):
                load_theme(path)

    def test_invalid_utf8_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory) / "nord"
            folder.mkdir()

            path = folder / "theme.conf"
            path.write_bytes(b"\xff\xfe\xff")

            with self.assertRaises(UnicodeError):
                load_theme(path)

    def test_loading_preserves_file_contents(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory) / "nord"
            folder.mkdir()

            path = folder / "theme.conf"
            path.write_text(fixture(), encoding="utf-8")

            original = path.read_bytes()

            load_theme(path)

            self.assertEqual(
                path.read_bytes(),
                original,
            )

    def test_hex_to_rgb(self):
        self.assertEqual(
            hex_to_rgb("#81A1C1"),
            (129, 161, 193),
        )

    def test_hex_to_rgb_boundaries(self):
        self.assertEqual(
            hex_to_rgb("#000000"),
            (0, 0, 0),
        )

        self.assertEqual(
            hex_to_rgb("#FFFFFF"),
            (255, 255, 255),
        )

    def test_hex_to_rgb_lowercase(self):
        self.assertEqual(
            hex_to_rgb("#abcdef"),
            (171, 205, 239),
        )

    def test_hex_to_rgb_invalid_values(self):
        for color in (
            "",
            "#123",
            "#12345678",
            "#GGGGGG",
            "123456",
            "\x1b[31m",
        ):
            with self.subTest(color=color):
                with self.assertRaises(ValueError):
                    hex_to_rgb(color)

    def test_all_repository_themes(self):
        repository = ROOT.parents[2]
        themes = repository / "ThemeEngine" / "themes"

        paths = sorted(themes.glob("*/theme.conf"))

        self.assertGreaterEqual(len(paths), 11)

        for path in paths:
            with self.subTest(theme=path.parent.name):
                result = load_theme(path)

                self.assertEqual(
                    result["THEME_ID"],
                    path.parent.name,
                )

                for role in REQUIRED_ROLES:
                    rgb = hex_to_rgb(result[role])

                    self.assertEqual(len(rgb), 3)

                    for component in rgb:
                        self.assertGreaterEqual(component, 0)
                        self.assertLessEqual(component, 255)


if __name__ == "__main__":
    unittest.main()

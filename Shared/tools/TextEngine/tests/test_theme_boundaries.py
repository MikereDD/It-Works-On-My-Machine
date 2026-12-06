"""Filesystem boundary tests for ThemeEngine resolution."""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from test_theme_parser import fixture
from theme import discover_theme_roots, resolve_theme


class ThemeBoundaryTests(unittest.TestCase):

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)

        self.root = Path(temporary.name)
        self.local = self.root / "LocalAppData"
        self.runtime = (
            self.local / "Typezero" / "ThemeEngine"
        )

        self.runtime.mkdir(parents=True)

        self.selector = self.runtime / "current-theme"

        self.definition = (
            self.runtime / "themes"
            / "nord" / "theme.conf"
        )

        self.definition.parent.mkdir(parents=True)

        self.definition.write_text(
            fixture(),
            encoding="utf-8",
        )

        self.selector.write_text(
            "nord\n",
            encoding="utf-8",
        )

        self.environment = {
            "LOCALAPPDATA": str(self.local),
        }

    def resolve(self, selection="auto"):
        return resolve_theme(
            selection,
            platform="win32",
            environ=self.environment,
        )

    def link(self, path, target, directory=False):
        try:
            path.symlink_to(
                target,
                target_is_directory=directory,
            )
        except (OSError, NotImplementedError) as error:
            self.skipTest(
                f"Symbolic links unavailable: {error}"
            )

    def external_definition(self):
        path = (
            self.root / "outside"
            / "nord" / "theme.conf"
        )

        path.parent.mkdir(parents=True)

        path.write_text(
            fixture(),
            encoding="utf-8",
        )

        return path

    def test_normal_definition_positive_control(self):
        self.assertEqual(
            self.resolve()["THEME_ID"],
            "nord",
        )

    def test_external_definition_link_auto(self):
        target = self.external_definition()

        self.definition.unlink()

        self.link(self.definition, target)

        self.assertIsNone(self.resolve())

    def test_external_definition_link_explicit(self):
        target = self.external_definition()

        self.definition.unlink()

        self.link(self.definition, target)

        with self.assertRaises(ValueError):
            self.resolve("nord")

    def test_external_theme_directory_link(self):
        target = self.external_definition()

        self.definition.unlink()
        self.definition.parent.rmdir()

        self.link(
            self.definition.parent,
            target.parent,
            directory=True,
        )

        self.assertIsNone(self.resolve())

        with self.assertRaises(ValueError):
            self.resolve("nord")

    def test_external_selector_link(self):
        target = self.root / "external-selector"

        target.write_text(
            "nord\n",
            encoding="utf-8",
        )

        self.selector.unlink()

        self.link(self.selector, target)

        self.assertIsNone(self.resolve())

        # Explicit selection does not consult the selector.
        self.assertEqual(
            self.resolve("nord")["THEME_ID"],
            "nord",
        )

    def test_internal_selector_link_allowed(self):
        target = self.runtime / "selector-data"

        self.selector.rename(target)

        self.link(self.selector, target)

        self.assertEqual(
            self.resolve()["THEME_ID"],
            "nord",
        )

    def test_broken_definition_link(self):
        self.definition.unlink()

        target = (
            self.root / "missing"
            / "theme.conf"
        )

        self.link(self.definition, target)

        self.assertIsNone(self.resolve())

        with self.assertRaises(ValueError):
            self.resolve("nord")

    def test_selector_link_cycle(self):
        self.selector.unlink()

        self.link(self.selector, self.selector)

        self.assertIsNone(self.resolve())

    def test_definition_is_directory(self):
        self.definition.unlink()
        self.definition.mkdir()

        self.assertIsNone(self.resolve())

        with self.assertRaises(ValueError):
            self.resolve("nord")

    def test_selector_is_directory(self):
        self.selector.unlink()
        self.selector.mkdir()

        self.assertIsNone(self.resolve())

    def test_windows_control_character_path(self):
        for character in ("\x00", "\x1b", "\n"):
            with self.subTest(character=repr(character)):
                result = discover_theme_roots(
                    platform="win32",
                    environ={
                        "LOCALAPPDATA":
                            str(self.local) + character,
                    },
                )

                self.assertIsNone(result)

    def test_linux_invalid_xdg_paths(self):
        home = self.root / "home"

        for character in ("\x00", "\x1b", "\n"):
            with self.subTest(character=repr(character)):
                state, data = discover_theme_roots(
                    platform="linux",
                    environ={
                        "XDG_CONFIG_HOME":
                            str(self.root) + character,
                        "XDG_DATA_HOME":
                            str(self.root) + character,
                    },
                    home=home,
                )

                self.assertEqual(
                    state,
                    home / ".config/typezero/themeengine",
                )

                self.assertEqual(
                    data,
                    home / ".local/share/typezero/themeengine",
                )

    def test_relative_linux_home_rejected(self):
        self.assertIsNone(
            discover_theme_roots(
                platform="linux",
                environ={},
                home="relative-home",
            )
        )

    def test_non_string_selection_rejected(self):
        for selection in (None, 42, True, [], {}):
            with self.subTest(selection=selection):
                with self.assertRaises(ValueError):
                    self.resolve(selection)

    def test_invalid_definition_utf8_auto(self):
        self.definition.write_bytes(b"\xff\xfe\xff")

        self.assertIsNone(self.resolve())

    def test_invalid_definition_utf8_explicit(self):
        self.definition.write_bytes(b"\xff\xfe\xff")

        with self.assertRaises(ValueError):
            self.resolve("nord")

    def test_none_does_not_read_configuration(self):
        with patch(
            "theme.load_theme",
            side_effect=AssertionError(
                "Unexpected configuration access"
            ),
        ):
            self.assertIsNone(self.resolve("none"))

    def test_invalid_identifier_does_not_load_file(self):
        with patch(
            "theme.load_theme",
            side_effect=AssertionError(
                "Unexpected configuration access"
            ),
        ):
            with self.assertRaises(ValueError):
                self.resolve("../nord")

    def test_missing_runtime_not_created(self):
        missing = self.root / "missing-runtime"

        self.assertIsNone(
            resolve_theme(
                "auto",
                platform="win32",
                environ={"LOCALAPPDATA": str(missing)},
            )
        )

        self.assertFalse(missing.exists())

    def test_generated_scripts_are_not_consumed(self):
        generated = self.runtime / "current.ps1"

        generated.write_text(
            "This is not a valid PowerShell script.",
            encoding="utf-8",
        )

        shell = self.runtime / "current.sh"

        shell.write_text(
            "This is not a valid shell script.",
            encoding="utf-8",
        )

        before = {
            path: path.read_bytes()
            for path in (
                generated,
                shell,
                self.definition,
                self.selector,
            )
        }

        self.assertEqual(
            self.resolve()["THEME_ID"],
            "nord",
        )

        for path, content in before.items():
            self.assertEqual(
                path.read_bytes(),
                content,
            )


if __name__ == "__main__":
    unittest.main()

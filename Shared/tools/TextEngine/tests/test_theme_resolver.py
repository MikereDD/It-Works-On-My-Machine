"""Acceptance tests for ThemeEngine runtime discovery."""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from test_theme_parser import fixture

from theme import (
    discover_theme_roots,
    resolve_theme,
)


class ThemeResolverTests(unittest.TestCase):

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)

        self.root = Path(self.temporary.name)
        self.home = self.root / "home"
        self.home.mkdir()

        self.localappdata = self.root / "LocalAppData"

        self.environment = {
            "LOCALAPPDATA": str(self.localappdata),
        }

        self.state = (
            self.localappdata
            / "Typezero"
            / "ThemeEngine"
        )

        self.data = self.state
        self.state.mkdir(parents=True)

    def install(self, identifier="nord"):
        folder = self.data / "themes" / identifier
        folder.mkdir(parents=True, exist_ok=True)

        source = fixture().replace(
            "THEME_ID=nord",
            f"THEME_ID={identifier}",
        ).replace(
            'THEME_NAME="Nord"',
            f'THEME_NAME="{identifier.title()}"',
        )

        path = folder / "theme.conf"
        path.write_text(source, encoding="utf-8")

        return path

    def select(self, identifier):
        self.state.mkdir(parents=True, exist_ok=True)

        (self.state / "current-theme").write_text(
            identifier + "\n",
            encoding="utf-8",
        )

    def resolve(self, selection):
        return resolve_theme(
            selection,
            platform="win32",
            environ=self.environment,
            home=self.home,
        )

    def test_windows_runtime_roots(self):
        state, data = discover_theme_roots(
            platform="win32",
            environ=self.environment,
            home=self.home,
        )

        self.assertEqual(state, self.state)
        self.assertEqual(data, self.data)

    def test_windows_missing_localappdata(self):
        self.assertIsNone(
            discover_theme_roots(
                platform="win32",
                environ={},
                home=self.home,
            )
        )

    def test_windows_empty_localappdata(self):
        self.assertIsNone(
            discover_theme_roots(
                platform="win32",
                environ={"LOCALAPPDATA": ""},
                home=self.home,
            )
        )

    def test_windows_relative_localappdata_rejected(self):
        self.assertIsNone(
            discover_theme_roots(
                platform="win32",
                environ={"LOCALAPPDATA": "relative"},
                home=self.home,
            )
        )

    def test_linux_default_roots(self):
        state, data = discover_theme_roots(
            platform="linux",
            environ={},
            home=self.home,
        )

        self.assertEqual(
            state,
            self.home / ".config/typezero/themeengine",
        )

        self.assertEqual(
            data,
            self.home / ".local/share/typezero/themeengine",
        )

    def test_linux_xdg_overrides(self):
        config = self.root / "custom-config"
        data_home = self.root / "custom-data"

        state, data = discover_theme_roots(
            platform="linux",
            environ={
                "XDG_CONFIG_HOME": str(config),
                "XDG_DATA_HOME": str(data_home),
            },
            home=self.home,
        )

        self.assertEqual(
            state,
            config / "typezero/themeengine",
        )

        self.assertEqual(
            data,
            data_home / "typezero/themeengine",
        )

    def test_linux_empty_xdg_uses_defaults(self):
        state, data = discover_theme_roots(
            platform="linux",
            environ={
                "XDG_CONFIG_HOME": "",
                "XDG_DATA_HOME": "",
            },
            home=self.home,
        )

        self.assertEqual(
            state,
            self.home / ".config/typezero/themeengine",
        )

        self.assertEqual(
            data,
            self.home / ".local/share/typezero/themeengine",
        )

    def test_linux_relative_xdg_uses_defaults(self):
        state, data = discover_theme_roots(
            platform="linux",
            environ={
                "XDG_CONFIG_HOME": "relative-config",
                "XDG_DATA_HOME": "relative-data",
            },
            home=self.home,
        )

        self.assertEqual(
            state,
            self.home / ".config/typezero/themeengine",
        )

        self.assertEqual(
            data,
            self.home / ".local/share/typezero/themeengine",
        )

    def test_unsupported_platform(self):
        self.assertIsNone(
            discover_theme_roots(
                platform="unsupported",
                environ={},
                home=self.home,
            )
        )

    def test_none_does_not_discover_runtime(self):
        with patch(
            "theme.discover_theme_roots",
            side_effect=AssertionError(
                "Discovery must not be called"
            ),
        ):
            self.assertIsNone(self.resolve("none"))

    def test_auto_loads_active_theme(self):
        self.install()
        self.select("nord")

        palette = self.resolve("auto")

        self.assertEqual(palette["THEME_ID"], "nord")
        self.assertEqual(palette["ACCENT"], "#81A1C1")

    def test_explicit_theme_load(self):
        self.install("nord")
        self.install("gruvbox")
        self.select("gruvbox")

        palette = self.resolve("nord")

        self.assertEqual(palette["THEME_ID"], "nord")

    def test_explicit_theme_without_selector(self):
        self.install()

        palette = self.resolve("nord")

        self.assertEqual(palette["THEME_ID"], "nord")

    def test_missing_selector_fallback(self):
        self.install()

        self.assertIsNone(self.resolve("auto"))

    def test_empty_selector_fallback(self):
        self.select("")

        self.assertIsNone(self.resolve("auto"))

    def test_unknown_active_theme_fallback(self):
        self.select("missing-theme")

        self.assertIsNone(self.resolve("auto"))

    def test_invalid_selector_fallback(self):
        for identifier in (
            "../nord",
            "themes/nord",
            "themes\\nord",
            "/nord",
            "Nord",
            "nord\nother",
        ):
            with self.subTest(identifier=identifier):
                self.select(identifier)
                self.assertIsNone(self.resolve("auto"))

    def test_invalid_selector_utf8_fallback(self):
        (self.state / "current-theme").write_bytes(
            b"\xff\xfe\xff"
        )

        self.assertIsNone(self.resolve("auto"))

    def test_invalid_active_definition_fallback(self):
        path = self.install()
        self.select("nord")

        path.write_text(
            "THEME_ID=nord\n",
            encoding="utf-8",
        )

        self.assertIsNone(self.resolve("auto"))

    def test_explicit_unknown_theme_rejected(self):
        with self.assertRaises(ValueError):
            self.resolve("missing-theme")

    def test_explicit_invalid_theme_rejected(self):
        path = self.install()

        path.write_text(
            "THEME_ID=nord\n",
            encoding="utf-8",
        )

        with self.assertRaises(ValueError):
            self.resolve("nord")

    def test_explicit_invalid_identifier_rejected(self):
        for identifier in (
            "",
            "../nord",
            "themes/nord",
            "themes\\nord",
            "/nord",
            "Nord",
            ".",
            "..",
            "nord theme",
        ):
            with self.subTest(identifier=identifier):
                with self.assertRaises(ValueError):
                    self.resolve(identifier)

    def test_auto_missing_runtime_fallback(self):
        result = resolve_theme(
            "auto",
            platform="win32",
            environ={},
            home=self.home,
        )

        self.assertIsNone(result)

    def test_explicit_missing_runtime_rejected(self):
        with self.assertRaises(ValueError):
            resolve_theme(
                "nord",
                platform="win32",
                environ={},
                home=self.home,
            )

    def test_auto_unsupported_platform_fallback(self):
        result = resolve_theme(
            "auto",
            platform="unsupported",
            environ={},
            home=self.home,
        )

        self.assertIsNone(result)

    def test_selector_utf8_bom(self):
        self.install()

        (self.state / "current-theme").write_text(
            "nord\n",
            encoding="utf-8-sig",
        )

        self.assertEqual(
            self.resolve("auto")["THEME_ID"],
            "nord",
        )

    def test_selector_surrounding_whitespace(self):
        self.install()
        self.select("  nord  ")

        self.assertEqual(
            self.resolve("auto")["THEME_ID"],
            "nord",
        )

    def test_theme_selection_refresh(self):
        self.install("nord")
        self.install("gruvbox")

        self.select("nord")

        self.assertEqual(
            self.resolve("auto")["THEME_ID"],
            "nord",
        )

        self.select("gruvbox")

        self.assertEqual(
            self.resolve("auto")["THEME_ID"],
            "gruvbox",
        )

    def test_definition_refresh(self):
        path = self.install()
        self.select("nord")

        self.assertEqual(
            self.resolve("auto")["ACCENT"],
            "#81A1C1",
        )

        source = path.read_text(encoding="utf-8")
        source = source.replace("#81A1C1", "#FFFFFF")

        path.write_text(source, encoding="utf-8")

        self.assertEqual(
            self.resolve("auto")["ACCENT"],
            "#FFFFFF",
        )

    def test_resolved_palettes_are_independent(self):
        self.install()

        first = self.resolve("nord")
        first["ACCENT"] = "#FFFFFF"

        second = self.resolve("nord")

        self.assertEqual(second["ACCENT"], "#81A1C1")

    def test_explicit_theme_does_not_change_selector(self):
        self.install("nord")
        self.install("gruvbox")
        self.select("gruvbox")

        selector = self.state / "current-theme"
        before = selector.read_bytes()

        self.resolve("nord")

        self.assertEqual(
            selector.read_bytes(),
            before,
        )

    def test_linux_split_runtime_resolution(self):
        self.state = (
            self.home / ".config/typezero/themeengine"
        )

        self.data = (
            self.home / ".local/share/typezero/themeengine"
        )

        self.install()
        self.select("nord")

        result = resolve_theme(
            "auto",
            platform="linux",
            environ={},
            home=self.home,
        )

        self.assertEqual(result["THEME_ID"], "nord")

    def test_runtime_files_preserved(self):
        definition = self.install()
        self.select("nord")

        generated = self.state / "current.ps1"

        generated.write_text(
            "Generated palette fixture",
            encoding="utf-8",
        )

        paths = (
            definition,
            self.state / "current-theme",
            generated,
        )

        before = {
            path: path.read_bytes()
            for path in paths
        }

        self.resolve("auto")
        self.resolve("nord")
        self.resolve("none")

        for path, content in before.items():
            self.assertEqual(
                path.read_bytes(),
                content,
            )

    def test_generated_scripts_are_not_required(self):
        self.install()
        self.select("nord")

        self.assertFalse(
            (self.state / "current.ps1").exists()
        )

        self.assertEqual(
            self.resolve("auto")["THEME_ID"],
            "nord",
        )

    def test_unavailable_definition_fallback(self):
        self.install()
        self.select("nord")

        with patch(
            "theme.load_theme",
            side_effect=PermissionError("Unavailable"),
        ):
            self.assertIsNone(self.resolve("auto"))

    def test_unavailable_explicit_definition_rejected(self):
        self.install()

        with patch(
            "theme.load_theme",
            side_effect=PermissionError("Unavailable"),
        ):
            with self.assertRaises(ValueError):
                self.resolve("nord")


if __name__ == "__main__":
    unittest.main()

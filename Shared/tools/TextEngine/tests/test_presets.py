"""Acceptance tests for reusable presentation presets."""

import math
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from presentation import BORDERS, COLORS, EFFECTS
from presets import list_presets, get_preset, resolve_preset
from textengine import discover_fonts


class PresetTests(unittest.TestCase):

    def test_required_presets(self):
        self.assertEqual(
            set(list_presets()),
            {
                "plain",
                "banner",
                "classic",
                "success",
                "warning",
                "error",
                "dramatic",
                "motd",
            },
        )

    def test_listing_is_sorted(self):
        names = list_presets()

        self.assertEqual(
            list(names),
            sorted(names),
        )

    def test_plain_preserves_original_defaults(self):
        self.assertEqual(
            get_preset("plain"),
            {
                "font": "block",
                "border": "none",
                "color": "none",
                "align": "left",
                "effect": "static",
                "delay": 0.05,
                "padding": 2,
                "ink": "#",
            },
        )

    def test_banner_configuration(self):
        preset = get_preset("banner")

        self.assertEqual(preset["font"], "compact")
        self.assertEqual(preset["border"], "double")
        self.assertEqual(preset["color"], "cyan")
        self.assertEqual(preset["align"], "center")
        self.assertEqual(preset["effect"], "rows")
        self.assertEqual(preset["delay"], 0.1)

    def test_classic_configuration(self):
        preset = get_preset("classic")

        self.assertEqual(preset["font"], "classic")
        self.assertEqual(preset["border"], "ascii")
        self.assertEqual(preset["color"], "none")
        self.assertEqual(preset["effect"], "static")
        self.assertEqual(preset["align"], "left")

    def test_success_configuration(self):
        preset = get_preset("success")

        self.assertEqual(preset["font"], "compact")
        self.assertEqual(preset["border"], "rounded")
        self.assertEqual(preset["color"], "green")
        self.assertEqual(preset["effect"], "rows")
        self.assertEqual(preset["align"], "center")

    def test_warning_configuration(self):
        preset = get_preset("warning")

        self.assertEqual(preset["font"], "compact")
        self.assertEqual(preset["border"], "single")
        self.assertEqual(preset["color"], "yellow")
        self.assertEqual(preset["effect"], "static")
        self.assertEqual(preset["align"], "center")

    def test_error_configuration(self):
        preset = get_preset("error")

        self.assertEqual(preset["font"], "classic")
        self.assertEqual(preset["border"], "double")
        self.assertEqual(preset["color"], "red")
        self.assertEqual(preset["effect"], "static")
        self.assertEqual(preset["align"], "center")

    def test_dramatic_configuration(self):
        preset = get_preset("dramatic")

        self.assertEqual(preset["font"], "classic")
        self.assertEqual(preset["border"], "double")
        self.assertEqual(preset["color"], "magenta")
        self.assertEqual(preset["effect"], "typewriter")
        self.assertEqual(preset["align"], "center")
        self.assertEqual(preset["delay"], 0.025)

    def test_motd_configuration(self):
        preset = get_preset("motd")

        self.assertEqual(preset["font"], "compact")
        self.assertEqual(preset["border"], "single")
        self.assertEqual(preset["color"], "cyan")
        self.assertEqual(preset["effect"], "static")
        self.assertEqual(preset["align"], "center")
        self.assertEqual(preset["delay"], 0)

    def test_unknown_preset_rejected(self):
        with self.assertRaises(ValueError):
            get_preset("nonexistent")

    def test_preset_returns_independent_copy(self):
        original = get_preset("banner")
        modified = get_preset("banner")

        modified["color"] = "red"

        self.assertEqual(
            get_preset("banner"),
            original,
        )

    def test_all_presets_have_complete_configuration(self):
        expected = set(get_preset("plain"))

        for name in list_presets():
            with self.subTest(preset=name):
                self.assertEqual(
                    set(get_preset(name)),
                    expected,
                )

    def test_all_presets_use_supported_options(self):
        fonts = discover_fonts()

        for name in list_presets():
            with self.subTest(preset=name):
                preset = get_preset(name)

                self.assertIn(preset["font"], fonts)
                self.assertIn(preset["border"], BORDERS)
                self.assertIn(preset["color"], COLORS)
                self.assertIn(preset["effect"], EFFECTS)

                self.assertIn(
                    preset["align"],
                    {"left", "center", "right"},
                )

                self.assertIn(
                    preset["ink"],
                    {"#", "*", "@", "+", "\u2588"},
                )

                self.assertTrue(
                    math.isfinite(preset["delay"])
                )

                self.assertGreaterEqual(
                    preset["delay"], 0
                )

                self.assertIs(
                    type(preset["padding"]), int
                )

                self.assertGreaterEqual(
                    preset["padding"], 0
                )

    def test_resolve_without_overrides(self):
        self.assertEqual(
            resolve_preset("banner"),
            get_preset("banner"),
        )

    def test_explicit_overrides(self):
        result = resolve_preset(
            "banner",
            {
                "font": "block",
                "color": "red",
                "align": "right",
                "padding": 4,
            },
        )

        self.assertEqual(result["font"], "block")
        self.assertEqual(result["color"], "red")
        self.assertEqual(result["align"], "right")
        self.assertEqual(result["padding"], 4)
        self.assertEqual(result["border"], "double")

    def test_explicit_none_and_zero_overrides(self):
        result = resolve_preset(
            "dramatic",
            {
                "color": "none",
                "border": "none",
                "delay": 0,
                "padding": 0,
            },
        )

        self.assertEqual(result["color"], "none")
        self.assertEqual(result["border"], "none")
        self.assertEqual(result["delay"], 0)
        self.assertEqual(result["padding"], 0)

    def test_unspecified_overrides_are_ignored(self):
        self.assertEqual(
            resolve_preset(
                "banner",
                {
                    "color": None,
                    "font": None,
                    "delay": None,
                },
            ),
            get_preset("banner"),
        )

    def test_resolution_does_not_mutate_registry(self):
        original = get_preset("banner")

        resolve_preset(
            "banner",
            {"color": "red"},
        )

        self.assertEqual(
            get_preset("banner"),
            original,
        )

    def test_resolution_does_not_mutate_overrides(self):
        overrides = {
            "color": "red",
            "font": None,
        }

        original = overrides.copy()

        resolve_preset("banner", overrides)

        self.assertEqual(overrides, original)

    def test_unknown_override_rejected(self):
        with self.assertRaises(ValueError):
            resolve_preset(
                "banner",
                {"unknown_option": True},
            )

    def test_invalid_override_values_rejected(self):
        invalid = (
            ("color", "invalid"),
            ("border", "invalid"),
            ("align", "invalid"),
            ("effect", "invalid"),
            ("ink", "invalid"),
            ("font", "nonexistent"),
            ("padding", -1),
            ("padding", True),
            ("delay", -1),
            ("delay", float("nan")),
            ("delay", float("inf")),
            ("delay", True),
        )

        for key, value in invalid:
            with self.subTest(key=key, value=value):
                with self.assertRaises(ValueError):
                    resolve_preset(
                        "banner",
                        {key: value},
                    )

    def test_unknown_preset_resolution_rejected(self):
        with self.assertRaises(ValueError):
            resolve_preset("nonexistent")

    def test_custom_ink_override(self):
        result = resolve_preset(
            "plain",
            {"ink": "\u2588"},
        )

        self.assertEqual(result["ink"], "\u2588")

    def test_width_remains_external_to_presets(self):
        for name in list_presets():
            with self.subTest(preset=name):
                self.assertNotIn(
                    "width",
                    get_preset(name),
                )


if __name__ == "__main__":
    unittest.main()

import sys
import unittest

from dataclasses import FrozenInstanceError, replace
from pathlib import Path

APP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP))

from sequence import SequenceError

from configuration import (
    VERSION,
    MODES,
    ApplicationConfig,
    resolve_configuration,
)


class ConfigurationTests(unittest.TestCase):

    def resolve(self, config=None, **options):
        arguments = {
            "interactive": True,
            "columns": 100,
            "environment": {},
        }

        arguments.update(options)

        return resolve_configuration(
            config if config is not None else ApplicationConfig(),
            **arguments,
        )

    def test_application_version(self):
        self.assertEqual(VERSION, "3.0.0")

    def test_supported_modes(self):
        self.assertEqual(
            MODES,
            frozenset({
                "standard",
                "enterprise",
                "quick",
                "silent",
                "diagnostic",
            }),
        )

    def test_default_configuration(self):
        config = self.resolve()

        self.assertEqual(config.mode, "standard")
        self.assertEqual(config.message, "FUCK YOU")
        self.assertEqual(config.font, "block")
        self.assertEqual(config.ink, "\u2588")
        self.assertEqual(config.width, 100)
        self.assertEqual(config.border, "double")
        self.assertEqual(config.effect, "rows")
        self.assertEqual(config.color, "error")
        self.assertEqual(config.theme, "auto")
        self.assertTrue(config.pacing)
        self.assertFalse(config.timestamp)

    def test_configuration_is_immutable(self):
        config = ApplicationConfig()

        with self.assertRaises(FrozenInstanceError):
            config.mode = "quick"

    def test_every_mode_is_accepted(self):
        for mode in MODES:
            with self.subTest(mode=mode):
                config = self.resolve(
                    ApplicationConfig(mode=mode)
                )

                self.assertEqual(config.mode, mode)

    def test_clean_default_message(self):
        config = self.resolve(
            ApplicationConfig(profanity=False)
        )

        self.assertEqual(config.message, "NO THANKS")

    def test_custom_message_preserved(self):
        message = 'Hello "world"; $HOME & | !'

        config = self.resolve(
            ApplicationConfig(message=message)
        )

        self.assertEqual(config.message, message)

    def test_clean_preserves_explicit_message(self):
        config = self.resolve(
            ApplicationConfig(
                profanity=False,
                message="CUSTOM",
            )
        )

        self.assertEqual(config.message, "CUSTOM")

    def test_invalid_mode(self):
        with self.assertRaises(SequenceError):
            self.resolve(
                ApplicationConfig(mode="missing")
            )

    def test_invalid_messages(self):
        for message in (
            "",
            "   ",
            "a\nb",
            "a\x00b",
            "a\x1bb",
            42,
        ):
            with self.subTest(message=message):
                with self.assertRaises(SequenceError):
                    self.resolve(
                        ApplicationConfig(message=message)
                    )

    def test_invalid_boolean_fields(self):
        for field in (
            "profanity",
            "instant",
            "no_color",
            "timestamp",
        ):
            with self.subTest(field=field):
                with self.assertRaises(SequenceError):
                    self.resolve(
                        replace(
                            ApplicationConfig(),
                            **{field: "yes"},
                        )
                    )

    def test_invalid_presentation_choices(self):
        for field in (
            "font",
            "ink",
            "border",
            "effect",
            "color",
        ):
            with self.subTest(field=field):
                with self.assertRaises(SequenceError):
                    self.resolve(
                        replace(
                            ApplicationConfig(),
                            **{field: "invalid"},
                        )
                    )

    def test_invalid_delay(self):
        for value in (
            -1,
            3,
            True,
            float("nan"),
            float("inf"),
        ):
            with self.subTest(value=value):
                with self.assertRaises(SequenceError):
                    self.resolve(
                        ApplicationConfig(delay=value)
                    )

    def test_invalid_pause(self):
        for value in (
            -1,
            61,
            True,
            float("nan"),
        ):
            with self.subTest(value=value):
                with self.assertRaises(SequenceError):
                    self.resolve(
                        ApplicationConfig(pause=value)
                    )

    def test_invalid_explicit_width(self):
        for width in (
            0,
            7,
            501,
            True,
            80.5,
            "80",
        ):
            with self.subTest(width=width):
                with self.assertRaises(SequenceError):
                    self.resolve(
                        ApplicationConfig(width=width)
                    )

    def test_invalid_theme(self):
        for theme in (
            "",
            " auto ",
            "../escape",
            "theme/name",
            "theme\\name",
            "theme name",
            "a\x00b",
        ):
            with self.subTest(theme=theme):
                with self.assertRaises(SequenceError):
                    self.resolve(
                        ApplicationConfig(theme=theme)
                    )

    def test_valid_theme_id(self):
        config = self.resolve(
            ApplicationConfig(
                theme="catppuccin-mocha"
            )
        )

        self.assertEqual(
            config.theme,
            "catppuccin-mocha",
        )

    def test_explicit_width(self):
        config = self.resolve(
            ApplicationConfig(width=68)
        )

        self.assertEqual(config.width, 68)

    def test_interactive_width_is_clamped(self):
        config = self.resolve(
            ApplicationConfig(width=120),
            columns=80,
        )

        self.assertEqual(config.width, 80)

    def test_maximum_automatic_width(self):
        config = self.resolve(columns=1000)

        self.assertEqual(config.width, 500)

    def test_unknown_terminal_width(self):
        config = self.resolve(columns=0)

        self.assertEqual(config.width, 80)

    def test_narrow_terminal_fallback(self):
        config = self.resolve(columns=7)

        self.assertTrue(config.plain_fallback)
        self.assertEqual(config.width, 7)
        self.assertEqual(config.effect, "static")

    def test_instant_disables_animation_and_pacing(self):
        config = self.resolve(
            ApplicationConfig(instant=True)
        )

        self.assertEqual(config.effect, "static")
        self.assertEqual(config.delay, 0)
        self.assertEqual(config.pause, 0)
        self.assertFalse(config.pacing)

    def test_silent_mode_is_static(self):
        config = self.resolve(
            ApplicationConfig(mode="silent")
        )

        self.assertEqual(config.effect, "static")
        self.assertFalse(config.pacing)
        self.assertEqual(config.pause, 0)

    def test_redirected_output_is_static(self):
        config = self.resolve(
            interactive=False,
            columns=120,
        )

        self.assertEqual(config.effect, "static")
        self.assertEqual(config.color, "none")
        self.assertEqual(config.delay, 0)
        self.assertEqual(config.pause, 0)
        self.assertFalse(config.pacing)

    def test_redirected_output_uses_stable_width(self):
        first = self.resolve(
            interactive=False,
            columns=40,
        )

        second = self.resolve(
            interactive=False,
            columns=120,
        )

        self.assertEqual(first, second)
        self.assertEqual(first.width, 80)

    def test_redirected_explicit_width_preserved(self):
        config = self.resolve(
            ApplicationConfig(width=68),
            interactive=False,
            columns=40,
        )

        self.assertEqual(config.width, 68)

    def test_no_color_option(self):
        config = self.resolve(
            ApplicationConfig(no_color=True)
        )

        self.assertEqual(config.color, "none")
        self.assertFalse(config.color_enabled)

    def test_no_color_environment(self):
        config = self.resolve(
            environment={"NO_COLOR": "1"}
        )

        self.assertEqual(config.color, "none")
        self.assertFalse(config.color_enabled)

    def test_dumb_terminal(self):
        config = self.resolve(
            environment={"TERM": "dumb"}
        )

        self.assertEqual(config.effect, "static")
        self.assertEqual(config.color, "none")
        self.assertFalse(config.pacing)

    def test_explicit_color_none(self):
        config = self.resolve(
            ApplicationConfig(color="none")
        )

        self.assertFalse(config.color_enabled)

    def test_timestamp_preserved(self):
        config = self.resolve(
            ApplicationConfig(timestamp=True)
        )

        self.assertTrue(config.timestamp)

    def test_invalid_terminal_context(self):
        for options in (
            {"interactive": "yes"},
            {"columns": True},
            {"columns": -1},
            {"columns": "80"},
        ):
            with self.subTest(options=options):
                with self.assertRaises(SequenceError):
                    self.resolve(**options)


if __name__ == "__main__":
    unittest.main()

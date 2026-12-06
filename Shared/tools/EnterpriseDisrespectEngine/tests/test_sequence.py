import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, call

APP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP))

from renderer import RendererError

from sequence import (
    BannerStep,
    PauseStep,
    SequenceError,
    SequenceRunner,
    StatusStep,
)


class SequenceTests(unittest.TestCase):

    def setUp(self):
        self.renderer = Mock()
        self.renderer.verify_version.return_value = "0.4.0"
        self.sleep = Mock()

        self.runner = SequenceRunner(
            self.renderer,
            sleeper=self.sleep,
        )

    def test_version_verified_once(self):
        self.runner.run([
            StatusStep("READY"),
            StatusStep("COMPLETE"),
        ])

        self.renderer.verify_version.assert_called_once_with()

    def test_version_verified_before_render(self):
        self.runner.run([StatusStep("READY")])

        self.assertEqual(
            self.renderer.mock_calls[0],
            call.verify_version(),
        )

    def test_status_rendering(self):
        self.runner.run([
            StatusStep("READY", level="ok"),
        ])

        self.renderer.render.assert_called_once_with([
            "--text=READY",
            "--status", "ok",
            "--theme", "auto",
        ])

    def test_timestamp_forwarding(self):
        self.runner.run([
            StatusStep("READY", timestamp=True),
        ])

        args = self.renderer.render.call_args.args[0]

        self.assertIn("--timestamp", args)

    def test_banner_rendering(self):
        self.runner.run([
            BannerStep("EDE", width=68),
        ])

        self.renderer.render.assert_called_once_with([
            "--text=EDE",
            "--font", "block",
            "--ink", "#",
            "--width", "68",
            "--align", "center",
            "--border", "single",
            "--effect", "static",
            "--delay", "0.05",
            "--color", "error",
            "--theme", "auto",
        ])

    def test_message_argument_preservation(self):
        message = '--test "quoted"; $HOME & | !'

        self.runner.run([
            StatusStep(message),
        ])

        args = self.renderer.render.call_args.args[0]

        self.assertEqual(
            args[0],
            "--text=" + message,
        )

    def test_pause_execution(self):
        self.runner.run([
            PauseStep(0.25),
        ])

        self.sleep.assert_called_once_with(0.25)
        self.renderer.render.assert_not_called()

    def test_zero_pause_skipped(self):
        self.runner.run([
            PauseStep(0),
        ])

        self.sleep.assert_not_called()

    def test_steps_execute_in_order(self):
        events = []

        self.renderer.verify_version.side_effect = (
            lambda: events.append("verify")
        )

        self.renderer.render.side_effect = (
            lambda args: events.append(args[0])
        )

        self.sleep.side_effect = (
            lambda seconds: events.append(seconds)
        )

        self.runner.run([
            StatusStep("FIRST"),
            PauseStep(0.25),
            BannerStep("SECOND"),
            StatusStep("THIRD"),
        ])

        self.assertEqual(events, [
            "verify",
            "--text=FIRST",
            0.25,
            "--text=SECOND",
            "--text=THIRD",
        ])

    def test_empty_sequence_rejected(self):
        with self.assertRaises(SequenceError):
            self.runner.run([])

        self.renderer.verify_version.assert_not_called()

    def test_unknown_step_rejected_before_render(self):
        with self.assertRaises(SequenceError):
            self.runner.run([
                StatusStep("VALID"),
                object(),
            ])

        self.renderer.verify_version.assert_not_called()
        self.renderer.render.assert_not_called()

    def test_invalid_status_level(self):
        with self.assertRaises(SequenceError):
            self.runner.run([
                StatusStep("INVALID", level="unknown"),
            ])

        self.renderer.render.assert_not_called()

    def test_empty_message(self):
        with self.assertRaises(SequenceError):
            self.runner.run([
                StatusStep(""),
            ])

    def test_whitespace_message(self):
        with self.assertRaises(SequenceError):
            self.runner.run([
                BannerStep("   "),
            ])

    def test_control_character_rejected(self):
        for message in (
            "a\x00b",
            "a\x1bb",
            "a\nb",
            "a\rb",
        ):
            with self.subTest(message=message):
                with self.assertRaises(SequenceError):
                    self.runner.run([
                        StatusStep(message),
                    ])

        self.renderer.render.assert_not_called()

    def test_invalid_pause(self):
        for value in (-1, 61, float("inf"), float("nan")):
            with self.subTest(value=value):
                with self.assertRaises(SequenceError):
                    self.runner.run([
                        PauseStep(value),
                    ])

        self.sleep.assert_not_called()

    def test_invalid_banner_width(self):
        for width in (0, 7, 501, True):
            with self.subTest(width=width):
                with self.assertRaises(SequenceError):
                    self.runner.run([
                        BannerStep("EDE", width=width),
                    ])

    def test_invalid_banner_options(self):
        for options in (
            {"font": "missing"},
            {"ink": "invalid"},
            {"border": "invalid"},
            {"effect": "invalid"},
            {"color": "invalid"},
            {"delay": -1},
            {"delay": float("nan")},
        ):
            with self.subTest(options=options):
                with self.assertRaises(SequenceError):
                    self.runner.run([
                        BannerStep("EDE", **options),
                    ])

        self.renderer.render.assert_not_called()

    def test_version_failure_prevents_execution(self):
        self.renderer.verify_version.side_effect = (
            RendererError("Unsupported runtime")
        )

        with self.assertRaises(RendererError):
            self.runner.run([
                StatusStep("FIRST"),
                PauseStep(1),
            ])

        self.renderer.render.assert_not_called()
        self.sleep.assert_not_called()

    def test_renderer_failure_stops_sequence(self):
        self.renderer.render.side_effect = (
            RendererError("Fixture failure", returncode=7)
        )

        with self.assertRaises(RendererError) as error:
            self.runner.run([
                StatusStep("FIRST"),
                PauseStep(1),
                StatusStep("SECOND"),
            ])

        self.assertEqual(error.exception.returncode, 7)
        self.assertEqual(self.renderer.render.call_count, 1)

        self.sleep.assert_not_called()

    def test_interrupt_stops_sequence(self):
        self.renderer.render.side_effect = KeyboardInterrupt

        with self.assertRaises(KeyboardInterrupt):
            self.runner.run([
                StatusStep("FIRST"),
                StatusStep("SECOND"),
            ])

        self.assertEqual(self.renderer.render.call_count, 1)

    def test_fictional_fail_status_is_not_failure(self):
        self.runner.run([
            StatusStep("Respect exhausted", level="fail"),
            StatusStep("Delivery complete", level="ok"),
        ])

        self.assertEqual(self.renderer.render.call_count, 2)

    def test_pacing_can_be_disabled(self):
        runner = SequenceRunner(
            self.renderer,
            sleeper=self.sleep,
            pacing=False,
        )

        runner.run([
            PauseStep(2),
            StatusStep("READY"),
        ])

        self.sleep.assert_not_called()
        self.renderer.render.assert_called_once()

    def test_complete_validation_before_execution(self):
        with self.assertRaises(SequenceError):
            self.runner.run([
                StatusStep("VALID"),
                PauseStep(1),
                BannerStep("INVALID", color="unknown"),
            ])

        self.renderer.verify_version.assert_not_called()
        self.renderer.render.assert_not_called()
        self.sleep.assert_not_called()


if __name__ == "__main__":
    unittest.main()

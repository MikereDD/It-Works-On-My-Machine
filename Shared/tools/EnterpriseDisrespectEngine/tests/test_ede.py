import contextlib
import io
import os
import subprocess
import sys
import unittest

from pathlib import Path
from unittest.mock import Mock, patch

APP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP))

from configuration import (
    ApplicationConfig,
    resolve_configuration,
)

from renderer import RendererError

from sequence import (
    BannerStep,
    PauseStep,
    StatusStep,
)

from ede import (
    build_parser,
    build_presentation,
    child_environment,
    main,
    probe,
)


class PresentationTests(unittest.TestCase):

    def resolve(self, **options):
        return resolve_configuration(
            ApplicationConfig(**options),
            interactive=True,
            columns=80,
            environment={},
        )

    def test_default_mode(self):
        args = build_parser().parse_args([])
        self.assertEqual(args.mode, "standard")

    def test_all_modes(self):
        for mode in (
            "standard",
            "enterprise",
            "quick",
            "silent",
            "diagnostic",
        ):
            with self.subTest(mode=mode):
                args = build_parser().parse_args(
                    ["--" + mode]
                )
                self.assertEqual(args.mode, mode)

    def test_conflicting_modes_rejected(self):
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as error:
                build_parser().parse_args([
                    "--quick", "--silent",
                ])

        self.assertEqual(error.exception.code, 2)

    def test_standard_review(self):
        steps = build_presentation(self.resolve())

        self.assertTrue(any(
            isinstance(step, StatusStep)
            and "[SIM] GPT:" in step.text
            for step in steps
        ))

        self.assertTrue(any(
            isinstance(step, BannerStep)
            and step.text == "FUCK YOU"
            for step in steps
        ))

    def test_enterprise_extends_standard(self):
        standard = build_presentation(
            self.resolve(mode="standard")
        )
        enterprise = build_presentation(
            self.resolve(mode="enterprise")
        )

        self.assertEqual(
            len(enterprise),
            len(standard) + 4,
        )

    def test_quick_mode_single_banner(self):
        steps = build_presentation(
            self.resolve(mode="quick")
        )

        self.assertEqual(len(steps), 1)
        self.assertIsInstance(steps[0], BannerStep)

    def test_silent_mode_single_static_banner(self):
        steps = build_presentation(
            self.resolve(mode="silent")
        )

        self.assertEqual(len(steps), 1)
        self.assertEqual(steps[0].effect, "static")

    def test_clean_message(self):
        steps = build_presentation(
            self.resolve(mode="quick", profanity=False)
        )

        self.assertEqual(steps[0].text, "NO THANKS")

    def test_custom_message(self):
        message = '--test "quoted"; $HOME & | !'

        steps = build_presentation(
            self.resolve(
                mode="quick",
                message=message,
            )
        )

        self.assertEqual(steps[0].text, message)

    def test_instant_has_no_pauses(self):
        steps = build_presentation(
            self.resolve(instant=True)
        )

        self.assertFalse(any(
            isinstance(step, PauseStep)
            for step in steps
        ))

        self.assertTrue(all(
            step.effect == "static"
            for step in steps
            if isinstance(step, BannerStep)
        ))

    def test_no_color_environment_restored(self):
        with patch.dict(
            os.environ,
            {"NO_COLOR": "original"},
        ):
            with child_environment(False):
                self.assertEqual(
                    os.environ["NO_COLOR"], "1"
                )
                self.assertEqual(
                    os.environ["PYTHONDONTWRITEBYTECODE"],
                    "1",
                )

            self.assertEqual(
                os.environ["NO_COLOR"], "original"
            )

    def test_no_color_restored_after_exception(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(RuntimeError):
                with child_environment(False):
                    raise RuntimeError("fixture")

            self.assertNotIn("NO_COLOR", os.environ)
            self.assertNotIn(
                "PYTHONDONTWRITEBYTECODE",
                os.environ,
            )


class LifecycleTests(unittest.TestCase):

    @patch("ede.Renderer")
    def test_invalid_configuration_prevents_runtime(self, renderer):
        with contextlib.redirect_stderr(io.StringIO()):
            result = main(["--width", "0"])

        self.assertEqual(result, 2)
        renderer.assert_not_called()

    @patch("ede.Renderer")
    def test_version_failure_prevents_output(self, renderer):
        instance = renderer.return_value
        instance.verify_version.side_effect = (
            RendererError("Unsupported runtime")
        )

        with contextlib.redirect_stderr(io.StringIO()):
            result = main(["--quick"])

        self.assertEqual(result, 1)
        instance.render.assert_not_called()

    @patch("ede.probe")
    @patch("ede.Renderer")
    def test_probe_failure_prevents_output(self, renderer, preflight):
        preflight.side_effect = RendererError(
            "Preflight failed"
        )

        with contextlib.redirect_stderr(io.StringIO()):
            result = main(["--standard"])

        self.assertEqual(result, 1)
        renderer.return_value.render.assert_not_called()

    @patch("ede.probe")
    @patch("ede.Renderer")
    def test_renderer_failure_propagates(self, renderer, preflight):
        renderer.return_value.render.side_effect = (
            RendererError("fixture", returncode=7)
        )

        with contextlib.redirect_stderr(io.StringIO()):
            result = main(["--quick"])

        self.assertEqual(result, 7)

    @patch("ede.probe")
    @patch("ede.Renderer")
    def test_interrupt_returns_130(self, renderer, preflight):
        renderer.return_value.render.side_effect = (
            KeyboardInterrupt
        )

        with contextlib.redirect_stderr(io.StringIO()):
            result = main(["--quick"])

        self.assertEqual(result, 130)

    @patch("ede.probe")
    @patch("ede.Renderer")
    def test_successful_quick_mode(self, renderer, preflight):
        result = main([
            "--quick", "--clean", "--instant",
        ])

        self.assertEqual(result, 0)
        renderer.return_value.verify_version.assert_called_once()
        renderer.return_value.render.assert_called_once()

    @patch("ede.probe")
    @patch("ede.Renderer")
    def test_diagnostic_skips_presentation(self, renderer, preflight):
        renderer.return_value.verify_version.return_value = (
            "0.4.0"
        )

        with contextlib.redirect_stdout(io.StringIO()) as output:
            result = main(["--diagnostic"])

        self.assertEqual(result, 0)
        self.assertIn("3.0.0", output.getvalue())

        renderer.return_value.render.assert_not_called()

    @patch("ede.probe")
    @patch("ede.Renderer")
    @patch("ede.terminal_context", return_value=(True, 7))
    def test_narrow_terminal_fallback(
        self, terminal, renderer, preflight
    ):
        with contextlib.redirect_stdout(io.StringIO()) as output:
            result = main([
                "--quick", "--message", "HELLO WORLD",
            ])

        self.assertEqual(result, 0)

        self.assertEqual(
            output.getvalue().splitlines(),
            ["HELLO", "WORLD"],
        )

        renderer.return_value.render.assert_not_called()


class ProbeTests(unittest.TestCase):

    @patch("ede.subprocess.run")
    def test_probe_uses_argument_list(self, run):
        run.return_value = subprocess.CompletedProcess(
            [], 0, stdout=b"", stderr=b"",
        )

        renderer = Mock()
        renderer.runtime = APP / "fixture.py"

        probe(renderer, ["--theme-info"])

        args = run.call_args.args[0]

        self.assertEqual(args[0], sys.executable)
        self.assertEqual(args[-1], "--theme-info")
        self.assertFalse(run.call_args.kwargs["shell"])

    @patch("ede.subprocess.run")
    def test_probe_failure(self, run):
        run.return_value = subprocess.CompletedProcess(
            [], 2, stdout=b"", stderr=b"fixture",
        )

        with self.assertRaises(RendererError):
            probe(Mock(), ["--theme-info"])

    @patch("ede.subprocess.run")
    def test_probe_timeout(self, run):
        run.side_effect = subprocess.TimeoutExpired(
            [], 10,
        )

        with self.assertRaises(RendererError):
            probe(Mock(), ["--theme-info"])


if __name__ == "__main__":
    unittest.main()

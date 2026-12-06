import sys
import unittest
from pathlib import Path
from unittest.mock import Mock

APP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP))

from sequence import (
    PauseStep,
    SequenceError,
    SequenceRunner,
    StatusStep,
    validate_step,
)

from messages import (
    REVIEW_BOARD,
    build_review_board,
    default_message,
)


class ReviewBoardTests(unittest.TestCase):

    def statuses(self, steps):
        return [
            step for step in steps
            if isinstance(step, StatusStep)
        ]

    def test_board_members_and_order(self):
        self.assertEqual(
            tuple(member.name for member in REVIEW_BOARD),
            ("GPT", "Claude", "Kimi", "Hermes"),
        )

    def test_standard_contains_every_member(self):
        steps = self.statuses(build_review_board())

        for member in REVIEW_BOARD:
            matches = [
                step for step in steps
                if step.text.startswith(
                    f"[SIM] {member.name}:"
                )
            ]

            self.assertEqual(len(matches), 1)

    def test_assessments_explicitly_simulated(self):
        for enterprise in (False, True):
            steps = self.statuses(
                build_review_board(enterprise=enterprise)
            )

            for member in REVIEW_BOARD:
                matches = [
                    step for step in steps
                    if member.name in step.text
                ]

                self.assertTrue(matches)

                self.assertTrue(all(
                    step.text.startswith("[SIM] ")
                    for step in matches
                ))

    def test_disclaimer_precedes_assessments(self):
        steps = self.statuses(build_review_board())

        self.assertIn("fictional", steps[0].text.lower())
        self.assertIn("no external", steps[0].text.lower())

    def test_enterprise_mode_extends_board(self):
        standard = self.statuses(
            build_review_board()
        )

        enterprise = self.statuses(
            build_review_board(enterprise=True)
        )

        self.assertEqual(
            len(enterprise),
            len(standard) + len(REVIEW_BOARD),
        )

    def test_deterministic_sequence(self):
        self.assertEqual(
            build_review_board(),
            build_review_board(),
        )

    def test_theme_and_timestamp_forwarding(self):
        steps = self.statuses(
            build_review_board(
                theme="papercolor",
                timestamp=True,
            )
        )

        self.assertTrue(all(
            step.theme == "papercolor"
            and step.timestamp
            for step in steps
        ))

    def test_pacing_forwarding(self):
        steps = build_review_board(pause=0.25)

        pauses = [
            step for step in steps
            if isinstance(step, PauseStep)
        ]

        self.assertEqual(len(pauses), 4)

        self.assertTrue(all(
            step.seconds == 0.25
            for step in pauses
        ))

    def test_zero_pacing_omits_pauses(self):
        steps = build_review_board(pause=0)

        self.assertFalse(any(
            isinstance(step, PauseStep)
            for step in steps
        ))

    def test_invalid_configuration_rejected(self):
        for options in (
            {"pause": -1},
            {"pause": float("nan")},
            {"pause": 61},
            {"enterprise": "yes"},
            {"timestamp": "yes"},
            {"theme": ""},
            {"theme": " auto "},
        ):
            with self.subTest(options=options):
                with self.assertRaises(SequenceError):
                    build_review_board(**options)

    def test_default_message_preferences(self):
        self.assertEqual(default_message(True), "FUCK YOU")
        self.assertEqual(default_message(False), "NO THANKS")

        with self.assertRaises(SequenceError):
            default_message("yes")

    def test_real_sequence_contract(self):
        renderer = Mock()

        runner = SequenceRunner(
            renderer,
            pacing=False,
        )

        steps = build_review_board(
            enterprise=True,
            pause=0,
        )

        for step in steps:
            validate_step(step)

        runner.run(steps)

        renderer.verify_version.assert_called_once_with()

        self.assertEqual(
            renderer.render.call_count,
            len(steps),
        )

        self.assertTrue(any(
            step.level == "fail"
            for step in self.statuses(steps)
        ))

        self.assertEqual(
            self.statuses(steps)[-1].level,
            "ok",
        )


if __name__ == "__main__":
    unittest.main()

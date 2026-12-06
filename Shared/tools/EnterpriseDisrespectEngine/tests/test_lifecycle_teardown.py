'''Cancellation handler restoration and pending-request regressions.'''

import pathlib
import signal
import sys
import unittest
from unittest.mock import patch

APP = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP))

import renderer


class TeardownRegressions(unittest.TestCase):

    def exercise(self, *, primary_active, timing):

        signals = [signal.SIGINT]

        if hasattr(signal, "SIGBREAK"):
            signals.append(signal.SIGBREAK)

        real_signal = signal.signal
        real_getsignal = signal.getsignal

        original = {
            sig: real_getsignal(sig)
            for sig in signals
        }

        def prior_handler(signum, frame):
            raise KeyboardInterrupt("restoration interruption")

        primary = RuntimeError("original primary failure")

        cancellation = renderer.Cancellation()
        injected = []
        restoration_calls = []
        caught = None
        restored = {}

        def intercepted(sig, handler):

            restoring = handler is prior_handler

            if restoring:
                restoration_calls.append(sig)

            target = (
                restoring
                and sig == signal.SIGINT
                and not injected
            )

            if target and timing == "before":
                injected.append(sig)
                signal.raise_signal(signal.SIGINT)

            result = real_signal(sig, handler)

            if target and timing == "after":
                injected.append(sig)
                signal.raise_signal(signal.SIGINT)

            return result

        try:
            for sig in signals:
                real_signal(sig, prior_handler)

            with patch.object(
                renderer.signal,
                "signal",
                side_effect=intercepted,
            ):
                try:
                    with cancellation:
                        if primary_active:
                            raise primary
                except BaseException as error:
                    caught = error

            restored = {
                sig: real_getsignal(sig)
                for sig in signals
            }

        finally:
            # Harness restoration occurs only after product
            # outcomes have been recorded.
            for sig, handler in original.items():
                real_signal(sig, handler)

        self.assertEqual(len(injected), 1)

        if timing == "before":
            self.assertEqual(cancellation.requests, 1)

        if primary_active:
            self.assertIs(
                caught,
                primary,
                "restoration replaced the primary exception",
            )
        else:
            self.assertIsInstance(
                caught,
                KeyboardInterrupt,
                "late cancellation was lost",
            )

        for sig in signals:
            self.assertIn(
                sig,
                restoration_calls,
                "saved handler restoration was skipped",
            )
            self.assertIs(
                restored[sig],
                prior_handler,
                "temporary handler remained installed",
            )

    def test_primary_survives_interrupt_after_restore(self):
        self.exercise(
            primary_active=True,
            timing="after",
        )

    def test_all_handlers_restored_after_interrupt(self):
        self.exercise(
            primary_active=False,
            timing="after",
        )

    def test_late_recorded_request_cancels_success(self):
        self.exercise(
            primary_active=False,
            timing="before",
        )

    def test_late_recorded_request_preserves_primary(self):
        self.exercise(
            primary_active=True,
            timing="before",
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)

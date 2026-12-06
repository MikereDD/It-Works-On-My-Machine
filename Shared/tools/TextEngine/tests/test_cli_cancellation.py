"""TextEngine CLI cancellation boundary regression tests."""

import ast
import contextlib
import io
import unittest

from pathlib import Path
from unittest.mock import Mock


RUNTIME = (
    Path(__file__).resolve().parents[1]
    / "textengine.py"
)


def execute_entry_point(main, name="__main__"):
    """Execute the actual CLI entry block with a controlled main."""

    tree = ast.parse(
        RUNTIME.read_text(encoding="utf-8"),
        filename=str(RUNTIME),
    )

    entries = [
        node
        for node in tree.body
        if isinstance(node, ast.If)
        and isinstance(node.test, ast.Compare)
        and isinstance(node.test.left, ast.Name)
        and node.test.left.id == "__name__"
        and len(node.test.ops) == 1
        and isinstance(node.test.ops[0], ast.Eq)
        and len(node.test.comparators) == 1
        and isinstance(
            node.test.comparators[0],
            ast.Constant,
        )
        and node.test.comparators[0].value == "__main__"
    ]

    if len(entries) != 1:
        raise AssertionError(
            "Expected exactly one CLI entry point"
        )

    entry = ast.Module(
        body=entries,
        type_ignores=[],
    )

    code = compile(
        entry,
        str(RUNTIME),
        "exec",
    )

    exec(
        code,
        {
            "__name__": name,
            "main": main,
        },
    )


class CliCancellationTests(unittest.TestCase):

    def test_keyboard_interrupt_returns_130(self):

        main = Mock(
            side_effect=KeyboardInterrupt
        )

        stdout = io.StringIO()
        stderr = io.StringIO()

        with (
            contextlib.redirect_stdout(stdout),
            contextlib.redirect_stderr(stderr),
        ):
            with self.assertRaises(SystemExit) as result:
                execute_entry_point(main)

        self.assertEqual(result.exception.code, 130)
        self.assertEqual(stdout.getvalue(), "")
        self.assertEqual(stderr.getvalue(), "")

        main.assert_called_once_with()

    def test_success_status_preserved(self):

        main = Mock(return_value=0)

        with self.assertRaises(SystemExit) as result:
            execute_entry_point(main)

        self.assertEqual(result.exception.code, 0)
        main.assert_called_once_with()

    def test_failure_status_preserved(self):

        main = Mock(return_value=7)

        with self.assertRaises(SystemExit) as result:
            execute_entry_point(main)

        self.assertEqual(result.exception.code, 7)
        main.assert_called_once_with()

    def test_unrelated_exception_propagates(self):

        main = Mock(
            side_effect=RuntimeError("fixture failure")
        )

        with self.assertRaisesRegex(
            RuntimeError,
            "fixture failure",
        ):
            execute_entry_point(main)

        main.assert_called_once_with()

    def test_import_does_not_execute_cli(self):

        main = Mock()

        execute_entry_point(
            main,
            name="textengine",
        )

        main.assert_not_called()


if __name__ == "__main__":
    unittest.main()

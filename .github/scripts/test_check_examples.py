"""Tests for check_examples.py.

Run with: python3 .github/scripts/test_check_examples.py
"""

import pathlib
import shutil
import tempfile
import unittest

import check_examples


class CheckExamplesTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = pathlib.Path(tmp.name)

    def test_missing_folder_fails(self):
        errors = check_examples.check(self.folder / "examples")
        self.assertEqual(len(errors), 1)
        self.assertIn("expected to exist", errors[0])

    def test_folder_without_markdown_fails(self):
        (self.folder / "notes.txt").touch()
        self.assertEqual(len(check_examples.check(self.folder)), 1)

    def test_broken_example_is_named_and_the_others_still_run(self):
        good = check_examples.EXAMPLES / "consumer-app.md"
        shutil.copy(good, self.folder / "z-good.md")
        self.assertEqual(check_examples.check(self.folder), [])

        (self.folder / "a-broken.md").write_text("# Not a PRD\n", encoding="utf-8")
        self.assertEqual(
            check_examples.check(self.folder),
            ["docs/examples/a-broken.md does not pass the linter"],
        )


if __name__ == "__main__":
    unittest.main()

"""Tests for check_manifests.py.

Run with: python3 .github/scripts/test_check_manifests.py
"""

import pathlib
import tempfile
import unittest

import check_manifests


class CheckReadmeBadgesTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = pathlib.Path(tmp.name)

    def write_readmes(self, english, korean):
        (self.folder / "README.md").write_text(english, encoding="utf-8")
        (self.folder / "README.ko.md").write_text(korean, encoding="utf-8")

    def test_matching_badges_pass(self):
        badge = "![Version](https://img.shields.io/badge/version-0.3.0-8b7cf6.svg)"
        self.write_readmes(badge, badge)

        self.assertEqual(check_manifests.check_readme_badges(self.folder, "0.3.0"), [])

    def test_mismatch_names_file_and_both_versions(self):
        self.write_readmes(
            "![Version](https://img.shields.io/badge/version-0.2.0-8b7cf6.svg)",
            "![Version](https://img.shields.io/badge/version-0.3.0-8b7cf6.svg)",
        )

        errors = check_manifests.check_readme_badges(self.folder, "0.3.0")

        self.assertEqual(len(errors), 1)
        self.assertIn("README.md", errors[0])
        self.assertIn("0.2.0", errors[0])
        self.assertIn("0.3.0", errors[0])

    def test_missing_badge_names_file_and_manifest_version(self):
        self.write_readmes(
            "# PRD Maker\n",
            "![Version](https://img.shields.io/badge/version-0.3.0-8b7cf6.svg)",
        )

        errors = check_manifests.check_readme_badges(self.folder, "0.3.0")

        self.assertEqual(len(errors), 1)
        self.assertIn("README.md", errors[0])
        self.assertIn("0.3.0", errors[0])


if __name__ == "__main__":
    unittest.main()

"""Tests for the README version badge check in check_manifests.py.

Run with: python3 .github/scripts/test_check_manifests.py
"""

import pathlib
import tempfile
import unittest
from unittest import mock

import check_manifests

BADGE = "![Version](https://img.shields.io/badge/version-{}-8b7cf6.svg?style=flat-square)\n"


class VersionBadgeTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = pathlib.Path(tmp.name)
        self.write("README.md", BADGE.format("1.2.0"))
        self.write("README.ko.md", "# 제목\n" + BADGE.format("1.2.0"))

    def write(self, name, text):
        (self.root / name).write_text(text, encoding="utf-8")

    def check(self, version="1.2.0"):
        return check_manifests.check_badges(self.root, version)

    def test_matching_badges_pass(self):
        self.assertEqual(self.check(), [])

    def test_mismatch_names_the_file_and_both_versions(self):
        for name in check_manifests.READMES:
            with self.subTest(name=name):
                self.write(name, BADGE.format("1.1.0"))
                self.assertEqual(
                    self.check(),
                    [f"{name} version badge shows 1.1.0, but .claude-plugin/plugin.json has 1.2.0"],
                )
                self.write(name, BADGE.format("1.2.0"))

    def test_a_longer_version_is_not_a_match(self):
        self.assertEqual(len(self.check("1.2")), 2)
        self.assertEqual(len(self.check("1.2.01")), 2)

    def test_missing_badge_fails(self):
        self.write("README.ko.md", "# 제목\n\nVersion 1.2.0\n")
        self.assertEqual(self.check(), ["README.ko.md has no version badge (expected version 1.2.0)"])

    def test_missing_readme_fails(self):
        (self.root / "README.ko.md").unlink()
        self.assertEqual(self.check(), ["README.ko.md does not exist"])

    def test_a_dash_in_the_version_is_written_twice_in_the_badge(self):
        for name in check_manifests.READMES:
            self.write(name, BADGE.format("1.3.0--rc.1"))
        self.assertEqual(self.check("1.3.0-rc.1"), [])

    def test_the_full_check_reads_the_badges(self):
        with mock.patch.object(check_manifests, "check_badges", return_value=["badge"]) as badges:
            self.assertIn("badge", check_manifests.check())
        badges.assert_called_once_with(check_manifests.ROOT, mock.ANY)


if __name__ == "__main__":
    unittest.main()

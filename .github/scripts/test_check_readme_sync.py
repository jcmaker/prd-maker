"""Unit and entry-point tests for the pair of localized READMEs."""

import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

import check_readme_sync


class HeadingStructureTest(unittest.TestCase):
    def test_extract_only_document_headings(self):
        md = """# Main
#not-a-heading
    ## indented code
   ### Subsection ###
````markdown
# inside code
```
## still inside code
````
~~~~
### Tilde code
~~~~
## Real section
<!--
# Commented heading
-->
# Last
"""
        self.assertEqual(
            [(line, level, title) for line, level, title in check_readme_sync.extract_headings(md)],
            [(1, 1, "# Main"), (4, 3, "### Subsection ###"), (13, 2, "## Real section"),
             (17, 1, "# Last")],
        )

    def test_setext_heading_levels_and_line_numbers(self):
        md = "Title\n=====\n\nTwo-line\nsection title\n---\n\n## ATX\n"
        self.assertEqual(check_readme_sync.extract_headings(md),
                         [(1, 1, "# Title"), (4, 2, "## Two-line section title"), (8, 2, "## ATX")])
        self.assertEqual(check_readme_sync.compare(
            check_readme_sync.extract_headings("English\n=====\n\n## Here\n"),
            check_readme_sync.extract_headings("# 한국어\n\n여기\n---\n"),
        ), [])

    def test_setext_ignores_separators_and_non_document_blocks(self):
        md = """
---
# Actual
---
Paragraph, then a blank

---
- item
lazy list continuation
---
> quoted
lazy quote continuation
---

    code
    ----
---
```markdown
Fence example
---
```
<!--
Comment example
===
-->
[ref]: https://example.org
---
| table heading |
---
"""
        self.assertEqual([entry[2] for entry in check_readme_sync.extract_headings(md)], ["# Actual"])

    def test_same_levels_translate_freely(self):
        self.assertEqual(
            check_readme_sync.compare(
                check_readme_sync.extract_headings("# English\n## Here\n## There\n"),
                check_readme_sync.extract_headings("# 한국어\n## 여기\n## 저기\n"),
            ),
            [],
        )

    def test_count_mismatch_reports_counts_only(self):
        errors = check_readme_sync.compare(
            check_readme_sync.extract_headings("# English\n## Existing\n## New section\n"),
            check_readme_sync.extract_headings("# 한국어\n## 기존\n"),
        )
        self.assertEqual(errors, ["heading counts differ: README.md=3, README.ko.md=2"])

    def test_empty_pair_fails(self):
        self.assertTrue(check_readme_sync.compare([], []))

    def test_level_change_fails_even_when_count_matches(self):
        errors = check_readme_sync.compare(
            check_readme_sync.extract_headings("# English\n### Subsection\n"),
            check_readme_sync.extract_headings("# 한국어\n## 하위 절\n"),
        )
        self.assertTrue(errors)
        self.assertIn("### Subsection", "\n".join(errors))
        self.assertIn("## 하위 절", "\n".join(errors))

    def test_cli_exit_and_missing_readme(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            script = root / ".github" / "scripts" / "check_readme_sync.py"
            script.parent.mkdir(parents=True)
            shutil.copyfile(check_readme_sync.__file__, script)
            en = root / "README.md"
            ko = root / "README.ko.md"
            en.write_text("# English\n## Section\n", encoding="utf-8")
            ko.write_text("# 한국어\n## 절\n", encoding="utf-8")

            def run():
                return subprocess.run([sys.executable, str(script)], cwd=script.parent,
                                      text=True, capture_output=True, check=False)

            result = run()
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("PASS -", result.stdout)
            en.write_text("# English\n## New section\n## Section\n", encoding="utf-8")
            result = run()
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("FAIL - heading counts differ: README.md=3, README.ko.md=2", result.stdout)
            self.assertNotIn("FAIL - heading 3:", result.stdout)
            self.assertNotIn("missing heading", result.stdout)
            english_outline, korean_outline = result.stdout.split("  README.ko.md outline:", 1)
            self.assertIn("  README.md outline:", english_outline)
            self.assertIn("README.md:2 ## New section", english_outline)
            self.assertIn("README.md:3 ## Section", english_outline)
            self.assertNotIn("README.ko.md:2", english_outline)
            self.assertIn("README.ko.md:2 ## 절", korean_outline)
            self.assertNotIn("README.md:3", korean_outline)
            en.write_text("# English\n## Section\n\nNew Setext section\n-----------\n", encoding="utf-8")
            result = run()
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("## New Setext section", result.stdout)
            en.write_text("# English\n### Section\n", encoding="utf-8")
            result = run()
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("FAIL - heading 2: README.md:2 ### Section | README.ko.md:2 ## 절", result.stdout)
            self.assertNotIn("outline:", result.stdout)
            en.write_text("", encoding="utf-8")
            ko.write_text("```md\n# Example\n```\n", encoding="utf-8")
            result = run()
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("FAIL -", result.stdout)
            self.assertNotIn("PASS -", result.stdout)
            ko.unlink()
            result = run()
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("README.ko.md", result.stdout)
            self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()

"""Tests for the agents/openai.yaml check in check_skill_structure.py.

Run with: python3 .github/scripts/test_check_skill_structure.py
"""

import contextlib
import io
import pathlib
import tempfile
import unittest

import check_skill_structure

VALID = '''interface:
  display_name: "Demo"
  short_description: "Demo skill"
  default_prompt: "Use $demo to try it."
'''
KEYS = ("display_name", "short_description", "default_prompt")


def run_check(content):
    """Check a throwaway skill; None means it ships no agents/openai.yaml."""
    with tempfile.TemporaryDirectory() as tmp:
        skill_dir = pathlib.Path(tmp) / "demo"
        (skill_dir / "agents").mkdir(parents=True)
        if content is not None:
            (skill_dir / "agents" / "openai.yaml").write_text(content, encoding="utf-8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            ok = check_skill_structure.check_openai_yaml(skill_dir)
        return ok, out.getvalue()


class OpenaiYamlTest(unittest.TestCase):
    def test_valid_file_passes(self):
        ok, out = run_check(VALID)
        self.assertTrue(ok, out)

    def test_missing_file_fails(self):
        ok, out = run_check(None)
        self.assertFalse(ok)
        self.assertIn("agents/openai.yaml is missing", out)

    def test_missing_or_empty_key_fails(self):
        lines = VALID.splitlines(keepends=True)
        for i, key in enumerate(KEYS, start=1):
            for label, line in {
                "missing": "",
                "empty": f"  {key}:\n",
                "empty quotes": f'  {key}: ""\n',
                "blank quotes": f'  {key}: "  "\n',
                "outside interface": f'other:\n  {key}: "x"\n',
            }.items():
                with self.subTest(key=key, case=label):
                    rest = lines[1:i] + lines[i + 1:]
                    ok, out = run_check("".join([lines[0], *rest, line]))
                    self.assertFalse(ok)
                    self.assertIn(f"interface.{key}", out)
                    self.assertEqual(out.count("FAIL"), 1, out)


if __name__ == "__main__":
    unittest.main()

"""Tests for check_hidden_chars.py.

Hidden characters are written as escapes here, so the check passes on this file.

Run with: python3 .github/scripts/test_check_hidden_chars.py
"""

import contextlib
import io
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

import check_hidden_chars


class CheckHiddenCharsTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = pathlib.Path(tmp.name)
        self.git("init", "-q")

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.root, check=True)

    def errors(self, name="a.md", content="", **kwargs):
        data = content if isinstance(content, bytes) else content.encode("utf-8")
        (self.root / name).write_bytes(data)
        self.git("add", "-f", "-A")
        return check_hidden_chars.check(self.root, **kwargs)[0]

    def check_index(self):
        return check_hidden_chars.check(self.root)[0]

    def run_script(self):
        """Run a copy of the script, as CI does, with the test folder as the repo root."""
        folder = self.root / ".github" / "scripts"
        folder.mkdir(parents=True, exist_ok=True)
        script = shutil.copy(check_hidden_chars.__file__, folder)
        done = subprocess.run([sys.executable, script], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return done.returncode, done.stdout.decode()

    def add_entries(self, *entries):
        lines = "".join(f"{entry}\n" for entry in entries)
        subprocess.run(
            ["git", "update-index", "--index-info"], cwd=self.root, input=lines.encode(), check=True
        )

    def test_each_hidden_character_is_named_with_file_line_and_code_point(self):
        points = [
            *range(0x202A, 0x202F),
            *range(0x2066, 0x206A),
            *range(0x200B, 0x200E),
            0x2060,
            0xFEFF,
            *range(0xE0000, 0xE0080),
        ]
        for point in points:
            with self.subTest(f"U+{point:04X}"):
                self.assertEqual(
                    self.errors(content=f"one\ntwo {chr(point)}x\n"), [f"a.md:2: U+{point:04X}"]
                )

    def test_new_hidden_characters_are_named_with_file_line_and_code_point(self):
        points = [
            *range(0xFE00, 0xFE10),
            *range(0xE0100, 0xE01F0),
            0x200E, 0x200F, 0x061C, 0x00AD, 0x3164,
            *range(0x2061, 0x2065),
        ]
        content = "".join(f"a{chr(point)}b\n" for point in points)
        self.assertEqual(self.errors(content=content), [
            f"a.md:{line}: U+{point:04X}" for line, point in enumerate(points, 1)
        ])

    def test_additional_invisible_ranges_are_rejected(self):
        points = [
            0x034F, *range(0x180B, 0x1810), *range(0x206A, 0x2070), 0xFFA0,
            *range(0xE0080, 0xE0100), *range(0xE01F0, 0xE1000),
        ]
        self.errors(content="".join(f"a{chr(point)}b\n" for point in points))
        code, out = self.run_script()
        self.assertEqual(code, 1, out)
        for line, point in enumerate(points, 1):
            self.assertIn(f"a.md:{line}: U+{point:04X}\n", out)

    def test_normal_korean_and_emoji_pass(self):
        self.assertEqual(self.errors(content="한글 테스트 😀 ❤\ufe0f 👩\u200d💻\n"), [])

    def test_variation_selector_run_fails_in_cli(self):
        self.errors(content="one\na\ufe00\ufe0f\U000e0100\n")
        code, out = self.run_script()
        self.assertEqual(code, 1, out)
        for point in ("U+FE00", "U+FE0F", "U+E0100"):
            self.assertIn(f"a.md:2: {point}", out)

    def test_only_one_emoji_variation_selector_passes(self):
        for text in ("😀\ufe0f", "❤\ufe0f", "\u00a9\ufe0f",
                     "\u2b50\ufe0f", "#\ufe0f\u20e3", "1\ufe0f\u20e3"):
            with self.subTest(ascii(text)):
                self.assertEqual(self.errors(content=text), [])
        for text, expected in (
            ("😀\ufe0f\ufe0f", ["U+FE0F"]),
            ("😀\ufe0f\U000e01ef", ["U+E01EF"]),
            ("😀\ufe0e\ufe0f", ["U+FE0E", "U+FE0F"]),
            ("a\ufe0f", ["U+FE0F"]),
            ("1\ufe0f", ["U+FE0F"]),
            ("\u2607\ufe0f", ["U+FE0F"]),  # not an emoji
            ("\ufe0f", ["U+FE0F"]),
        ):
            with self.subTest(ascii(text)):
                self.assertEqual(self.errors(content=text),
                                 [f"a.md:1: {point}" for point in expected])

    def test_gitattributes_rejects_content_transform_attributes(self):
        for line, attr in (
            ("*.md filter=example", "filter"),
            ("*.md filter", "filter"),
            ('"a b.md" working-tree-encoding=UTF-8', "working-tree-encoding"),
            ("[attr]transform filter=example", "filter"),
        ):
            with self.subTest(line):
                self.assertEqual(self.errors(".gitattributes", "# comment\n" + line + "\n"),
                                 [f".gitattributes:2: prohibited attribute {attr}"])

    def test_git_quoted_adjacency_and_literal_whitespace_paths(self):
        cases = (
            ('"a.md"filter=example', "a.md", "filter", "example"),
            ('"a b.md"filter=example', "a b.md", "filter", "example"),
            ('"a.md"working-tree-encoding=UTF-8', "a.md", "working-tree-encoding", "UTF-8"),
            ('\u00a0#file.md filter=example', "\u00a0#file.md", "filter", "example"),
            ('\v#file.md filter=example', "\v#file.md", "filter", "example"),
            ('"a.md filter=example', '"a.md', "filter", "example"),
            ('"a\\q filter=x" text', '"aq', "filter", 'x"'),
            ('"a\\040b.md"filter=example', "a b.md", "filter", "example"),
        )
        for line, path, attr, value in cases:
            with self.subTest(ascii(line)):
                errors = self.errors(".gitattributes", line + "\n")
                result = subprocess.check_output(
                    ["git", "check-attr", "-z", attr, "--", path], cwd=self.root
                )
                self.assertEqual(result.split(b"\0"), [path.encode(), attr.encode(), value.encode(), b""])
                self.assertEqual(errors, [f".gitattributes:1: prohibited attribute {attr}"])

    def test_gitattributes_ignores_comments_paths_and_unset_attributes(self):
        content = ('# *.md filter=example\n'
                   'filter=example text\n'
                   '"working-tree-encoding=example path" text\n'
                   '*.md text -filter !working-tree-encoding\n'
                   '*.md custom-filter=example\n')
        self.assertEqual(self.errors(".gitattributes", content), [])

    def test_gitattributes_name_in_any_case(self):
        # Git reads the file under any case when the file system ignores case (macOS, Windows).
        self.assertEqual(self.errors(".GitAttributes", "*.md filter=example\n"),
                         [".GitAttributes:1: prohibited attribute filter"])

    def test_nested_gitattributes_checks_index_and_worktree(self):
        (self.root / "docs").mkdir()
        self.errors("docs/.gitattributes", '"*.md"filter=example\n')
        (self.root / "docs/.gitattributes").write_text('"*.md"working-tree-encoding=UTF-8\n')
        self.assertEqual(self.check_index(), [
            "docs/.gitattributes:1: prohibited attribute filter",
            "docs/.gitattributes:1: prohibited attribute working-tree-encoding",
        ])

    def test_invisible_filename_is_escaped_in_diagnostics(self):
        self.assertEqual(self.errors("a\ufe00b.md"),
                         ["a\\ufe00b.md (file name): U+FE00"])

    def test_main_exits_1_and_does_not_print_the_character(self):
        self.errors(content="x\u202ey\u200bz\U000e0041\n")
        out = io.StringIO()
        with mock.patch.object(check_hidden_chars, "ROOT", self.root):
            with contextlib.redirect_stdout(out):
                self.assertEqual(check_hidden_chars.main(), 1)
        for point in ("U+202E", "U+200B", "U+E0041"):
            self.assertIn(f"a.md:1: {point}", out.getvalue())
        self.assertIsNone(check_hidden_chars.HIDDEN.search(out.getvalue()))

    def test_visible_non_ascii_passes(self):
        text = "한국어 日本語 é العربية ─│ → “q” 😀 👍🏽 ❤\ufe0f 🇰🇷 1\ufe0f\u20e3\n"
        self.assertEqual(self.errors(content=text), [])

    def test_joiner_between_emoji_passes(self):
        for emoji in (
            "👩\u200d👩\u200d👧\u200d👦",
            "🏳\ufe0f\u200d🌈",
            "👩🏽\u200d💻",
            "🏃🏽\u200d♀\ufe0f\u200d➡\ufe0f",
            "❤\ufe0f\u200d🔥",
            "🙂\u200d↔\ufe0f",
            "🐈\u200d⬛",
        ):
            with self.subTest(ascii(emoji)):
                self.assertEqual(self.errors(content=emoji), [])

    def test_joiner_anywhere_else_fails(self):
        for text in (
            "a\u200db",
            "한\u200d글",
            "😀\u200da",
            "a\u200d😀",
            "😀\u200d",
            "😀\u200d\n😀",
            "😀\u200d\u200d😀",
            "─\u200d─",
        ):
            with self.subTest(ascii(text)):
                self.assertEqual(self.errors(content=text), ["a.md:1: U+200D"])

    def test_nonemoji_selector_and_joiner_both_fail(self):
        self.assertEqual(self.errors(content="a\ufe0f\u200d😀"),
                         ["a.md:1: U+200D", "a.md:1: U+FE0F"])

    def test_other_hidden_characters_between_emoji_fail(self):
        self.assertEqual(self.errors(content="😀\u200b😀"), ["a.md:1: U+200B"])

    def test_only_one_byte_order_mark_at_the_start_passes(self):
        self.assertEqual(self.errors(content="\ufefftext\n"), [])
        self.assertEqual(self.errors(content="\ufeff\ufefftext\n"), ["a.md:1: U+FEFF"])

    def test_allowlist_covers_only_the_named_file_and_code_point(self):
        allowed = {("a.md", 0x200B)}
        self.assertEqual(self.errors(content="\u200b\u202e", allowed=allowed), ["a.md:1: U+202E"])
        self.assertIn("b.md:1: U+200B", self.errors("b.md", "\u200b", allowed=allowed))

    def test_unusual_file_names_are_read(self):
        self.assertEqual(self.errors("한글 이름.md", "\u200b"), ["한글 이름.md:1: U+200B"])
        self.assertIn("new\\nline.md:1: U+200B", self.errors("new\nline.md", "\u200b"))

    def test_hidden_character_in_a_file_name_fails(self):
        self.assertEqual(self.errors("a\u202eb.md"), ["a\\u202eb.md (file name): U+202E"])

    def test_binary_is_skipped_only_for_known_types(self):
        for data in (b"\x00\xe2\x80\xae", b"\xff\xfe"):
            with self.subTest(data):
                self.assertEqual(self.errors("a.png", data), [])
                self.assertEqual(check_hidden_chars.check(self.root)[1], ["a.png"])
        self.assertEqual(self.errors("a.png", "\u202e"), ["a.png:1: U+202E"])

    def test_text_file_that_is_not_utf8_fails(self):
        for data in (b"text\x00", "text".encode("utf-16"), b"caf\xe9"):
            with self.subTest(data):
                self.assertEqual(
                    self.errors(content=data), ["a.md: not UTF-8 text, and not a known binary type"]
                )

    def test_gitattributes_cannot_hide_the_committed_bytes(self):
        self.errors(content="x\u202ey\n")
        (self.root / ".gitattributes").write_text("a.md working-tree-encoding=UTF-7\n")
        (self.root / "a.md").unlink()
        self.git("add", ".gitattributes")
        self.git("checkout", "--", "a.md")
        # The file on disk is now plain ASCII. Only the stored bytes show the character.
        self.assertTrue((self.root / "a.md").read_bytes().isascii())
        self.assertEqual(self.check_index(), [
            ".gitattributes:1: prohibited attribute working-tree-encoding",
            "a.md:1: U+202E",
        ])

    def test_edit_that_is_not_staged_is_checked(self):
        self.errors(content="clean\n")
        (self.root / "a.md").write_text("x\u200by\n", encoding="utf-8")
        self.assertEqual(self.check_index(), ["a.md:1: U+200B"])

    def test_file_deleted_on_disk_is_still_checked(self):
        self.errors(content="\u200b")
        (self.root / "a.md").unlink()
        self.assertEqual(self.check_index(), ["a.md:1: U+200B"])

    def test_unreadable_file_fails(self):
        self.errors(content="clean\n")
        (self.root / "a.md").unlink()
        (self.root / "a.md").mkdir()
        errors, _ = check_hidden_chars.check(self.root)
        self.assertEqual(len(errors), 1)
        self.assertIn("a.md: cannot be read", errors[0])

    def test_object_missing_from_git_fails(self):
        self.add_entries(f"100644 {'1' * 40} 0\tgone.md")
        self.assertEqual(
            self.check_index(), ["gone.md: cannot be read (git has no object for it)"]
        )

    def test_submodule_fails_with_the_reason(self):
        self.add_entries(f"160000 {'1' * 40} 0\tsub")
        self.assertEqual(
            self.check_index(), ["sub: is a submodule, so its files cannot be checked here"]
        )

    def test_every_side_of_a_merge_conflict_is_checked(self):
        ids = []
        for content in (b"base\n", b"ours\n", "x\u202ey\n".encode()):
            made = subprocess.run(
                ["git", "hash-object", "-w", "--stdin"],
                cwd=self.root, input=content, stdout=subprocess.PIPE, check=True,
            )
            ids.append(made.stdout.decode().strip())
        self.add_entries(*(f"100644 {i} {stage}\ta.md" for stage, i in enumerate(ids, 1)))
        self.assertEqual(self.check_index(), ["a.md:1: U+202E"])

    def test_exit_code_of_the_script(self):
        self.errors(content="clean\n")
        code, out = self.run_script()
        self.assertEqual(code, 0)
        self.assertIn("PASS", out)
        self.errors(content="x\u202ey\n")
        code, out = self.run_script()
        self.assertEqual(code, 1)
        self.assertIn("a.md:1: U+202E", out)

    def test_script_does_not_pass_when_git_fails(self):
        self.errors(content="clean\n")
        (self.root / ".git" / "index").write_bytes(b"broken")
        code, out = self.run_script()
        self.assertNotEqual(code, 0)
        self.assertNotIn("PASS", out)

    def test_symlink_is_not_followed_but_its_target_path_is_checked(self):
        with tempfile.TemporaryDirectory() as outside:
            target = pathlib.Path(outside, "hidden.md")
            target.write_text("\u202e", encoding="utf-8")
            (self.root / "link").symlink_to(target)
            (self.root / "bad").symlink_to("x\u200by")
            self.assertEqual(self.errors(), ["bad:1: U+200B"])


if __name__ == "__main__":
    unittest.main()

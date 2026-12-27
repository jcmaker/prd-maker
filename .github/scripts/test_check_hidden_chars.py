"""Tests for check_hidden_chars.py.

Hidden characters are written as escapes here, so the check passes on this file.

Run with: python3 .github/scripts/test_check_hidden_chars.py
"""

import contextlib
import io
import pathlib
import subprocess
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
            "a\ufe0f\u200d😀",
            "─\u200d─",
        ):
            with self.subTest(ascii(text)):
                self.assertEqual(self.errors(content=text), ["a.md:1: U+200D"])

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

    def test_unreadable_file_fails(self):
        self.errors()
        (self.root / "a.md").unlink()
        errors, _ = check_hidden_chars.check(self.root)
        self.assertEqual(len(errors), 1)
        self.assertIn("a.md: cannot be read", errors[0])

    def test_symlink_is_not_followed_but_its_target_path_is_checked(self):
        with tempfile.TemporaryDirectory() as outside:
            target = pathlib.Path(outside, "hidden.md")
            target.write_text("\u202e", encoding="utf-8")
            (self.root / "link").symlink_to(target)
            (self.root / "bad").symlink_to("x\u200by")
            self.assertEqual(self.errors(), ["bad:1: U+200B"])


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Fail when a tracked file carries characters a reviewer cannot see.

Bidirectional controls, zero-width characters and Unicode tag characters can
hide an instruction from human review and still reach the model. CI and
scripts/check-all.sh both call this script. It checks every file listed by
`git ls-files`, its name included. A symbolic link is not followed: the target
path it stores is checked instead.

Usage: python3 .github/scripts/check_hidden_chars.py
Exit 0 if nothing is hidden, 1 otherwise.
"""

import os
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]

# Files that need a hidden character on purpose: (path from the repo root, code point).
# Example: ("docs/flags.md", 0xE0067). Say why next to each entry.
ALLOWED = set()

# Only these may be binary. Any other file that is not UTF-8 text fails, so a
# stray NUL byte or another encoding cannot turn the check off for a file.
BINARY_SUFFIXES = {".gif", ".ico", ".jpeg", ".jpg", ".pdf", ".png", ".webp"}

# U+200D also joins emoji into one picture (family, rainbow flag). One joiner
# directly between two emoji is fine. Anywhere else it is hidden.
EMOJI = "[\u2194\u2195\u2600-\u27bf\u2b1b\U0001f300-\U0001faff]"
EMOJI_JOINER = rf"(?:(?<={EMOJI})|(?<={EMOJI}\ufe0f))\u200d(?={EMOJI})"
HIDDEN = re.compile(
    rf"(?!{EMOJI_JOINER})"
    "[\u202a-\u202e\u2066-\u2069\u200b-\u200d\u2060\ufeff\U000e0000-\U000e007f]"
)


def printable(name):
    """Escape what a terminal would not show, so the report hides nothing itself."""
    return "".join(c if c.isprintable() else c.encode("unicode_escape").decode() for c in name)


def check(root, allowed=ALLOWED):
    """Check every tracked file under root. Returns (errors, skipped binary files)."""
    listing = subprocess.run(["git", "ls-files", "-z"], cwd=root, stdout=subprocess.PIPE, check=True)
    errors, skipped = [], []
    for raw in listing.stdout.split(b"\0")[:-1]:
        name = os.fsdecode(raw)
        shown = printable(name)

        def report(text, where):
            for char in sorted(set(HIDDEN.findall(text))):
                if (name, ord(char)) not in allowed:
                    errors.append(f"{shown}{where}: U+{ord(char):04X}")

        report(name, " (file name)")

        path = pathlib.Path(root, name)
        try:
            data = os.fsencode(os.readlink(path)) if path.is_symlink() else path.read_bytes()
        except OSError as e:
            errors.append(f"{shown}: cannot be read ({e.strerror})")
            continue
        try:
            text = data.decode("utf-8-sig")  # drops one byte-order mark at the start
        except UnicodeDecodeError:
            text = None
        if text is None or "\0" in text:
            if path.suffix.lower() in BINARY_SUFFIXES:
                skipped.append(shown)
            else:
                errors.append(f"{shown}: not UTF-8 text, and not a known binary type")
            continue
        for number, line in enumerate(text.split("\n"), 1):
            report(line, f":{number}")
    return errors, skipped


def main():
    print("== hidden character checks ==")
    errors, skipped = check(ROOT)
    for name in skipped:
        print(f"skipped binary file: {name}")
    if errors:
        for e in errors:
            print(f"FAIL - {e}")
        print("\nHidden character checks failed.")
        return 1
    print("PASS - no hidden characters in tracked files.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

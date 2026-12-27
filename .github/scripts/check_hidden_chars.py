#!/usr/bin/env python3
"""Fail when a tracked file carries characters a reviewer cannot see.

Bidirectional controls, zero-width characters and Unicode tag characters can
hide an instruction from human review and still reach the model. CI and
scripts/check-all.sh both call this script. It checks every file listed by
`git ls-files`, its name included, in two copies:

- the bytes stored in git, because .gitattributes can make the file on disk differ
- the file on disk, so an edit that is not staged yet is checked too

A symbolic link is not followed: the target path it stores is checked instead.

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

SUBMODULE = b"160000"  # the mode git gives a submodule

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


def git(root, *args, stdin=None):
    return subprocess.run(
        ["git", *args], cwd=root, input=stdin, stdout=subprocess.PIPE, check=True
    ).stdout


def read_blobs(root, ids):
    """Read all blobs with one git process. Returns {id: bytes}, without the ones git lacks."""
    out = git(root, "cat-file", "--batch", stdin=b"".join(i + b"\n" for i in ids))
    blobs, pos = {}, 0
    for blob_id in ids:
        end = out.index(b"\n", pos)
        header, pos = out[pos:end].split(), end + 1
        if header[-1] != b"missing":
            size = int(header[2])
            blobs[blob_id] = out[pos : pos + size]
            pos += size + 1
    return blobs


def check(root, allowed=ALLOWED):
    """Check every tracked file under root. Returns (errors, skipped binary files)."""
    entries = []
    for entry in git(root, "ls-files", "-s", "-z").split(b"\0")[:-1]:
        info, raw = entry.split(b"\t", 1)
        mode, blob_id, _stage = info.split()
        entries.append((os.fsdecode(raw), mode, blob_id))
    blobs = read_blobs(root, [i for _, mode, i in entries if mode != SUBMODULE])

    # Dicts keep the order and drop repeats: the same line is often found in both copies.
    errors, skipped = {}, {}
    for name, mode, blob_id in entries:
        shown = printable(name)

        def report(text, where):
            for char in sorted(set(HIDDEN.findall(text))):
                if (name, ord(char)) not in allowed:
                    errors[f"{shown}{where}: U+{ord(char):04X}"] = True

        report(name, " (file name)")
        if mode == SUBMODULE:
            errors[f"{shown}: is a submodule, so its files cannot be checked here"] = True
            continue

        copies = []
        if blob_id in blobs:
            copies.append(blobs[blob_id])
        else:
            errors[f"{shown}: cannot be read (git has no object for it)"] = True
        path = pathlib.Path(root, name)
        try:
            copies.append(os.fsencode(os.readlink(path)) if path.is_symlink() else path.read_bytes())
        except FileNotFoundError:
            pass  # deleted but not staged: the staged copy is still checked
        except OSError as e:
            errors[f"{shown}: cannot be read ({e.strerror})"] = True

        for data in dict.fromkeys(copies):
            try:
                text = data.decode("utf-8-sig")  # drops one byte-order mark at the start
            except UnicodeDecodeError:
                text = None
            if text is None or "\0" in text:
                if path.suffix.lower() in BINARY_SUFFIXES:
                    skipped[shown] = True
                else:
                    errors[f"{shown}: not UTF-8 text, and not a known binary type"] = True
                continue
            for number, line in enumerate(text.split("\n"), 1):
                report(line, f":{number}")
    return list(errors), list(skipped)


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

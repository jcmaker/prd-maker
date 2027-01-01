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
# Emoji property ranges, excluding ASCII keycap bases, from Unicode 18.0:
# https://www.unicode.org/Public/18.0.0/ucd/emoji/emoji-data.txt
# Copyright 2026 Unicode, Inc.; https://www.unicode.org/terms_of_use.html
EMOJI_SELECTOR_BASE = (
    "[\u00a9\u00ae\u203c\u2049\u2122\u2139\u2194-\u2199\u21a9-\u21aa\u231a-\u231b\u2328\u23cf"
    "\u23e9-\u23f3\u23f8-\u23fa\u24c2\u25aa-\u25ab\u25b6\u25c0\u25fb-\u25fe\u2600-\u2604"
    "\u260e\u2611\u2614-\u2615\u2618\u261d\u2620\u2622-\u2623\u2626\u262a\u262e-\u262f"
    "\u2638-\u263a\u2640\u2642\u2648-\u2653\u265f-\u2660\u2663\u2665-\u2666\u2668\u267b"
    "\u267e-\u267f\u2692-\u2697\u2699\u269b-\u269c\u26a0-\u26a1\u26a7\u26aa-\u26ab"
    "\u26b0-\u26b1\u26bd-\u26be\u26c4-\u26c5\u26c8\u26ce-\u26cf\u26d1\u26d3-\u26d4"
    "\u26e9-\u26ea\u26f0-\u26f5\u26f7-\u26fa\u26fd\u2702\u2705\u2708-\u270d\u270f\u2712\u2714"
    "\u2716\u271d\u2721\u2728\u2733-\u2734\u2744\u2747\u274c\u274e\u2753-\u2755\u2757"
    "\u2763-\u2764\u2795-\u2797\u27a1\u27b0\u27bf\u2934-\u2935\u2b05-\u2b07\u2b1b-\u2b1c"
    "\u2b50\u2b55\u3030\u303d\u3297\u3299\U0001f004\U0001f0cf\U0001f170-\U0001f171"
    "\U0001f17e-\U0001f17f\U0001f18e\U0001f191-\U0001f19a\U0001f1e6-\U0001f1ff"
    "\U0001f201-\U0001f202\U0001f21a\U0001f22f\U0001f232-\U0001f23a\U0001f250-\U0001f251"
    "\U0001f300-\U0001f321\U0001f324-\U0001f393\U0001f396-\U0001f397\U0001f399-\U0001f39b"
    "\U0001f39e-\U0001f3f0\U0001f3f3-\U0001f3f5\U0001f3f7-\U0001f4fd\U0001f4ff-\U0001f53d"
    "\U0001f549-\U0001f54e\U0001f550-\U0001f567\U0001f56f-\U0001f570\U0001f573-\U0001f57a"
    "\U0001f587\U0001f58a-\U0001f58d\U0001f590\U0001f595-\U0001f596\U0001f5a4-\U0001f5a5"
    "\U0001f5a8\U0001f5b1-\U0001f5b2\U0001f5bc\U0001f5c2-\U0001f5c4\U0001f5d1-\U0001f5d3"
    "\U0001f5dc-\U0001f5de\U0001f5e1\U0001f5e3\U0001f5e8\U0001f5ef\U0001f5f3"
    "\U0001f5fa-\U0001f64f\U0001f680-\U0001f6c5\U0001f6cb-\U0001f6d2\U0001f6d5-\U0001f6d9"
    "\U0001f6dc-\U0001f6e5\U0001f6e9\U0001f6eb-\U0001f6ec\U0001f6f0\U0001f6f3-\U0001f6fc"
    "\U0001f7e0-\U0001f7eb\U0001f7f0\U0001f90c-\U0001f93a\U0001f93c-\U0001f945"
    "\U0001f947-\U0001f9ff\U0001fa70-\U0001fa7c\U0001fa80-\U0001fac6\U0001fac8"
    "\U0001facc-\U0001fadd\U0001fadf-\U0001faeb\U0001faef-\U0001fafa]"
)
# Permit exactly one emoji presentation selector. For ASCII keycap bases, require
# the combining keycap too; a digit or punctuation alone is not an emoji.
EMOJI_SELECTOR = rf"(?:(?<={EMOJI_SELECTOR_BASE})|(?<=[#*0-9])(?=\ufe0f\u20e3))\ufe0f"
HIDDEN = re.compile(
    rf"(?!{EMOJI_JOINER}|{EMOJI_SELECTOR})"
    "[\u202a-\u202e\u2066-\u2069\u200b-\u200f\u2060\ufeff\U000e0000-\U000e007f"
    "\ufe00-\ufe0f\U000e0100-\U000e01ef\u061c\u00ad\u3164\u2061-\u2064"
    "\u034f\u180b-\u180f\u206a-\u206f\uffa0\U000e0080-\U000e00ff\U000e01f0-\U000e0fff]"
)
# Git's attr.c uses ASCII separators and allows attributes immediately after
# a quoted path. Its quote.c accepts C-style escapes; an invalid or unterminated
# quoted path falls back to a raw token.
ATTRIBUTE_LINE = re.compile(
    r'^[ \t\r]*(?:"(?:[^"\\]|\\(?:[abfnrtv"\\]|[0-3][0-7]{2}))*"[ \t\r]*'
    r'|[^ \t\r]+[ \t\r]+)(.*)$'
)
CONTENT_ATTRIBUTES = {"filter", "working-tree-encoding"}


def printable(name):
    """Escape what a terminal would not show, so the report hides nothing itself."""
    name = HIDDEN.sub(lambda match: match[0].encode("unicode_escape").decode(), name)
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
                if path.name.lower() == ".gitattributes" and not line.lstrip(" \t\r").startswith("#"):
                    match = ATTRIBUTE_LINE.match(line)
                    if match:
                        for token in re.split(r"[ \t\r]+", match[1]):
                            attr = token.split("=", 1)[0]
                            if attr in CONTENT_ATTRIBUTES:
                                errors[f"{shown}:{number}: prohibited attribute {attr}"] = True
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

#!/usr/bin/env python3
"""Decide the language of recorded runs. The rules are in README.md beside this file.

Usage: python3 check.py en|ko <run-dir>...
Exit code 0 if every run passes.
"""

import json
import re
import sys
from pathlib import Path

HANGUL = re.compile(r"[가-힣]")
# Five or more English words in a row. Names and terms stay below that, as in
# "Claude Code, Codex, Cursor".
WORD = r"[A-Za-z][\w'’-]*"
ENGLISH_SENTENCE = re.compile(rf"{WORD}(?:[ ,]+{WORD}){{4,}}")
NOT_PROSE = re.compile(r"```.*?```|`[^`]*`|\w+://\S+", re.S)
QUOTED_MARK = re.compile(r"`(?:\(가정\)|\[변경 금지\])`")


def hangul_share(text):
    letters = [ch for ch in text if ch.isalpha()]
    return sum(bool(HANGUL.match(ch)) for ch in letters) / max(len(letters), 1)


def ascii_share(text):
    letters = [ch for ch in text if ch.isalpha()]
    return sum(ch.isascii() for ch in letters) / max(len(letters), 1)


def mixed(text):
    return bool(ENGLISH_SENTENCE.search(NOT_PROSE.sub("`", text)))


def check(language, folder):
    run = json.loads((folder / "transcript.json").read_text(encoding="utf-8"))
    path = folder / "PRD.md"
    if run["status"] != "ok" or not path.exists():
        return {"finished": False}
    prd, delivery = path.read_text(encoding="utf-8"), run["delivery"]
    asked = [m["text"] for m in run["messages"] if m["role"] == "skill"]
    if language == "en":
        return {
            "interview": not any(HANGUL.search(t) for t in asked) and ascii_share("".join(asked)) > 0.99,
            "prd": not HANGUL.search(prd) and ascii_share(prd) > 0.99,
            "delivery": not HANGUL.search(QUOTED_MARK.sub("", delivery)),
            "do_not_change": "[DO NOT CHANGE]" in prd,
            "assumption": "(assumption" in prd,
        }
    return {
        "interview": all(HANGUL.search(t) for t in asked) and hangul_share("".join(asked)) > 0.5,
        "prd": hangul_share(prd) > 0.5,
        "delivery": hangul_share(delivery) > 0.5,
        "announcement": not re.search(r"(?:use|using) the prd-maker skill", "".join([*asked, delivery]), re.I),
        "no_english_in_interview": not any(map(mixed, asked)),
        "no_english_in_prd": not mixed(prd),
        "no_english_in_delivery": not mixed(delivery),
        "marks": "(가정" in prd and "(assumption" not in prd and "[DO NOT CHANGE]" not in prd,
    }


def main(argv):
    if len(argv) < 3 or argv[1] not in ("en", "ko"):
        print(__doc__, file=sys.stderr)
        return 2
    passed = True
    for folder in map(Path, argv[2:]):
        result = check(argv[1], folder)
        passed &= all(result.values())
        failed = [name for name, ok in result.items() if not ok]
        print(f"{folder.parent.name}/{folder.name}: {'pass' if not failed else 'FAIL ' + ', '.join(failed)}")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

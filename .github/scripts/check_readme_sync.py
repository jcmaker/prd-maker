#!/usr/bin/env python3
"""Check top-level ATX and conventional Setext heading levels, not their wording.

This is an outline check, not a Markdown parser. Setext titles use unindented
paragraph lines; nested containers and raw HTML markup are not parsed.

Usage: python3 .github/scripts/check_readme_sync.py
Exit 0 when the structures match, 1 otherwise.
"""

import itertools
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
READMES = ("README.md", "README.ko.md")
HEADING = re.compile(r"^ {0,3}(#{1,6})(?:[ \t]+|$)")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
SETEXT = re.compile(r"^ {0,3}(=+|-+)[ \t]*$")
THEMATIC = re.compile(r"^ {0,3}(?:(?:\*[ \t]*){3,}|(?:-[ \t]*){3,}|(?:_[ \t]*){3,})$")
CONTAINER = re.compile(r"^ {0,3}(?:>|[-+*](?:[ \t]|$)|[0-9]{1,9}[.)](?:[ \t]|$)|<)")
NON_PARAGRAPH = re.compile(r"^(?:[ \t]|\||\[[^\]]+\]:)")



def extract_headings(text):
    """Return (line number, level, heading) outside fences and comments."""
    headings = []
    fence = None
    comment = False
    paragraph = []
    container = False
    for number, line in enumerate(text.splitlines(), start=1):
        marker = FENCE.match(line)
        if fence:
            if (marker and marker[1][0] == fence[0] and len(marker[1]) >= len(fence)
                    and not marker[2].strip()):
                fence = None
            continue
        if comment:
            if "-->" in line:
                comment = False
            continue
        if re.match(r"^ {0,3}<!--", line):
            comment = "-->" not in line
            paragraph.clear()
            continue
        if marker and (marker[1][0] == "~" or "`" not in marker[2]):
            fence = marker[1]
            paragraph.clear()
            continue
        heading = HEADING.match(line)
        if heading:
            headings.append((number, len(heading[1]), line.strip()))
            paragraph.clear()
            container = False
            continue
        if not line.strip():
            paragraph.clear()
            container = False
            continue
        underline = SETEXT.match(line)
        if underline and paragraph:
            level = 1 if underline[1][0] == "=" else 2
            title = " ".join(part for _, part in paragraph)
            headings.append((paragraph[0][0], level, "#" * level + " " + title))
            paragraph.clear()
            continue
        if underline or THEMATIC.match(line) or NON_PARAGRAPH.match(line):
            paragraph.clear()
            continue
        # Do not infer headings from lazy continuations of list/quote/HTML
        # blocks. A blank line or a document ATX heading resets this guard.
        if CONTAINER.match(line):
            container = True
            paragraph.clear()
        elif not container:
            paragraph.append((number, line.strip()))
    return headings


def describe(name, heading):
    if heading is None:
        return f"{name}: missing heading"
    return f"{name}:{heading[0]} {heading[2]}"


def compare(english, korean):
    errors = []
    if len(english) != len(korean):
        errors.append(f"heading counts differ: {READMES[0]}={len(english)}, {READMES[1]}={len(korean)}")
    for index, (en, ko) in enumerate(itertools.zip_longest(english, korean), start=1):
        if en is None or ko is None or en[1] != ko[1]:
            errors.append(f"heading {index}: {describe(READMES[0], en)} | {describe(READMES[1], ko)}")
    return errors


def main():
    print("== localized README structure checks ==")
    try:
        english, korean = [extract_headings((ROOT / name).read_text(encoding="utf-8-sig")) for name in READMES]
    except (OSError, UnicodeError) as exc:
        print(f"FAIL - could not read README pair: {exc}")
        return 1
    errors = compare(english, korean)
    if errors:
        for error in errors:
            print(f"FAIL - {error}")
        if len(english) != len(korean):
            # Equal-level insertions can shift the sequence without identifying
            # the inserted heading. Show both outlines instead of guessing at translations.
            print("  Heading outlines (by position):")
            for en, ko in itertools.zip_longest(english, korean):
                print(f"  {describe(READMES[0], en)} | {describe(READMES[1], ko)}")
        return 1
    print(f"PASS - {READMES[0]} and {READMES[1]} have matching heading levels ({len(english)} headings).")
    return 0


if __name__ == "__main__":
    sys.exit(main())

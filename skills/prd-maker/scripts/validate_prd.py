#!/usr/bin/env python3
"""Deterministic structure linter for PRD.md files produced by the prd-maker skill.

Structural checks are language-agnostic: they match markdown structure and
numbers only, never heading words, because the generated PRD is written in the
user's language. The two word lists (template placeholders, vague words) cover
Korean and English only.
Fenced code blocks (``` ... ``` or ~~~ ... ~~~) are stripped before all
checks — including the ASSUMPTIONS listing — so markdown examples inside
the PRD cannot cause false failures.

Usage:
    python3 validate_prd.py <path-to-PRD.md>

Exit codes:
    0 - all 6 checks pass
    1 - at least one check failed
    2 - usage error (missing argument, file not found, or not valid UTF-8)
"""

import re
import sys
from pathlib import Path

# Windows consoles often default to cp1252, which can't encode Korean text.
# Force UTF-8 for stdout/stderr so the linter works cross-platform.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

HEADING_RE = re.compile(r"^## ")
NUMBERED_SECTION_RE = re.compile(r"^## ([1-7])\.")
NON_GOAL_ITEM_RE = re.compile(r"^\s*(?:- |\* )")
PHASE_RE = re.compile(r"^### ")
CHECKBOX_RE = re.compile(r"^\s*- \[[ xX]\]")
NUMBERED_ITEM_RE = re.compile(r"^\d+\.")
ASSUMPTION_RE = re.compile(r"\(가정\)|\(assumption\)", re.IGNORECASE)
INLINE_CODE_RE = re.compile(r"`[^`]*`")

REQUIRED_SECTIONS = list(range(1, 8))
MIN_NON_GOALS = 3
MAX_REQUIREMENTS_PER_PHASE = 50
ADVISORY_REQUIREMENTS_THRESHOLD = 30

# Bracketed slots of the skeleton in references/prd-template.md, each with its
# English counterpart. test_validate_prd.py compares the Korean column with the
# skeleton, so editing only one of the two fails the tests.
TEMPLATE_SLOTS = [
    ("제품 이름", "Product Name"),
    (
        '문제와 목표 2~3문장 — "왜" 포함',
        'Problem and goal in 2–3 sentences — include the "why"',
    ),
    (
        "누가, 어떤 상황에서, 무엇을 이루려고",
        "Who, in what situation, trying to accomplish what",
    ),
    ("기능명", "Feature Name"),
    ("한 문단", "One paragraph"),
    ("X", "X"),
    ("결정", "Decision"),
    ("근거", "Rationale"),
    (
        "필요 시 `[변경 금지]` 또는 `(가정)`",
        "`[DO NOT CHANGE]` or `(assumption)` if needed",
    ),
    ("저장/표시할 정보 목록", "List of information to store/display"),
    ("이름", "Name"),
    ("1문장", "One sentence"),
    ("기계 검증 가능한 항목", "Machine-verifiable item"),
    ("측정 가능한 지표", "Measurable metric"),
    ("(가정)", "(assumption)"),
]
# `[X]` is also a common button label, so it only counts in the words the
# skeleton puts around it.
X_SLOT = (
    r"이번 버전에서 (?P<x1>\[X\])[은는] 구현하지"
    r"|Phase \d+의 (?P<x2>\[X\]) 필요"
    r"|^\s*(?:[-*+]\s+)?(?:In this version, )?(?P<x3>\[X\]) (?:is|are) not implemented"
    r"|requires Phase \d+['’]s (?P<x4>\[X\])(?=[).,]|\s*$)"
)
# TODO, TBD and ??? are ordinary words inside a sentence. They count as markers
# when followed by a colon, or when they are all there is up to the end of the
# line or table cell, counting from its start, a colon, a dash, or the end of a
# sentence or slot.
MARKER = r"(?:TODO|TBD|\?{3,})"
MARKER_SLOT = (
    rf"(?<![\w/-])(?<!\w\.)_{{0,2}}(?P<labeled>{MARKER})(?:\([^()]*\))?[*_~\]]*[:：]"
    rf"|\]\(\s*(?P<target>{MARKER})\s*\)"
    r"|(?:^\s*(?:(?:>|#+|[-*+]|\d+[.)])\s+)*(?:\[[ xX]\]\s)?"
    r"|(?<=[|:：])|(?<=[.!?。\]])\s|(?<=\s[—–-])\s|(?<=<!--))"
    rf"[\s*_~\[(]*(?P<alone>{MARKER})[*_~\])]*"
    r"(?:\s*\((?:가정|assumption)\))?[\s.,;!。…]*(?=$|\||-->)"
)
PLACEHOLDER_RE = re.compile(
    "(?P<slot>(?i:"
    + "|".join(
        re.escape(f"[{name}]") for slot in TEMPLATE_SLOTS for name in slot if name != "X"
    )
    + f"))|{X_SLOT}|{MARKER_SLOT}"
)

# A link target has no spaces, and `[지표](가정)` or `[시안](TODO)` is a leftover.
LINK_TARGET = (
    r"(?!(?:가정|assumption|TODO|TBD|\?{3,})\s*(?:\)|$))"
    r"(?:<[^<>]*>|[^\s<]\S*?)(?:\s+(?:\"[^\"]*\"|'[^']*'))?\s*"
)
# The lookahead lets a link nested in other brackets match on its own.
LINK_RE = re.compile(
    r"(?=(?P<whole>\[(?P<text>(?:[^\[\]]|\[[^\[\]]*\])*)\]"
    rf"(?:(?P<inline>\({LINK_TARGET}\))|\[(?P<label>[^\[\]]*)\])?))"
)
LINK_DEFINITION_RE = re.compile(rf"^ {{0,3}}\[([^\[\]]+)\]:\s*{LINK_TARGET}$")

COMMENT_RE = re.compile(r"<!--.*?(?:-->|\Z)", re.DOTALL)

VAGUE_WORD_RE = re.compile(
    r"직관적|빠르게|깔끔한"
    r"|(?<![A-Za-z0-9-])(?:intuitive|fast|user-friendly|seamless|robust)(?![A-Za-z0-9-])",
    re.IGNORECASE,
)
# A digit, a unit, or inline code makes the criterion checkable.
MEASURABLE_RE = re.compile(
    r"\d|%|`[^`]+`"
    r"|\b(?:ms|milliseconds?|(?<!the )seconds?|minutes?|hours?|percent)\b"
    r"|(?:초|분|시간)\s*(?:이내|안에|내에|만에|미만|이하)",
    re.IGNORECASE,
)


def strip_fenced_blocks(lines):
    """Blank out lines inside fenced code blocks (and the ``` or ~~~ fence lines
    themselves), keeping list indices stable so reported line numbers stay
    correct.
    """
    stripped = []
    fence_char = None
    for line in lines:
        stripped_line = line.lstrip()
        if fence_char is None:
            if stripped_line.startswith("```"):
                fence_char = "```"
                stripped.append("")
            elif stripped_line.startswith("~~~"):
                fence_char = "~~~"
                stripped.append("")
            else:
                stripped.append(line)
        else:
            if stripped_line.startswith(fence_char):
                fence_char = None
            stripped.append("")
    return stripped


def find_section_body(lines, section_num):
    """Return the body lines (list of (line_no, text)) of `## <section_num>.` up
    to (but not including) the next `## ` heading, or None if the heading is
    not present.
    """
    heading_re = re.compile(r"^## " + str(section_num) + r"\.")
    start = None
    for i, line in enumerate(lines):
        if heading_re.match(line):
            start = i
            break
    if start is None:
        return None
    end = len(lines)
    for i in range(start + 1, len(lines)):
        if HEADING_RE.match(lines[i]):
            end = i
            break
    return [(idx + 1, lines[idx]) for idx in range(start + 1, end)]


def find_phase_blocks(section_body):
    """Given a section's body lines (list of (line_no, text)), return a list of
    (phase_title, block_lines) for each `### ` phase heading found. block_lines
    is the list of (line_no, text) belonging to that phase, up to the next
    `### ` or end of section body.
    """
    phases = []
    current_title = None
    current_block = []
    for line_no, text in section_body:
        if PHASE_RE.match(text):
            if current_title is not None:
                phases.append((current_title, current_block))
            current_title = text[len("### "):].strip()
            current_block = []
        else:
            if current_title is not None:
                current_block.append((line_no, text))
    if current_title is not None:
        phases.append((current_title, current_block))
    return phases


def check1_agent_header(lines):
    non_empty = [(i + 1, l) for i, l in enumerate(lines) if l.strip() != ""]
    first_five = non_empty[:5]
    for line_no, text in first_five:
        if text.strip().startswith("> "):
            return True, f"blockquote header found on line {line_no}."
    return (
        False,
        "no blockquote line (`> ...`) found within the first 5 non-empty lines.",
    )


def find_empty_sections(lines, raw_lines):
    """Return the headings of numbered sections holding only blank lines and HTML
    comments. Sections 4 and 6 are skipped: checks 3-5 are stricter there.
    """
    empty = []
    for num in REQUIRED_SECTIONS:
        body = find_section_body(lines, num)
        if num in (4, 6) or body is None:
            continue
        # Fenced lines are blank in `lines` but are content; `~` stands in for
        # them so a `<!--` inside a fence does not open a comment.
        text = "\n".join(
            line or ("~" if raw_lines[line_no - 1].strip() else "")
            for line_no, line in body
        )
        if not COMMENT_RE.sub("", text).strip():
            empty.append(next(l for l in lines if l.startswith(f"## {num}.")).strip())
    return empty


def check2_seven_sections(lines, raw_lines):
    found = []  # list of (number, line_no) in document order
    for i, line in enumerate(lines):
        m = NUMBERED_SECTION_RE.match(line)
        if m:
            found.append((int(m.group(1)), i + 1))

    numbers_in_order = [n for n, _ in found]
    seen_counts = {}
    for n, _ in found:
        seen_counts[n] = seen_counts.get(n, 0) + 1

    missing = [n for n in REQUIRED_SECTIONS if n not in seen_counts]
    duplicated = sorted(n for n, c in seen_counts.items() if c > 1)
    out_of_order = numbers_in_order != sorted(numbers_in_order)

    empty = find_empty_sections(lines, raw_lines)

    if not missing and not duplicated and not out_of_order and not empty:
        return True, "sections 1-7 each present exactly once, in ascending order."

    details = []
    if missing:
        details.append(f"missing: {missing}")
    if duplicated:
        details.append(f"duplicated: {duplicated}")
    if out_of_order:
        details.append(f"out of order: found order {numbers_in_order}")
    if empty:
        details.append(f"no content under: {', '.join(empty)}")
    return False, "; ".join(details)


def check3_non_goals(lines):
    body = find_section_body(lines, 4)
    if body is None:
        return False, "section `## 4.` not found."
    count = sum(1 for _, text in body if NON_GOAL_ITEM_RE.match(text))
    if count >= MIN_NON_GOALS:
        return True, f"{count} non-goal items found (>= {MIN_NON_GOALS})."
    return (
        False,
        f"only {count} non-goal item(s) found in `## 4.` (need >= {MIN_NON_GOALS}).",
    )


def check4_phase_checkboxes(lines):
    """Every `### ` heading inside section 6 is treated as a phase by design:
    the PRD template allows only phase headings at that level within section 6.
    """
    body = find_section_body(lines, 6)
    if body is None:
        return False, "section `## 6.` not found."
    phases = find_phase_blocks(body)
    if not phases:
        return False, "no phases (`### ` headings) found in `## 6.`."

    missing_checkbox_phases = []
    for title, block in phases:
        has_checkbox = any(CHECKBOX_RE.match(text) for _, text in block)
        if not has_checkbox:
            missing_checkbox_phases.append(title)

    if not missing_checkbox_phases:
        return True, f"{len(phases)} phase(s) found, each with >= 1 checkbox."
    return (
        False,
        "phase(s) without any checkbox acceptance criteria: "
        + ", ".join(missing_checkbox_phases),
    )


def check5_requirements_cap(lines):
    body = find_section_body(lines, 6)
    if body is None:
        return False, "section `## 6.` not found.", []
    phases = find_phase_blocks(body)
    if not phases:
        return False, "no phases (`### ` headings) found in `## 6.`.", []

    over_cap = []
    without_requirements = []
    advisories = []
    for title, block in phases:
        count = sum(1 for _, text in block if NUMBERED_ITEM_RE.match(text))
        if count > MAX_REQUIREMENTS_PER_PHASE:
            over_cap.append((title, count))
        elif count == 0:
            without_requirements.append(title)
        elif count > ADVISORY_REQUIREMENTS_THRESHOLD:
            advisories.append((title, count))

    if not over_cap and not without_requirements:
        return (
            True,
            f"all {len(phases)} phase(s) have <= {MAX_REQUIREMENTS_PER_PHASE} requirements.",
            advisories,
        )
    details = [
        f"'{title}' has {count} requirements (max {MAX_REQUIREMENTS_PER_PHASE})"
        for title, count in over_cap
    ] + [
        f"'{title}' has no top-level numbered requirements"
        for title in without_requirements
    ]
    return False, ", ".join(details), advisories


def find_link_spans(line, labels):
    """Return (start, end) of each markdown link in `line`. `[text][label]`,
    `[label][]` and `[label]` are links only if `labels` defines the label.
    """
    return [
        m.span("whole")
        for m in LINK_RE.finditer(line)
        if m["inline"] or (m["label"] or m["text"]).casefold() in labels
    ]


def check6_placeholders(lines):
    labels = {
        m[1].casefold() for line in lines if (m := LINK_DEFINITION_RE.match(line))
    }
    found = []
    for i, line in enumerate(lines):
        # Inline code only mentions a placeholder, and a link may be named like one.
        allowed = [m.span() for m in INLINE_CODE_RE.finditer(line)]
        allowed += find_link_spans(line, labels)
        for m in PLACEHOLDER_RE.finditer(line):
            # Exactly one named group matches: the placeholder without its context.
            pos = m.start(m.lastgroup)
            if not any(start <= pos < end for start, end in allowed):
                found.append(f"L{i + 1} {m[m.lastgroup]}")
    if not found:
        return True, "no leftover template placeholders."
    return False, "leftover placeholder(s): " + ", ".join(found)


def find_vague_criteria(lines):
    """Return (line_no, word) for each checkbox in section 6 that has a vague
    word and nothing measurable.
    """
    return [
        (line_no, m[0])
        for line_no, text in find_section_body(lines, 6) or []
        if CHECKBOX_RE.match(text)
        and not MEASURABLE_RE.search(text)
        and (m := VAGUE_WORD_RE.search(text))
    ]


def find_assumptions(lines):
    """List every line that *applies* the assumption marker.

    Inline code spans are removed before matching: a backticked `(가정)` is the
    document naming the marker, not applying it — the mandated PRD header
    blockquote does exactly that, and counting it made every PRD report one
    phantom assumption. Real assumptions are written bare.
    """
    return [
        (i + 1, line.strip())
        for i, line in enumerate(lines)
        if ASSUMPTION_RE.search(INLINE_CODE_RE.sub("", line))
    ]


def run_checks(text):
    # Not splitlines(): it also breaks on U+2028 and the like, which editors do
    # not count as lines, so reported line numbers would drift.
    raw_lines = text.split("\n")
    lines = strip_fenced_blocks(raw_lines)

    check5_passed, check5_detail, check5_advisories = check5_requirements_cap(lines)

    checks = [
        ("CHECK 1 (agent header)", check1_agent_header(lines)),
        ("CHECK 2 (seven numbered sections)", check2_seven_sections(lines, raw_lines)),
        ("CHECK 3 (non-goals count)", check3_non_goals(lines)),
        ("CHECK 4 (phases + acceptance checkboxes)", check4_phase_checkboxes(lines)),
        ("CHECK 5 (requirements cap)", (check5_passed, check5_detail)),
        ("CHECK 6 (leftover placeholders)", check6_placeholders(lines)),
    ]

    report_lines = []
    all_pass = True
    for name, (passed, detail) in checks:
        status = "PASS" if passed else "FAIL"
        if not passed:
            all_pass = False
        report_lines.append(f"{status} - {name}: {detail}")

    for title, count in check5_advisories:
        report_lines.append(
            f'ADVISORY - Phase "{title}" has {count} requirements '
            f"(recommended <= {ADVISORY_REQUIREMENTS_THRESHOLD})"
        )

    for line_no, word in find_vague_criteria(lines):
        report_lines.append(
            f'ADVISORY - L{line_no}: acceptance criterion says "{word}" '
            "with no number, unit, or backticked command"
        )

    assumptions = find_assumptions(lines)
    report_lines.append(f"ASSUMPTIONS ({len(assumptions)}):")
    for line_no, text_line in assumptions:
        report_lines.append(f"  L{line_no}: {text_line}")

    return all_pass, "\n".join(report_lines)


def main(argv):
    if len(argv) != 2:
        print("Usage: python3 validate_prd.py <path-to-PRD.md>", file=sys.stderr)
        return 2

    path = Path(argv[1])
    if not path.is_file():
        print(f"Error: file not found: {path}", file=sys.stderr)
        return 2

    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        print(f"Error: {path} is not valid UTF-8 text.", file=sys.stderr)
        return 2

    all_pass, report = run_checks(text)
    print(report)
    return 0 if all_pass else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

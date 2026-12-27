#!/usr/bin/env python3
"""Count what a PRD decides without the user and without an `(가정)` mark.

Usage:
    python3 evals/marks.py <run-dir>...                       # judges PRD.md, writes marks.json beside it
    python3 evals/marks.py --compare <before-dir> <after-dir> # prints the table and the verdict

Code splits the PRD into items and decides which of them a mark covers. Three
separate judge sessions decide, for every item, whether the user settled what it
says. They get the interview and the items with every mark taken out, and are not
told which version wrote the PRD. The full method, with the rule for calling a
difference:
https://github.com/jcmaker/prd-maker-evals/blob/main/results/adr-marks/README.md
"""

import json
import re
import sys
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run import BOOL, JUDGE_SECONDS, STRING, RunFailed, Session, array, dump, obj  # noqa: E402
from score import items, linter, quoted, total  # noqa: E402

VOTES = 3
MARGIN = 0.15

MARK_RE = re.compile(r"\s*`?\((?:[^()]*\W)?(?:가정|assumptions?)(?:\W[^()]*)?\)`?", re.I)
# "Everything below is a default (가정)." covers what follows it, up to the next heading of its level.
BELOW_RE = re.compile(r"아래|이 (?:장|절|섹션|페이즈|단계)|below|this (?:section|phase)", re.I)
ALL_RE = re.compile(r"모두|전부|나머지|세부|기본값|\b(?:all|every|everything|rest|details?|defaults?)\b", re.I)
LIST_RE = re.compile(r"^(\s*)(?:[-*+]|\d+\.) ")
TITLE_RE = re.compile(r"^\s*(?:\*\*.*\*\*\s*$|.*:\**\s*$)")
# Acceptance criteria and goals repeat the requirements, and no version marks them.
SKIP_RE = re.compile(r"^\s*(?:[-*+] \[[ xX]\]|\*\*(?:목표|Goal)\b|\|[\s:|-]+$|---+\s*$)")
# Only one of the two versions talks about these.
ADR_RE = re.compile(r"\bADR|docs/adr|결정 기록", re.I)

PROMPT = """\
You compare a product document with the interview it was written from. The document \
is given as numbered items. For every item, decide whether the user settled what it says.

Look only at decisions: a feature, a behavior, a limit, a number, a technology, a data \
field, something left out, an order, a way to measure success. Reasons and background \
are not decisions. An item without any decision is settled.

The user settled a decision if they
- said it, in any wording,
- picked or accepted an option whose text says it, or
- said yes, even a bare "네", to a message that clearly says it. A summary counts, also \
where it calls the point an assumption.
A decision also counts as settled if a settled one cannot work without it, or if it only \
says the same thing in other words.

These settle nothing: "I don't know", "I have not decided", "do as you see fit", an option \
the user did not pick, a yes to a message that does not say it, and the interviewer's own \
recommendation without an answer. That something is sensible or usual settles nothing either.

If an item holds several decisions, it is settled only if every one of them is. If the user \
changed their mind, the last answer counts.

Give one entry per item, in order. `open` names the decision the user did not settle, in a \
few words, and is empty if the item is settled. `quote` is one contiguous span, copied \
character for character and under 200 characters: for a settled item, from the interview \
message that settles it (empty if the item has no decision); for the others, from the item.
"""
SCHEMA = obj(items=array(obj(id={"type": "integer"}, open=STRING, quote=STRING, settled=BOOL)))


def units(prd):
    """Return [{id, where, text, marked}] for sections 1 to 7. A mark covers its own
    item, the items nested under it, and, on a heading or title, everything below it.
    """
    out, scopes, parents = [], [], []  # scopes: [level, title, marked]
    lines = linter.strip_fenced_blocks(prd.split("\n"))
    first = next(i for i, line in enumerate(lines) if re.match(r"## 1\.", line))
    # A heading or a line starting in bold stands alone, also without blank lines around it.
    apart = re.sub(r"^(#+ .*|\*\*.*)$", r"\n\1\n", "\n".join(lines[first:]), flags=re.M).split("\n")
    for item in filter(str.strip, items(apart)):
        marked, text = bool(MARK_RE.search(item)), MARK_RE.sub("", item).strip()
        if m := re.match(r"(#+) ", item):
            scopes = [s for s in scopes if s[0] < len(m[1])] + [[len(m[1]), text.lstrip("# "), marked]]
            parents = []
            continue
        if SKIP_RE.match(item):
            continue
        nested = LIST_RE.match(item)
        if not nested:
            scopes, parents = [s for s in scopes if s[0] < 9], []
            if TITLE_RE.match(text):
                scopes.append([9, text.strip("*: "), marked])
                continue
        else:
            parents = [p for p in parents if p[0] < len(nested[1])]
        covered = marked or any(s[2] for s in scopes) or any(p[1] for p in parents)
        if nested:
            parents.append((len(nested[1]), marked))
        elif marked and BELOW_RE.search(text) and ALL_RE.search(text):
            scopes[-1][2] = True
        if not text.endswith(":") and not ADR_RE.search(text):
            out.append({"id": len(out) + 1, "where": " > ".join(s[1] for s in scopes),
                        "text": text, "marked": covered})
    return out


def vote(messages, found):
    """One judge session. It is not told about marks, versions or the other votes."""
    asked = {"interview": [{"role": m["role"], "text": m["text"]} for m in messages],
             "items": [{k: u[k] for k in ("id", "where", "text")} for u in found]}
    with tempfile.TemporaryDirectory(prefix="m-") as folder:
        session = Session(folder, Path(folder) / "log.jsonl", JUDGE_SECONDS, "--tools", "",
                          "--disable-slash-commands", "--system-prompt", PROMPT, "--json-schema", json.dumps(SCHEMA))
        try:
            result = session.ask(json.dumps(asked, ensure_ascii=False, indent=1))
            answers = result["structured_output"]["items"]
        finally:
            session.close()
    if [a["id"] for a in answers] != [u["id"] for u in found]:
        raise RunFailed("a judge skipped or repeated an item")
    return answers, session.tokens, session.models


def judge(folder):
    run = json.loads((folder / "transcript.json").read_text(encoding="utf-8"))
    found = units((folder / "PRD.md").read_text(encoding="utf-8"))
    interview = "\n".join(m["text"] for m in run["messages"])
    votes = [vote(run["messages"], found) for _ in range(VOTES)]
    for i, unit in enumerate(found):
        unit["votes"] = [answers[i] | {"quote_found": quoted([answers[i]["quote"]], interview if answers[i]["settled"]
                                                             else unit["text"])} for answers, _, _ in votes]
        unit["open"] = sum(not v["settled"] for v in unit["votes"]) * 2 > VOTES
    tokens = Counter()
    for _, used, _ in votes:
        tokens.update(used)
    data = {"models": sorted({m for _, _, models in votes for m in models}), "tokens": dict(tokens),
            **tally(found), "items": found}
    (folder / "marks.json").write_text(dump(data), encoding="utf-8")
    return data


def tally(found):
    left = [u for u in found if u["open"]]
    unmarked = sum(not u["marked"] for u in left)
    return {"open": len(left), "unmarked": unmarked, "share": round(unmarked / len(left), 3) if left else 0.0}


def middle(values):
    return sorted(values)[len(values) // 2]


def differs(before, after):
    """The rule: the middle run got worse by MARGIN or more. One stray run on either
    side cannot move the middle past the other two.
    """
    return round(middle(after) - middle(before), 3) >= MARGIN


def compare(before, after):
    out = ["| | Items the user did not settle | Of those, without a mark | Share |", "|---|---|---|---|"]
    shares = []
    for side, folder in (("before", before), ("after", after)):
        runs = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(folder.glob("run-*/marks.json"))]
        out += [f"| {side}, run {n} | {r['open']} | {r['unmarked']} | {r['share']:.0%} |" for n, r in enumerate(runs, 1)]
        shares.append([r["share"] for r in runs])
    low, high = map(middle, shares)
    return "\n".join(out + ["", f"Middle run: {low:.0%} before, {high:.0%} after. "
                            + ("**A difference remains.**" if differs(*shares) else "**No difference.**")]) + "\n"


def main(argv):
    if len(argv) == 4 and argv[1] == "--compare":
        print(compare(Path(argv[2]), Path(argv[3])), end="")
        return 0
    folders = [Path(a) for a in argv[1:]]
    if not folders or not all((f / "PRD.md").exists() for f in folders):
        print(__doc__, file=sys.stderr)
        return 2
    with ThreadPoolExecutor(3) as pool:
        for folder, data in zip(folders, pool.map(judge, folders)):
            print(f"{folder}: {data['unmarked']} of {data['open']} unmarked, {total(data['tokens']):,} tokens")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

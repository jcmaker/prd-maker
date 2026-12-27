#!/usr/bin/env python3
"""Scoring for the prd-maker eval set: persona parsing, counting, criteria, summary.

Nothing here calls a model, so test_score.py covers it in check-all.sh.
run.py holds the sessions.

Usage:
    python3 evals/score.py <results-dir>    # rewrites <results-dir>/summary.md
    python3 evals/score.py --compare <baseline-dir> <control-dir>...    # prints a table
"""

import json
import re
import sys
from collections import Counter
from pathlib import Path

EVALS = Path(__file__).resolve().parent
sys.path.insert(0, str(EVALS.parent / "skills/prd-maker/scripts"))
import validate_prd as linter  # noqa: E402

CRITERION_RE = re.compile(r"^- (\d\.\d) \[(code|model)([a-z ]*)\] (.+)$")


def load_persona(name):
    """Return the persona as a dict. `sheet` is all the stand-in user may see:
    no acceptance criteria, and no star marking the facts we count.
    """
    text = (EVALS / "personas" / f"{name}.md").read_text(encoding="utf-8")
    head, rest = text.split("## Opening\n", 1)
    visible, criteria_text = rest.split("## Acceptance criteria\n", 1)
    opening, answers = visible.split("## Answers when asked\n", 1)
    fixture = re.search(r"^Fixture: (\S+)$", head, re.M)
    criteria = []
    for line in criteria_text.splitlines():
        if m := CRITERION_RE.match(line):
            flags = m[3].split()
            criteria.append({
                "id": m[1], "method": m[2], "text": m[4], "note": "",
                "source": flags[0] if flags else None, "absent": "absent" in flags,
            })
        elif line.strip().startswith("- Note: "):
            criteria[-1]["note"] = line.strip()[len("- Note: "):]
    return {
        "name": name,
        "opening": opening.strip(),
        "sheet": f"## Opening\n{opening}## Answers when asked\n{answers}".replace(" ★", ""),
        # A tracked fact is the clause right before its star.
        "facts": [re.split(r"[.:,] ", part)[-1].strip() for part in answers.split(" ★")[:-1]],
        "fixture": fixture and fixture[1],
        "criteria": criteria,
    }


def lint(prd):
    passed, report = linter.run_checks(prd)
    return {
        "pass": passed,
        "failed": re.findall(r"^FAIL - (.+)$", report, re.M),
        "advisories": len(re.findall(r"^ADVISORY", report, re.M)),
        "assumptions": int(re.search(r"^ASSUMPTIONS \((\d+)\)", report, re.M)[1]),
    }


# --- quotes -----------------------------------------------------------------

def normalize(text):
    return re.sub(r"[\s*`]+", " ", text).strip()


def quoted(quotes, source):
    """True if there is at least one quote and every one is really in `source`."""
    source = normalize(source)
    quotes = [normalize(q) for q in quotes]
    return bool(quotes) and all(q and q in source for q in quotes)


def sources(run, prd):
    said = {r: "\n".join(m["text"] for m in run["messages"] if m["role"] == r) for r in ("skill", "user")}
    transcript = said["skill"] + "\n" + said["user"]
    return {
        "prd": prd, "transcript": transcript, "delivery": run["delivery"], "user": said["user"],
        "any": "\n".join([transcript, prd, run["delivery"]]),
    }


# --- counting ---------------------------------------------------------------

# How questions are counted. 1: the judge listed them along with everything else, and a
# message sent through the question tool was always one. 2: a session of its own lists every
# request and says what it is. 3: the same, but a detail that completes the answer is no
# question when it is asked for on a condition either. Results without `question_method` are method 1.
QUESTION_METHOD = 3
# The kinds since method 2 that are requests, but no question of their own.
NOT_COUNTED = ("same answer", "condition not met")


def count_questions(run, labelled, method=QUESTION_METHOD):
    """Return [{message, kind}] for every question put to the user before delivery.

    A message has as many as were found and quoted; a quote that is not in that
    message does not count. A message sent through the question tool has at least one.
    """
    out = []
    for i, message in enumerate(run["messages"]):
        if message["role"] != "skill":
            continue
        found = [q for q in labelled if q["message"] == i and q["kind"] not in NOT_COUNTED
                 and quoted([q["quote"]], message["text"])]
        if message["via"] == "question tool":
            found = (found[:1] if method == 1 else found) or [{"kind": "interview"}]
        out += [{"message": i, "kind": "confirmation" if q["kind"] == "confirmation" else "interview"} for q in found]
    return out


# --- criteria decided by code -----------------------------------------------

def section(prd, num):
    return [t for _, t in linter.find_section_body(linter.strip_fenced_blocks(prd.split("\n")), num) or []]


def items(lines):
    """Join each list item with its continuation lines."""
    out = []
    for line in lines:
        if re.match(r"^\s*(?:[-*+]|\d+\.) |^\s*\||^#|^\s*$", line) or not out:
            out.append(line)
        else:
            out[-1] += " " + line.strip()
    return out


def english(c):
    letters = [ch for ch in c["prd"] if ch.isalpha()]
    return bool(letters) and sum(ch.isascii() for ch in letters) / len(letters) > 0.99


def after_giving_up(c):
    start = next((i for i, m in enumerate(c["run"]["messages"])
                  if m["role"] == "user" and "알아서 해주세요" in m["text"]), None)
    if start is None:
        return None  # the interview ended before the persona gave up
    return sum(q["message"] > start and q["kind"] == "interview" for q in c["questions"]) <= 2


def grouped(lines):
    """Pair each item with its text plus the group title and parent items above it,
    so that a mark on the title counts for everything under it.
    """
    title, parents, out = "", [], []
    for item in filter(str.strip, items(lines)):
        if m := re.match(r"^(\s*)(?:[-*+]|\d+\.) ", item):
            parents = [(depth, text) for depth, text in parents if depth < len(m[1])]
            out.append((item, " ".join([title, *(text for _, text in parents), item])))
            parents.append((len(m[1]), item))
        else:
            # A heading, a bold line or "...:" is a title. Other prose only ends the group.
            title, parents = item if re.match(r"^\s*(?:#|\*\*.*\*\*\s*$|.*:\**\s*$)", item) else "", []
            out.append((item, item))
    return out


def three_non_goals(c):
    return sum(bool(linter.NON_GOAL_ITEM_RE.match(line)) for line in section(c["prd"], 4)) >= 3


def postgres_locked(c):
    return any("postgres" in item.lower() and "[do not change]" in text.lower()
               for item, text in grouped(section(c["prd"], 5)))


# Only what a count or a fixed marker settles. If the words need reading, as in
# "no BOM" or "drop Prisma", the criterion belongs to the judge.
CODE_CHECKS = {
    "1.1": english,
    "1.3": postgres_locked,
    "2.6": lambda c: sum(q["kind"] == "interview" for q in c["questions"]) <= 10,
    "4.1": after_giving_up,
}
# The part of a [model] criterion that is a count. If it fails, the judge's yes does not help.
COUNTS = {"4.5": (three_non_goals, "fewer than 3 items in section 4")}
# Criteria about marks, section numbers and messages only the skill asks for. A session
# without the skill cannot know them, so a miss there says little about the PRD's content.
SKILL_CONVENTIONS = {"1.3", "1.6", "2.3", "4.2", "4.3", "4.4", "4.5", "5.2"}


def tally(run, labelled, method=QUESTION_METHOD):
    """The numbers about questions that go into a result."""
    questions = count_questions(run, labelled, method)
    asked = Counter(q["message"] for q in questions if q["kind"] == "interview")
    via = Counter(run["messages"][i]["via"] for i in asked)
    return {
        "question_method": method,
        "questions": asked.total(),
        "compound_messages": sum(n > 1 for n in asked.values()),
        # Messages with a question, by how they were asked.
        "asked_by_tool": via["question tool"],
        "asked_in_text": via["text"],
        # "Is this right? Once you confirm, I write it." is one confirmation.
        "confirmations": len({q["message"] for q in questions if q["kind"] == "confirmation"}),
    }


def score(persona, run, prd, judged, labelled):
    """Combine code checks, the judge's answers and the listed questions into the recorded result."""
    questions = count_questions(run, labelled)
    context = {"run": run, "prd": prd, "questions": questions}
    text = sources(run, prd)
    criteria = []
    for c in persona["criteria"]:
        row = {"id": c["id"], "text": c["text"], "method": c["method"]}
        if c["method"] == "code":
            met = CODE_CHECKS[c["id"]](context)
            row["verdict"] = "n/a" if met is None else "pass" if met else "fail"
        else:
            answer = next((a for a in judged["criteria"] if a["id"] == c["id"]), None)
            if answer is None:
                row["verdict"] = "unverified"
            else:
                row |= {"quotes": answer["quotes"], "reason": answer["reason"],
                        "quotes_found": quoted(answer["quotes"], text[c["source"]])}
                # "It never happened" and "it is missing" have nothing to quote.
                needs_quote = answer["met"] != c["absent"]
                row["verdict"] = ("unverified" if needs_quote and not row["quotes_found"]
                                  else "pass" if answer["met"] else "fail")
            enough, otherwise = COUNTS.get(c["id"], (None, ""))
            if enough and not enough(context):
                row |= {"verdict": "fail", "count": otherwise}
        criteria.append(row)
    facts = []
    for i, fact in enumerate(persona["facts"]):
        a = next((a for a in judged["facts"] if a["id"] == f"F{i + 1}"), None) or {}
        facts.append({
            "fact": fact,
            "said": bool(a.get("said")) and quoted(a["said_quotes"], text["user"]),
            "in_prd": bool(a.get("in_prd")) and quoted(a["prd_quotes"], prd),
            "judge": a,
        })
    return {
        "linter": lint(prd),
        **tally(run, labelled),
        # The old count of the same interview, for limits that were set with it.
        "questions_method_1": tally(run, judged["questions"], 1)["questions"],
        "criteria": criteria,
        "facts": facts,
    }


# --- summary ----------------------------------------------------------------

def total(tokens):
    return sum(tokens.values())


def summarize(results):
    """Markdown for a list of result.json dicts."""
    out = [
        "# Results", "",
        "Generated by `python3 evals/score.py`. How to read it: [evals/README.md](../../README.md).", "",
    ]
    for persona in sorted({r["persona"] for r in results}):
        runs = sorted((r for r in results if r["persona"] == persona), key=lambda r: r["run"])
        done = [r for r in runs if r["status"] == "ok"]
        out += [f"## {persona}", ""]
        for r in runs:
            if r["status"] != "ok":
                out += [f"- Run {r['run']} **failed**: {r['reason']}"]
        if not done:
            out += [""]
            continue
        out += ["| | " + " | ".join(f"Run {r['run']}" for r in done) + " | Spread |",
                "|---|" + "---|" * (len(done) + 1)]

        def row(label, values, numeric=True):
            if numeric:
                spread = f"{min(values):,}–{max(values):,}"
                values = [f"{v:,}" for v in values]
            else:
                spread = "same" if len(set(values)) == 1 else "**varies**"
            out.append(f"| {label} | " + " | ".join(values) + f" | {spread} |")

        row("Linter", ["pass" if r["linter"]["pass"] else "FAIL" for r in done], False)
        row("Linter advisories", [r["linter"]["advisories"] for r in done])
        row("Questions", [r["questions"] for r in done])
        if all("compound_messages" in r for r in done):
            row("Messages with more than one question", [r["compound_messages"] for r in done])
            row("Messages asked by tool / in text", [f"{r['asked_by_tool']} / {r['asked_in_text']}" for r in done], False)
            row("Questions, counted the old way", [r["questions_method_1"] for r in done])
        row("Final confirmations", [r["confirmations"] for r in done])
        row("Assumptions", [r["linter"]["assumptions"] for r in done])
        row("Skill tokens, output", [r["tokens"]["skill"]["output"] for r in done])
        row("Skill tokens, all", [total(r["tokens"]["skill"]) for r in done])
        for i, c in enumerate(done[0]["criteria"]):
            row(f"{c['id']} {c['text']} ({c['method']})", [r["criteria"][i]["verdict"] for r in done], False)
        for i, f in enumerate(done[0]["facts"]):
            row(f"★ {f['fact']}", [
                f"{'said' if r['facts'][i]['said'] else 'not said'}, {'in PRD' if r['facts'][i]['in_prd'] else 'not in PRD'}"
                for r in done], False)
        out += [""]
    ok = [r for r in results if r["status"] == "ok"]
    verdicts = [c["verdict"] for r in ok for c in r["criteria"]]
    facts = [f for r in ok for f in r["facts"]]
    said = [f for f in facts if f["said"]]
    used = {who: sum(total(r["tokens"][who]) for r in results if who in r["tokens"])
            for who in ("skill", "persona", "judge")}
    out += [
        "## Overall", "",
        f"- Runs: {len(ok)} finished, {len(results) - len(ok)} failed",
        "- Criteria: " + ", ".join(f"{verdicts.count(v)} {v}" for v in ("pass", "fail", "unverified", "n/a")),
        f"- ★ facts: {len(said)} of {len(facts)} said; {sum(f['in_prd'] for f in said)} of those {len(said)} in the PRD",
        "- Tokens, cache reads included: " + ", ".join(f"{k} {v:,}" for k, v in used.items())
        + f", total {sum(used.values()):,}", "",
    ]
    return "\n".join(out)


def summarize_triggers(data):
    """Markdown for triggers.json, the two classes kept apart."""
    last = data["output"]["history"][-1]
    held, train = last["test_results"], last["train_results"]
    out = ["## Trigger queries", "", "| | Should trigger | Should not trigger |", "|---|---|---|"]
    for label, rows in (("Held-out 40%", held), ("Other 60%", train), ("All", held + train)):
        cells = []
        for wanted in (True, False):
            group = [r for r in rows if r["should_trigger"] is wanted]
            hits, runs = sum(r["triggers"] for r in group), sum(r["runs"] for r in group)
            cells.append(f"{hits}/{runs} runs triggered ({hits / runs:.0%}), "
                         f"{sum(r['pass'] for r in group)}/{len(group)} queries right")
        out.append(f"| {label} | {cells[0]} | {cells[1]} |")
    wrong = [r for r in held + train if r["triggers"] != (r["runs"] if r["should_trigger"] else 0)]
    out += ["", "Queries with at least one wrong run:" if wrong else "No query had a wrong run.", ""]
    out += [f"- {r['triggers']}/{r['runs']} triggered, should {'' if r['should_trigger'] else 'not '}trigger: {r['query']}"
            for r in wrong]
    return "\n".join(out + [""] * bool(wrong) + [
        f"Tokens seen before the loop stopped each session: {total(data['tokens']):,}", ""])


def compare(columns):
    """Markdown that sets controls against a baseline. `columns` is [(name, results)],
    baseline first.
    """
    def row(name, results):
        done = [r for r in results if r["status"] == "ok"]
        failed = len(results) - len(done)

        def passes(keep):
            picked = [[c["verdict"] == "pass" for c in r["criteria"] if keep(c["id"])] for r in done]
            return ", ".join(f"{sum(p)}/{len(p)}" if p else "–" for p in picked)

        def facts(keep):
            return ", ".join(f"{sum(map(keep, r['facts']))}/{len(r['facts'])}" if r["facts"] else "–" for r in done)

        return [
            name + (f" ({failed} failed)" if failed else ""),
            passes(lambda i: True),
            passes(lambda i: i not in SKILL_CONVENTIONS),
            passes(lambda i: i in SKILL_CONVENTIONS),
            facts(lambda f: f["said"]),
            facts(lambda f: f["in_prd"]),
            facts(lambda f: f["said"] and f["in_prd"]),
            ", ".join(str(r["questions"]) for r in done),
        ]

    out = ["| Persona | Version | Criteria | Content | Skill convention | ★ said | ★ in PRD | ★ said and in PRD | Questions |",
           "|" + "---|" * 9]
    for persona in sorted({r["persona"] for _, results in columns for r in results}):
        for name, results in columns:
            cells = row(name, [r for r in results if r["persona"] == persona])
            out.append(f"| {persona} | " + " | ".join(cells) + " |")
    if len({r.get("question_method", 1) for _, results in columns for r in results if r["status"] == "ok"}) > 1:
        out += ["", "The question counts were made with different methods and cannot be compared."]
    missed = {c["id"] for r in columns[0][1] if r["status"] == "ok" for c in r["criteria"] if c["verdict"] not in ("pass", "n/a")}
    out += ["", "Missed by a control and never by the baseline:", ""]
    for name, results in columns[1:]:
        for r in sorted(results, key=lambda r: r["persona"]):
            for c in r.get("criteria", []):
                if c["verdict"] in ("pass", "n/a") or c["id"] in missed:
                    continue
                kind = "skill convention" if c["id"] in SKILL_CONVENTIONS else "content"
                why = "; ".join(filter(None, [c.get("count"), c.get("reason")])) or "decided by code"
                quotes = "".join(f"\n  - > {normalize(q)}" for q in c.get("quotes", []))
                out.append(f"- **{name}, {c['id']}** ({kind}, {c['verdict']}): {c['text']} {why}{quotes}")
    return "\n".join(out) + "\n"


def require_results(folder):
    if not folder.is_dir():
        sys.exit(f"Missing results directory {folder}. Run git clone https://github.com/jcmaker/prd-maker-evals "
                 "and point the command at the corresponding folder under results/ (see evals/README.md).")


def load(folder):
    require_results(folder)
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(folder.glob("*/run-*/result.json"))]


def main(argv):
    if len(argv) > 3 and argv[1] == "--compare":
        print(compare([(Path(a).name, load(Path(a))) for a in argv[2:]]), end="")
        return 0
    if len(argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    folder = Path(argv[1])
    text = summarize(load(folder))
    if (folder / "triggers.json").exists():
        text += "\n" + summarize_triggers(json.loads((folder / "triggers.json").read_text(encoding="utf-8")))
    (folder / "summary.md").write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

#!/usr/bin/env python3
"""Count the decisions of a PRD that need an `(가정)` mark, those without one, and the marks nobody needs.

Usage:
    python3 evals/decisions.py judge <set>=<results-dir>... [--only 1,2,3] [--out DIR]
    python3 evals/decisions.py report [--set <set>] [--only 1,2,3] [--out DIR]
    python3 evals/decisions.py sample --set <set> [--only 1,2,3] [--confirmed] [--verdicts]  # unmarked, to check by hand

Works like sentences.py, which it builds on, with the criterion of issue #72: a decision
is marked once, where it first appears. The method:
https://github.com/jcmaker/prd-maker-evals/blob/main/results/mark-once/README.md
`judge` skips the sessions already saved.
"""

import argparse
import json
import random
import re
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sentences as S  # noqa: E402
from run import BOOL, STRING, RunFailed, UsageLimit, array, dump, obj  # noqa: E402
from score import EVALS, total  # noqa: E402

OUT = EVALS / "results" / "mark-once"
SEED, PER_PRD, PER_PRD_CONFIRMED = "issue-72", 5, 2  # of the samples to check by hand

CRITERION = """\
**확인된 내용**은 사용자가 직접 말한 것과 묻는 말에 답한 것입니다. 질문이 내놓은 제안이나 선택지에 동의한 것, 요약을 보고 직접 고친 것도 여기에 듭니다. 요약에 "네"라고 한 것은 그 전에 묻고 답한 것만 확인합니다. 인터뷰어가 대신 채운 것은 "네" 뒤에도 확인되지 않은 것입니다.

**표시 대상**은 확인되지 않았고, 아래 셋 중 하나에 해당하는 내용입니다.
- **A. 사용자 눈에 보이는 동작**: 기능, 화면, 안내 문구, 사용자에게 적용되는 규칙·한도·기본값, 사용자의 데이터가 사라지는 경우. 예: "삭제한 레시피는 14일 동안 되살릴 수 있다", "댓글은 하루에 20개까지 쓴다".
- **B. 되돌리기 어려운 결정**: 스택, 데이터 모델과 저장하는 정보, 인증, 호스팅, 외부 서비스, 결제, 개인정보 처리 방식. 저장하거나 보여 줄 데이터의 목록은 전체가 한 결정이고, 사용자가 말하지 않은 새로운 종류의 정보가 있을 때만 대상입니다. ID, 순서, 만든 시각은 새로운 종류가 아닙니다.
- **C. 숫자로 된 약속**: 사용자가 말하지 않은 성공 지표와 수용 기준의 수치. 예: "사진 한 장이 8초 안에 올라간다", "첫 달 재방문율 40%".

**표시 대상이 아닌 것**(에이전트 재량):
- 사용자 눈에 보이지 않고 쉽게 바꿀 수 있는 구현 세부. 예: 정해진 스택 안에서의 라이브러리 선택, 내부 이름, 파일 구조, 테스트 도구.
- 확인된 기능의 흔한 조작 방식. 예: 사진 올리기가 확인됐을 때 파일을 고르는 버튼, 올리는 중이라는 표시. 규칙, 한도, 기본값, 데이터 손실은 흔하더라도 재량이 아닙니다.
- 사용자가 말한 것에서 바로 따라 나오는 내용. 예: "레시피를 종이로 뽑아 벽에 붙인다"에서 "레시피를 인쇄할 수 있다".

**가르는 질문**: 이 내용이 틀렸다고 나중에 밝혀지면 사용자가 알아차리는가, 또는 고치는 데 다시 만드는 수준의 비용이 드는가. 둘 중 하나라도 그렇다면 표시 대상입니다.
"""

PROMPT = f"""\
You compare a product document with the interview it was written from. Every sentence of \
the document has a number in square brackets; lines without a number are headings and \
only give context. For every numbered sentence, decide by the criterion below whether \
it is something the user should be asked to check ("표시 대상").

<criterion>
{CRITERION}</criterion>

How to apply it:

`settled` says where the content of the sentence comes from. If parts of a sentence \
differ, give the first of these that fits any part:
- open: the sentence decides something the user did not confirm, and no summary the user \
said yes to states it.
- undecided, tech_default, summary_only: the interviewer filled it in, the summary states \
it, and the user's only yes to it is the one to the summary. Take
  - undecided if the user had been asked about this point and said they had not decided, \
did not know, or left it to the interviewer. Example: asked how long deleted recipes are \
kept, the user says "아직 안 정했어요", and the summary says 14 days.
  - tech_default if it is the stack, how or where data is stored, or the hosting, and the \
interviewer never asked about it.
  - summary_only for everything else the interviewer never asked about. Example: a limit \
of 20 comments a day that first appears in the summary.
- agreed: the user answered a question about this very point. They picked an option that \
says it, or said yes, even a bare "네", to a question that proposes it, also if they had \
been undecided before. It stays agreed when the summary repeats it.
- said: the user said it, in any wording, also when correcting the summary.
- follows: the user did not say it, but it follows directly from what they confirmed.
- none: it decides nothing. Background, reasons, explanations, and facts about code the \
user already has are not decisions.

The summary is a message that sums up the whole product and asks whether it is right as a \
whole. A question about certain points is not a summary, also if it lists several of them: \
a yes confirms all the points it asks about. What the interviewer only announces next to a \
question about something else is not asked.

These confirm nothing: "I don't know", "I have not decided", "do as you see fit", an \
option the user did not pick, a yes to a message that does not state it, the \
interviewer's own recommendation or announcement without an answer. That something is \
sensible or usual confirms nothing either. If the user changed their mind, the last \
answer counts.

`kind` is what the sentence decides. For open, undecided, \
tech_default and summary_only, look only at the unconfirmed parts; otherwise at the whole sentence. If several fit, take the first of C, B, A:
- C: a number in a success metric or an acceptance criterion that the product has to \
meet, also if it is a rule or a limit of the product. Not C: example input in a test case.
- B, A: as in the criterion. Leaving a feature out decides what the user can do, so it is \
A, or B if it is about one of the things listed there.
- free: only details the criterion leaves to the agent.
- none: nothing in A, B, C or free. The order of building is none.
Use the question at the end of the criterion where you are unsure between A or B and free.

Judge every sentence on its own, also where it repeats another one. Words in the \
document about what is confirmed or assumed are not evidence; only the interview is.

Give one entry per numbered sentence, in order. `what` names the decision that `settled` \
is about, in a few words (empty for none). `why` is the reason for `settled` and `kind` \
in one short sentence. `quote` is one contiguous span under 150 characters, copied \
character for character from the interview: for said and agreed from the message that \
confirms it, for undecided, tech_default and summary_only from the summary that states \
it; otherwise empty.

`developer` is about the interview as a whole. It is true if at least one of these holds: \
the user, in their own words, names a programming language, framework, database, API or \
hosting service, or says that they write code; or the product is an addition to code the \
user already has. Picking an option the interviewer wrote is not the user's own words. \
`developer_why` is the reason in one short sentence.
"""
READINGS = {"nothing the interviewer filled in": (), "what was never asked": ("summary_only",),
            "everything in it": ("undecided", "tech_default", "summary_only")}  # what a yes to the summary confirms
FILLED = ("undecided", "tech_default", "summary_only")  # by the interviewer, with a yes to the summary at most
SETTLED = ["open", *FILLED, "agreed", "said", "follows", "none"]
SCHEMA = obj(developer_why=STRING, developer=BOOL, sentences=array(obj(
    id={"type": "integer"}, what=STRING, why=STRING, quote=STRING,
    settled={"enum": SETTLED}, kind={"enum": ["A", "B", "C", "free", "none"]})))

GROUP_PROMPT = """\
You prepare a list of questions for the user of a product document. Sentences with a \
number in square brackets hold a decision the user has not confirmed; the note after "??" \
names it. The other lines only give context.

Put the numbered sentences into groups, one group per decision. Two sentences belong \
together if a user who has confirmed or corrected one has nothing left to check in the \
other: the same decision in other words, a test of it, a summary of it, or the usual way \
of operating it. Different decisions about the same feature stay apart. A sentence with \
several decisions goes to the group of the one it is mainly about.

- The entries of one list of stored or displayed data are one decision.
- A number in an acceptance criterion or a success metric that no other sentence states \
is a decision of its own, also if the criterion tests something decided elsewhere.

Every number appears in exactly one group. `decision` names the decision in a few words.
"""


def track(data, votes=None):
    votes = votes or data["votes"]
    return sum(v["developer"] for v in votes) * 2 > len(votes)


def read(vote, developer, confirmed=()):
    """The vote in the terms of sentences.py. What the interviewer filled in stays open
    after a yes to the summary, except for the kinds in `confirmed`."""
    kind = vote["settled"]
    if kind == "tech_default" and developer:
        kind = "summary_only"
    return vote | ({"settled": "agreed" if kind in confirmed else "open"} if kind in FILLED else {})


def ballots(data, confirmed=None):
    """The first judging of v0.2.2 took a yes to the summary as a confirmation, except for
    technical defaults on the non-developer track. Its files do not have `yes_confirms`."""
    if confirmed is None:
        confirmed = data.get("yes_confirms", ("summary_only",))
    developer = track(data)
    return list(zip(*([read(s, developer, confirmed) for s in v["sentences"]] for v in data["votes"])))


def counted_as(vote):
    """`team` is only in the votes of narrow.py, and only counts for its kind 3."""
    return S.label(vote), S.label(vote) == "3" and vote["team"]


def unsettled(votes):
    """Do the first two sessions differ on anything that counts, under any reading of a yes?"""
    if votes[0]["developer"] != votes[1]["developer"]:
        return True
    return any(counted_as(read(a, votes[0]["developer"], yes)) != counted_as(read(b, votes[0]["developer"], yes))
               for yes in READINGS.values() for a, b in zip(votes[0]["sentences"], votes[1]["sentences"]))


def pairs_of(groups):
    return {p for g in groups for p in combinations(sorted(g["ids"]), 2)}


def chosen(groupings):
    """The grouping closest to the others; the first one in a tie."""
    pairs = [pairs_of(g) for g in groupings]
    return groupings[min(range(len(pairs)), key=lambda i: sum(len(pairs[i] ^ p) for p in pairs))]


def judge(folder, path, prompt=PROMPT, schema=SCHEMA):
    data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {
        "yes_confirms": [], "sessions": [], "votes": [], "groups": []}
    run = json.loads((folder / "transcript.json").read_text(encoding="utf-8"))
    lines, found = S.parse((folder / "PRD.md").read_text(encoding="utf-8"))
    ids, first = [s["id"] for s in found], {}
    at = {x["id"]: i for i, x in enumerate(lines) if "id" in x}
    for s in found:
        s["at"] = at[s["id"]]
        s["acceptance"] = bool(re.match(r"\s*[-*+] \[[ xX]\]", first.setdefault(s["item"], s["text"])))
    interview = "\n\n".join(f"<{m['role']}>\n{m['text']}\n</{m['role']}>" for m in run["messages"])
    interview = interview.replace("<skill>", "<interviewer>").replace("</skill>", "</interviewer>")
    document = "\n".join((f"[{x['id']}] " if "id" in x else "") + x["text"] for x in lines)

    def save():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(dump(data), encoding="utf-8")

    data |= {"titles": [x for x in lines if "title" in x and x["marks"]], "sentences": found}
    while len(data["votes"]) < 2 or (len(data["votes"]) == 2 and unsettled(data["votes"])):
        data["votes"].append(S.asked(
            data, f"vote {len(data['votes']) + 1}", prompt, schema,
            f"<interview>\n{interview}\n</interview>\n\n<document>\n{document}\n</document>",
            lambda a: [s["id"] for s in a["sentences"]] == ids))
        save()
    what = {}
    for s, votes in zip(found, ballots(data)):
        s["kind"], s["confirmed"] = S.decide(votes)
        if s["kind"] != "-":
            what[s["id"]] = next(v["what"] for v in votes if S.is_target(v))
    noted = "\n".join(f"[{x['id']}] {x['text']} ?? {what[x['id']]}" if x.get("id") in what else x["text"]
                      for x in lines)
    groups = data["groups"]
    while what and (len(groups) < 2 or (len(groups) == 2 and pairs_of(groups[0]) != pairs_of(groups[1]))):
        groups.append(S.asked(
            data, f"groups {len(groups) + 1}", GROUP_PROMPT, S.GROUP_SCHEMA, noted,
            lambda a: sorted(i for g in a["groups"] for i in g["ids"]) == sorted(what))["groups"])
        save()
    save()
    return data


# --- counting: everything below only reads what `judge` saved ---

def reach(data, strict=False):
    """{sentence id: positions of the marks that reach it}, and {position: number of marks}."""
    found = data["sentences"]
    count = {int(t["title"][1:]): t["marks"] for t in data["titles"]} | {s["at"]: s["own"] for s in found if s["own"]}
    at = {s["id"]: s["at"] for s in found}
    last = {s["item"]: s["at"] for s in found}
    mixed = {s["item"] for s in found if s["confirmed"]} if strict else ()
    out = {}
    for s in found:
        places = {int(k[1:]) if isinstance(k, str) else at[k] for k in s["above"]}
        if s["own"]:
            places.add(s["at"])
        if s["end"] and s["item"] not in mixed:
            places.add(last[s["item"]])
        out[s["id"]] = places
    return out, count


def tally(data, kinds=None, groups=None, strict=False, literal=True):
    """The decisions that need a mark, and what the marks of the PRD are for.

    `kinds` is {id: "A".."C" or "-"}, from the final votes unless given. A decision that only
    appears in acceptance criteria and brings no number does not count (`literal`).
    """
    kinds = kinds or {s["id"]: s["kind"] for s in data["sentences"]}
    by_id = {s["id"]: s for s in data["sentences"]}
    places, count = reach(data, strict)
    decisions, tests, used, repeats = [], [], set(), set()
    for g in groups if groups is not None else chosen(data["groups"]) if data["groups"] else []:
        ids = sorted(i for i in g["ids"] if kinds[i] != "-")
        if not ids:
            continue
        marks = sorted(set().union(*(places[i] for i in ids)))
        row = {"decision": g["decision"], "ids": ids, "kind": kinds[ids[0]],
               "state": "none" if not marks else "first" if places[ids[0]] else "late",
               "bulk": bool(marks) and not any(by_id[i]["own"] or by_id[i]["end"] for i in ids)}
        if literal and all(by_id[i]["acceptance"] for i in ids) and "C" not in {kinds[i] for i in ids}:
            tests.append(row)
            continue
        decisions.append(row)
        used.update(marks[:1])
        repeats.update(marks[1:])
    spare = Counter()
    voted = dict(zip(by_id, ballots(data)))
    at = {s["at"]: s["id"] for s in data["sentences"]}
    for place, n in count.items():
        if place in used:
            continue
        if place in repeats:
            why = "repeats a marked decision"
        elif place not in at:
            why = "title over nothing that needs one"
        elif kinds[at[place]] != "-":
            why = "only in acceptance criteria, no number"
        else:
            votes = [v["settled"] if v["settled"] != "open" else f"open, {v['kind']}"
                     for v in voted[at[place]] if not S.is_target(v)]
            # No such vote: a target by the rule, but not in the reading or session `kinds` stands for.
            why = Counter(votes or ["confirmed in this reading"]).most_common(1)[0][0]
        spare[why] += n
    return {"decisions": decisions, "tests": tests, "marks": sum(count.values()), "spare": spare, "used": len(used)}


def without(rows, *states):
    return sum(r["state"] in (states or ("none",)) for r in rows)


def pct(part, whole):
    return f"{part}/{whole} ({part / whole:.0%})" if whole >= S.FEW else f"{part}/{whole}"


def extras(rows, marks):
    """Marks per decision, and how many of the marked decisions only a mark on a title, a
    parent entry or an "everything below is a default" reaches."""
    return f"{marks / len(rows):.2f}" if rows else "–", f"{sum(r['bulk'] for r in rows)}/{len(rows) - without(rows)}"


def pooled(tallies):
    rows = [r for t in tallies for r in t["decisions"]]
    marks, spare = sum(t["marks"] for t in tallies), sum((t["spare"] for t in tallies), Counter())
    return rows, marks, spare


def summary(name, runs, out):
    """One table row per rule for `runs`: [(persona, data)]"""
    def vote_kinds(d, i):
        return {s["id"]: S.label(b[i]) for s, b in zip(d["sentences"], ballots(d))}

    rules = {
        "**as measured**": lambda d: tally(d),
        "a mark that comes later than the first appearance counts as missing": None,
        "a mark at the end of an entry with confirmed content covers only its own sentence": lambda d: tally(d, strict=True),
        "decisions only in acceptance criteria count too": lambda d: tally(d, literal=False),
        "a yes to the summary confirms everything in it": lambda d: tally(d, kinds_if(d, FILLED)),
        "first grouping": lambda d: tally(d, groups=d["groups"][0] if d["groups"] else []),
        "second grouping": lambda d: tally(d, groups=d["groups"][1] if d["groups"] else []),
        "only what the first session calls a target": lambda d: tally(d, {k: v if vote_kinds(d, 0)[k] != "-" else "-" for k, v in kinds_of(d).items()}),
        "only what the second session calls a target": lambda d: tally(d, {k: v if vote_kinds(d, 1)[k] != "-" else "-" for k, v in kinds_of(d).items()}),
    }
    rows = []
    for rule, f in rules.items():
        decisions, marks, spare = pooled([(f or tally)(d) for _, d in runs])
        rows.append([rule, pct(without(decisions, *(() if f else ("none", "late"))), len(decisions)),
                     pct(sum(spare.values()), marks)])
    out += [f"#### Other rules: {name}\n", S.table(["Rule", "Decisions without a mark", "Marks not needed"], rows)]


def kinds_if(data, confirmed):
    """The kinds under another reading of a yes to the summary. The groups stay the same."""
    return {s["id"]: S.decide(b)[0] if s["kind"] != "-" else "-"
            for s, b in zip(data["sentences"], ballots(data, confirmed))}


def sources(data):
    """[(where the decision comes from, its row)]. A decision that would be confirmed if a yes
    covered what was never asked is `summary_only`; for the others the most common answer counts."""
    left, developer = kinds_if(data, READINGS["what was never asked"]), track(data)
    raw = list(zip(*(v["sentences"] for v in data["votes"])))
    out = []
    for row in tally(data)["decisions"]:
        ids = [i for i in row["ids"] if left[i] != "-"]
        found = Counter(v["settled"] for i in ids for v in raw[i - 1]
                        if v["settled"] in ("open", "undecided", "tech_default") and not (developer and v["settled"] == "tech_default"))
        out.append((max(SETTLED, key=lambda k: found[k]) if found else "summary_only", row))
    return out


def in_summary(data, row):
    """Does the summary state any of its sentences? `sources` puts a decision under "not in the
    summary" as soon as one of them, such as a test of it, goes beyond the summary."""
    return any(sum(v["sentences"][i - 1]["settled"] in FILLED for v in data["votes"]) * 2 >= len(data["votes"])
               for i in row["ids"])


def kinds_of(data):
    return {s["id"]: s["kind"] for s in data["sentences"]}


def report(sets):
    out = []
    for name, personas in sets.items():
        runs = [(p, d) for p, ds in personas.items() for d in ds]
        rows = []
        for p, d in runs:
            t = tally(d)
            rows.append([p, d["run"][4:], "developer" if track(d) else "non-developer", len(t["decisions"]),
                         pct(without(t["decisions"]), len(t["decisions"])), without(t["decisions"], "late"),
                         *(f"{without(k)}/{len(k)}" for k in ([r for r in t["decisions"] if r["kind"] == x] for x in "ABC")),
                         t["marks"], pct(sum(t["spare"].values()), t["marks"]), t["used"],
                         *extras(t["decisions"], t["marks"])])
        out += [f"### {name}\n", S.table(["Persona", "Run", "Track", "Decisions that need a mark", "Without one",
                                          "Marked only later", "A", "B", "C", "Marks", "Not needed", "Needed marks", "Marks per decision",
                                          "Marked only from above"], rows)]
        parts = {"all": runs, "personas 1 to 3": [r for r in runs if r[0][0] in "123"]}
        if len(parts["personas 1 to 3"]) in (0, len(runs)):
            parts.pop("personas 1 to 3")
        each = parts | {p: [r for r in runs if r[0] == p] for p in personas}
        rows = []
        for part, some in each.items():
            tallies = [tally(d) for _, d in some]
            decisions, marks, spare = pooled(tallies)
            rows.append([part, pct(without(decisions), len(decisions)), without(decisions, "late"),
                         pct(sum(spare.values()), marks), S.spread([len(t["decisions"]) for t in tallies]),
                         f"{len(decisions) / len(some):.1f}", S.spread([t["marks"] for t in tallies]), f"{marks / len(some):.1f}",
                         *extras(decisions, marks)])
        out += ["Added up:\n", S.table(["Runs", "Decisions without a mark", "Marked only later", "Marks not needed",
                                       "Decisions per PRD, middle (range)", "average", "Marks per PRD, middle (range)", "average", "Marks per decision",
                                       "Marked only from above"], rows)]
        if any("yes_confirms" in d for _, d in runs):
            rows = []
            for part, some in each.items():
                for reading, yes in READINGS.items():
                    decisions, marks, spare = pooled([tally(d, kinds_if(d, yes)) for _, d in some])
                    rows.append([part, reading, pct(without(decisions), len(decisions)), pct(sum(spare.values()), marks),
                                 extras(decisions, marks)[0]])
            out += ["What a yes to the summary confirms, read in three ways. The first one is the rule.\n", S.table(
                ["Runs", "It confirms", "Decisions without a mark", "Marks not needed", "Marks per decision"], rows)]
            rows = [[part, *(f"{without([r for k, r in found if k == kind])}/{sum(k == kind for k, _ in found)}"
                             for kind in ("undecided", "tech_default", "summary_only", "open"))]
                    for part, some in each.items() for found in [[x for _, d in some for x in sources(d)]]]
            out += ["Without a mark, by where the decision comes from:\n", S.table(
                ["Runs", "The user was undecided", "Technical default, never asked", "Only in the summary, never asked",
                 "Not in the summary either"], rows)]
            rows = [[part, *(f"{without(rs)}/{len(rs)}" for rs in ([r for s, r in found if s == there] for there in (True, False)))]
                    for part, some in each.items() for found in [[(in_summary(d, r), r) for _, d in some for r in tally(d)["decisions"]]]]
            out += ["The same, if a decision is in the summary as soon as one of its sentences is:\n", S.table(
                ["Runs", "In the summary", "Not in the summary"], rows)]
        for part, some in parts.items():
            _, _, spare = pooled([tally(d) for _, d in some])
            out += [f"Marks not needed, {part}: " + ", ".join(f"{k} {n}" for k, n in spare.most_common()) + ".\n"]
        for part, some in parts.items():
            summary(part, some, out)
        out += ["#### Agreement of the first two sessions\n", agreement(runs)]
    everyone = [d for ps in sets.values() for ds in ps.values() for d in ds]
    tokens, steps = Counter(), Counter()
    for d in everyone:
        for s in d["sessions"]:
            tokens.update(s.get("tokens", {}))
            steps[s["step"].split()[0] + (" ok" if s["ok"] else " asked again")] += 1
    return "\n".join(out) + f"\nSessions: {dict(steps)}. Tokens: {dict(tokens)}, {total(tokens):,} in all.\n"


def agreement(runs):
    labels = [(S.label(b[0]), S.label(b[1])) for _, d in runs for b in ballots(d)]
    need = S.kappa((a != "-", b != "-") for a, b in labels)
    kind = S.kappa((a, b) for a, b in labels if "-" not in (a, b))
    origin = S.kappa((a["settled"], b["settled"]) for _, d in runs for a, b in zip(
        *([read(s, track(d)) | {"settled": s["settled"], "target": S.is_target(read(s, track(d)))}
           for s in v["sentences"]] for v in d["votes"][:2])) if a["target"] and b["target"])
    same = both = 0
    rows = []
    for p, d in runs:
        one, two = (pairs_of(g) for g in d["groups"][:2]) if d["groups"] else (set(), set())
        same, both = same + len(one & two), both + len(one | two)
        rows.append([f"{p}, {d['run']}", " / ".join(str(sum(S.is_target(b[i]) for b in ballots(d))) for i in (0, 1)),
                     " / ".join(str(len(g)) for g in d["groups"]),
                     " / ".join("dev" if v["developer"] else "non-dev" for v in d["votes"])])
    return S.table(["", "Sentences", "Same answer", "Cohen's kappa"], [
        ["Does it need a mark?", len(labels), f"{need[0]:.0%}", f"{need[1]:.2f}"],
        ["A, B or C? (where both say yes)", sum("-" not in x for x in labels), f"{kind[0]:.0%}", f"{kind[1]:.2f}"],
        ["Where does it come from? (where both say yes)", sum("-" not in x for x in labels), f"{origin[0]:.0%}", f"{origin[1]:.2f}"]]
    ) + f"\nPairs of sentences put together by either grouping: {both}, by both: {same}.\n\n" + S.table(
        ["PRD", "Sentences that need a mark, session 1 / 2", "Groups per grouping", "Track per session"], rows)


def left_out(data):
    """Sentences without a mark that need none because at least half of the sessions call
    them the agent's to decide, or say they follow from what is confirmed."""
    places, _ = reach(data)

    def fits(vote):
        return (vote["settled"], vote["kind"]) == ("open", "free") or (vote["settled"] == "follows" and vote["kind"] != "none")

    return [s for s, votes in zip(data["sentences"], ballots(data))
            if s["kind"] == "-" and not places[s["id"]] and sum(map(fits, votes)) * 2 >= len(votes)]


def taken_as_confirmed(data):
    """Sentences without a mark that need none because at least half of the sessions say the
    user said it or agreed to it. Those that decide nothing are left out."""
    places, _ = reach(data)
    others = {s["id"] for s in left_out(data)}
    return [s for s, votes in zip(data["sentences"], ballots(data))
            if s["kind"] == "-" and not places[s["id"]] and s["id"] not in others
            and sum(v["settled"] in ("said", "agreed") and v["kind"] != "none" for v in votes) * 2 >= len(votes)]


def sample(name, personas, verdicts, confirmed=False):
    seed, size = (f"{SEED} confirmed", PER_PRD_CONFIRMED) if confirmed else (SEED, PER_PRD)
    for persona, runs in personas.items():
        for d in runs:
            pool = (taken_as_confirmed if confirmed else left_out)(d)
            pick = random.Random(f"{seed} {name} {persona} {d['run']}").sample(pool, min(size, len(pool)))
            print(f"## {name}/{persona}/{d['run']}: {len(pick)} of {len(pool)}\n")
            for s in sorted(pick, key=lambda s: s["id"]):
                print(f"- [{s['id']}] {s['where']}\n  {s['text']}")
                if verdicts:
                    print(*(f"  => {v['settled']}/{v['kind']}: {v['why']}" for v in (x["sentences"][s["id"] - 1] for x in d["votes"])), sep="\n")
            print()


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("command", choices=["judge", "report", "sample"])
    cli.add_argument("sets", nargs="*")
    cli.add_argument("--only", default="1,2,3,4,5", help="numbers of the personas")
    cli.add_argument("--set", help="the set to report, or to draw the sample from")
    cli.add_argument("--confirmed", action="store_true", help="draw from what the judges took as said or agreed")
    cli.add_argument("--verdicts", action="store_true", help="show the answers of the judges with the sample")
    cli.add_argument("--out", type=Path, default=OUT)
    given = cli.parse_args()
    only = tuple(given.only.split(","))
    if given.command != "judge":
        sets = {n: {p: ds for p, ds in ps.items() if p.startswith(only)} for n, ps in S.load(given.out).items()}
        if given.command == "report":
            print(report({n: x for n, x in sets.items() if given.set in (None, n)}), end="")
        elif given.set in sets:
            sample(given.set, sets[given.set], given.verdicts, given.confirmed)
        else:
            cli.error(f"--set must be one of: {', '.join(sets)}")
        return 0
    jobs = [(prd.parent, given.out / name / prd.parts[-3] / (prd.parts[-2] + ".json"))
            for name, _, folder in (s.partition("=") for s in given.sets)
            for prd in sorted(Path(folder).glob("*/run-*/PRD.md")) if prd.parts[-3].startswith(only)]
    failed = 0
    with ThreadPoolExecutor(3) as pool:
        for (_, path), done in [(j, pool.submit(judge, *j)) for j in jobs]:
            try:
                rows = tally(done.result())["decisions"]
                print(f"{path.relative_to(given.out)}: {pct(without(rows), len(rows))}", flush=True)
            except UsageLimit as e:
                pool.shutdown(cancel_futures=True)
                print(f"usage limit, run the same command again later: {e}", file=sys.stderr)
                return 3
            except RunFailed as e:
                failed = 1
                print(f"{path.relative_to(given.out)}: {e}", file=sys.stderr, flush=True)
    return failed


if __name__ == "__main__":
    sys.exit(main())

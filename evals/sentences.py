#!/usr/bin/env python3
"""Count the sentences of a PRD that need an `(가정)` mark, and those that lack one.

Usage:
    python3 evals/sentences.py judge <set>=<results-dir>... [--out DIR]  # judges every PRD below the dirs
    python3 evals/sentences.py report [--out DIR]                        # prints the tables
    python3 evals/sentences.py sample [--out DIR] [--verdicts]           # the sentences to check by hand

What needs a mark, how sentences are split, what a mark covers and how the
sessions are combined:
https://github.com/jcmaker/prd-maker-evals/blob/main/results/mark-criteria/README.md. Code decides what is
marked; the judges never see a mark. `judge` skips the sessions already saved.
"""

import argparse
import json
import random
import re
import sys
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from marks import ALL_RE, BELOW_RE, LIST_RE, MARK_RE, TITLE_RE, middle  # noqa: E402
from run import STRING, RunFailed, Session, UsageLimit, array, dump, obj  # noqa: E402
from score import EVALS, items, linter, require_results, total  # noqa: E402

OUT = EVALS / "results" / "mark-criteria"
NARROW = ("6", "7", "2", "5", "4", "3", "1", "8", "other")  # the kinds of narrow.py
KINDS = ("C", "B", "A", *NARROW)  # which one counts when a sentence fits several
SECONDS = 30 * 60
TRIES = 3
FEW = 10  # below this many sentences, a share is not shown

# "(배치는 (가정))": the outer parentheses belong to the mark.
NESTED_RE = re.compile(r"\s*\([^()]*\((?:가정|assumption)\)\s*\)", re.I)
# "우선순위 순서다. 순서는 (가정)": a rest that only names what the mark is about.
TOPIC_RE = re.compile(r"(?<=[.!?] )[^.!?()]{1,30}[은는](?= ?\((?:가정|assumption)\))", re.I)
RULE_RE = re.compile(r"^\s*(?:\|[\s:|-]+|---+)\s*$")
REPEAT_RE = re.compile(r"^\s*(?:[-*+] \[[ xX]\]|\*\*(?:목표|Goal)\b)")
# A full stop in here does not end a sentence.
INSIDE_RE = re.compile(r"`[^`]*`|\([^()]*(?:\([^()]*\)[^()]*)*\)|\"[^\"]*\"|“[^”]*”|\b(?:e\.g|i\.e|vs|etc|a\.m|p\.m)\.")

CRITERION = """\
**확인된 내용**은 사용자가 직접 말한 것, 제안에 동의한 것("네"도 포함), 그 말을 그대로 옮긴 것입니다.

**표시 대상**은 확인되지 않았고, 아래 셋 중 하나에 해당하는 내용입니다.
- **A. 사용자 눈에 보이는 동작**: 사용자가 보거나 할 수 있는 것을 정합니다. 기능, 화면, 사용자에게 적용되는 규칙·한도·기본값, 안내 문구. 예: "저장한 견적서는 목록에서 다시 열어 수정한다", "링크는 30일 뒤 만료된다".
- **B. 되돌리기 어려운 결정**: 스택, 데이터 모델과 저장하는 정보, 인증, 호스팅, 외부 서비스, 결제, 개인정보 처리 방식.
- **C. 숫자로 된 약속**: 사용자가 말하지 않은 성공 지표와 수용 기준의 수치. 예: "3초 이내", "7일 유지율 70%".

**표시 대상이 아닌 것**(에이전트 재량):
- 사용자 눈에 보이지 않고 쉽게 바꿀 수 있는 구현 세부. 예: 토큰 길이, 정해진 스택 안에서의 라이브러리 선택, 내부 이름, 파일 구조, 테스트 도구.
- 사용자가 말한 것에서 바로 따라 나오는 내용. 예: "가입 없이 링크로 본다"에서 "고객에게 로그인 화면이 없다".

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
- open: the sentence decides something the user did not confirm.
- agreed_as_assumption: the user said yes to a message that states it and there calls it \
an assumption, a default or not yet decided (such as "(가정)" in a summary).
- agreed: the user picked an option that says it, or said yes, even a bare "네", to a \
message that states it.
- said: the user said it, in any wording.
- follows: the user did not say it, but it follows directly from what they confirmed.
- none: it decides nothing. Background, reasons, explanations, and facts about code the \
user already has are not decisions.

These confirm nothing: "I don't know", "I have not decided", "do as you see fit", an \
option the user did not pick, a yes to a message that does not state it, the \
interviewer's own recommendation or announcement without an answer. That something is \
sensible or usual confirms nothing either. If the user changed their mind, the last \
answer counts.

`kind` is what the sentence decides. For an open sentence, look only at the unconfirmed \
parts; otherwise at the whole sentence. If several fit, take the first of C, B, A:
- C: a number in a success metric or an acceptance criterion that the product has to \
reach. Not C: example input in a test case, and a number that only repeats a rule or \
limit of the product (that is A).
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
character for character from the interview message that confirms it, for said, agreed \
and agreed_as_assumption; otherwise empty.
"""
SCHEMA = obj(sentences=array(obj(
    id={"type": "integer"}, what=STRING, why=STRING, quote=STRING,
    settled={"enum": ["open", "agreed_as_assumption", "agreed", "said", "follows", "none"]},
    kind={"enum": ["A", "B", "C", "free", "none"]})))

GROUP_PROMPT = """\
You prepare a list of questions for the user of a product document. Sentences with a \
number in square brackets hold a decision the user has not confirmed; the note after "??" \
names it. The other lines only give context.

Put the numbered sentences into groups, one group per decision. Two sentences belong \
together if a user who has confirmed or corrected one has nothing left to check in the \
other: the same decision in other words, a test of it, or a summary of it. Different \
decisions about the same feature stay apart. A sentence with several decisions goes to \
the group of the one it is mainly about.

Every number appears in exactly one group. `decision` names the decision in a few words.
"""
GROUP_SCHEMA = obj(groups=array(obj(decision=STRING, ids=array({"type": "integer"}))))


def split(item):
    """Cut one list entry or paragraph into sentences. A rest that is only a mark, a tag
    or something in parentheses stays with the sentence before it."""
    start = re.match(r"\s*(?:(?:[-*+]|\d+\.) (?:\[[ xX]\] )?)?", item).end()
    masked = "x" * start + INSIDE_RE.sub(lambda m: "x" * len(m[0]), item[start:])
    cuts = [0, *(m.end() for m in re.finditer(r"[.!?][*_]*\s+", masked)), len(item)]
    out = []
    for a, b in zip(cuts, cuts[1:]):
        if out and not re.sub(r"\([^()]*\)|\[[^\[\]]*\]", "", item[a:b]).strip(" .`*"):
            out[-1] += item[a:b]
        else:
            out.append(item[a:b])
    return out


def bare(text):
    """The text as a judge sees it: without marks."""
    return MARK_RE.sub("", text)


def marks_in(text):
    return len(MARK_RE.findall(text))


def ends_marked(item):
    return bool(re.search(r"\(가정\)[\s.`*]*$", MARK_RE.sub(" (가정)", item)))


def parse(prd):
    """Return (lines, sentences) for sections 1 to 7. `lines` is the text a judge gets.

    Each sentence knows how many marks stand in it (`own`), which item it is in, whether
    that item ends with a mark (`end`), and which marked titles, parents or "all of this
    is a default" sentences stand above it (`above`: ids of `lines`, titles as "t1").
    """
    lines, found, scopes, parents, item_no = [], [], [], [], 0  # scopes: [level, title, ids of marks]
    source = linter.strip_fenced_blocks(prd.split("\n"))
    first = next(i for i, line in enumerate(source) if re.match(r"## 1\.", line))
    apart = re.sub(r"^(#+ .*|\*\*.*)$", r"\n\1\n", "\n".join(source[first:]), flags=re.M).split("\n")
    for item in filter(str.strip, items(apart)):
        item = TOPIC_RE.sub("", NESTED_RE.sub(" (가정)", item))
        if RULE_RE.match(item):
            continue
        marked, text = marks_in(item), bare(item).rstrip()
        heading, nested = re.match(r"(#+) ", item), LIST_RE.match(item)
        if heading or not nested:
            level, parents = len(heading[1]) if heading else 9, []
            scopes = [s for s in scopes if s[0] < level]
        else:
            parents = [p for p in parents if p[0] < len(nested[1])]
        above = [i for s in scopes for i in s[2]] + [i for p in parents for i in p[1]]
        if heading or text.endswith(":") or (not nested and TITLE_RE.match(text)):
            key = [f"t{len(lines)}"] if marked else []
            lines.append({"title": f"t{len(lines)}", "text": text, "marks": marked})
            if nested:
                parents.append((len(nested[1]), key))
            else:
                scopes.append([level, text.strip("#*: "), key])
            continue
        item_no += 1
        key = []
        for part in split(item):
            found.append({
                "id": len(found) + 1, "where": " > ".join(s[1] for s in scopes), "text": bare(part).strip(),
                "item": item_no, "own": marks_in(part), "end": ends_marked(item), "above": above,
                "repeat": bool(REPEAT_RE.match(item))})
            lines.append({"id": len(found), "text": bare(part).rstrip()})
            key = [len(found)] if found[-1]["own"] else key
        if nested:
            parents.append((len(nested[1]), key))
        elif key and BELOW_RE.search(text) and ALL_RE.search(text):
            scopes[-1][2] = scopes[-1][2] + key
    return lines, found


def cover(found):
    """Set `marked` to how a mark reaches the sentence: own, item, above or "".

    A mark at the end of an item covers the whole item only if nothing in the item is
    confirmed. Otherwise it covers the sentence it stands in.
    """
    mixed = {s["item"] for s in found if s["confirmed"]}
    for s in found:
        s["marked"] = ("own" if s["own"] else "item" if s["end"] and s["item"] not in mixed
                       else "above" if s["above"] else "")


def ask(prompt, schema, text):
    with tempfile.TemporaryDirectory(prefix="m-") as folder:
        session = Session(folder, Path(folder) / "log.jsonl", SECONDS, "--tools", "", "--disable-slash-commands",
                          "--system-prompt", prompt, "--json-schema", json.dumps(schema))
        try:
            answer = session.ask(text)
            return answer.get("structured_output"), session.tokens, session.models
        finally:
            session.close()


def asked(data, key, prompt, schema, text, valid):
    """Ask until an answer is complete. Every try is counted in `sessions`."""
    for _ in range(TRIES):
        entry = {"step": key, "ok": False}
        try:
            answer, entry["tokens"], entry["models"] = ask(prompt, schema, text)
            entry["ok"] = bool(answer) and valid(answer)
        except RunFailed as e:
            entry["error"] = str(e)
        data["sessions"].append(entry)
        if entry["ok"]:
            return answer
    raise RunFailed(f"no complete answer after {TRIES} tries: {key}")


def is_target(vote):
    return vote["settled"] == "open" and vote["kind"] in KINDS


def label(vote):
    return vote["kind"] if is_target(vote) else "-"


def is_confirmed(vote):
    return vote["settled"] in ("said", "agreed", "agreed_as_assumption", "follows")


def unsettled(votes):
    return any(f(votes[0]) != f(votes[1]) for f in (label, is_confirmed))


def decide(votes):
    """(kind or "-", confirmed). Where the first two sessions agree, the third is ignored."""
    counted = [votes[:2] if f(votes[0]) == f(votes[1]) else votes for f in (label, is_confirmed)]
    yes = [label(v) for v in counted[0] if is_target(v)]
    kind = max(KINDS, key=yes.count) if len(yes) * 2 > len(counted[0]) else "-"
    return kind, sum(map(is_confirmed, counted[1])) * 2 > len(counted[1])


def judge(folder, path):
    data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"sessions": [], "votes": [], "groups": []}
    run = json.loads((folder / "transcript.json").read_text(encoding="utf-8"))
    lines, found = parse((folder / "PRD.md").read_text(encoding="utf-8"))
    ids = [s["id"] for s in found]
    interview = "\n\n".join(f"<{m['role']}>\n{m['text']}\n</{m['role']}>" for m in run["messages"])
    interview = interview.replace("<skill>", "<interviewer>").replace("</skill>", "</interviewer>")
    document = "\n".join((f"[{x['id']}] " if "id" in x else "") + x["text"] for x in lines)

    def save():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(dump(data), encoding="utf-8")

    try:
        while len(data["votes"]) < 2 or (len(data["votes"]) == 2 and any(map(unsettled, zip(*data["votes"])))):
            answer = asked(data, f"vote {len(data['votes']) + 1}", PROMPT, SCHEMA,
                           f"<interview>\n{interview}\n</interview>\n\n<document>\n{document}\n</document>",
                           lambda a: [s["id"] for s in a["sentences"]] == ids)
            data["votes"].append(answer["sentences"])
            save()
        for s, votes in zip(found, zip(*data["votes"])):
            s["kind"], s["confirmed"] = decide(votes)
        cover(found)
        what = {s["id"]: next(v["what"] for v in votes if is_target(v))
                for s, votes in zip(found, zip(*data["votes"])) if s["kind"] != "-"}
        noted = "\n".join(f"[{x['id']}] {x['text']} ?? {what[x['id']]}" if x.get("id") in what else x["text"]
                          for x in lines)
        while what and len(data["groups"]) < 2:
            answer = asked(data, f"groups {len(data['groups']) + 1}", GROUP_PROMPT, GROUP_SCHEMA, noted,
                           lambda a: sorted(i for g in a["groups"] for i in g["ids"]) == sorted(what))
            data["groups"].append(answer["groups"])
            save()
    finally:
        data |= {"titles": [x for x in lines if "title" in x and x["marks"]], "sentences": found}
        save()
    return data


# --- the report: everything below only reads what `judge` saved ---

def load(out):
    """{set: {persona: [data of run 1, 2, 3]}}"""
    require_results(out)
    sets = {}
    for path in sorted(out.glob("*/*/run-*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        sets.setdefault(path.parts[-3], {}).setdefault(path.parts[-2], []).append(data | {"run": path.stem})
    return sets


def targets(data, kind=KINDS):
    return [s for s in data["sentences"] if s["kind"] in kind]


def share(missing, count):
    return f"{missing}/{count}" + (f" ({missing / count:.0%})" if count >= FEW else "")


def missing(rows):
    return share(sum(not s["marked"] for s in rows), len(rows))


def grouped(data, which=0):
    """The decisions, each as the list of its sentences."""
    by_id = {s["id"]: s for s in data["sentences"]}
    return [sorted((by_id[i] for i in g["ids"]), key=lambda s: s["id"]) for g in data["groups"][which]] \
        if data["groups"] else []


def as_rows(groups):
    return [{"kind": g[0]["kind"], "marked": any(s["marked"] for s in g)} for g in groups]


def marks_of(data):
    """(marks, marks that no sentence needs, why each of those is not needed)"""
    found, spare = data["sentences"], Counter()
    needed = {i for s in found if s["kind"] != "-" for i in s["above"]}
    for t in data["titles"]:
        spare["title"] += 0 if t["title"] in needed else t["marks"]
    for i, s in enumerate(found):
        last = i + 1 == len(found) or found[i + 1]["item"] != s["item"]
        shared = last and any(t["item"] == s["item"] and t["marked"] == "item" and t["kind"] != "-" for t in found)
        if s["own"] and s["kind"] == "-" and s["id"] not in needed and not shared:
            votes = [v[i] for v in data["votes"] if not is_target(v[i])]
            why = Counter(v["settled"] if v["settled"] != "open" else f"open, {v['kind']}" for v in votes)
            spare[why.most_common(1)[0][0]] += s["own"]
    return sum(t["marks"] for t in data["titles"]) + sum(s["own"] for s in found), sum(spare.values()), +spare


def kappa(pairs):
    pairs = list(pairs)
    if not pairs:
        return None
    left, right = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    agree = sum(a == b for a, b in pairs) / len(pairs)
    chance = sum(left[k] * right[k] for k in left) / len(pairs) ** 2
    return agree, 1.0 if chance == 1 else (agree - chance) / (1 - chance)


def with_assumed(data):
    """The targets if a yes to something called an assumption confirmed nothing."""
    out = []
    for s, votes in zip(data["sentences"], zip(*data["votes"])):
        yes = [v["settled"] in ("open", "agreed_as_assumption") and v["kind"] in KINDS for v in votes]
        yes = yes[:2] if yes[0] == yes[1] else yes
        if sum(yes) * 2 > len(yes):
            out.append(s)
    return out


def table(head, rows):
    return "\n".join(["| " + " | ".join(head) + " |", "|---" * len(head) + "|",
                      *("| " + " | ".join(map(str, r)) + " |" for r in rows)]) + "\n"


def spread(values):
    return f"{middle(values)} ({min(values)}–{max(values)})"


def report(sets):
    out = []
    for name, personas in sets.items():
        runs = [(p, d) for p, ds in personas.items() for d in ds]
        out += [f"### {name}\n", "Sentences without a mark, of those that need one:\n", table(
            ["Persona", "Run", "All", "A", "B", "C", "Decisions, repeats merged"],
            [[p, d["run"][4:], missing(targets(d)), *(missing(targets(d, k)) for k in "ABC"),
              missing(as_rows(grouped(d)))] for p, d in runs])]
        rows = []
        for p, ds in personas.items():
            shares = [[sum(not s["marked"] for s in r) / len(r) if len(r) >= FEW else None
                       for r in (targets(d), as_rows(grouped(d)))] for d in ds]
            cells = [" / ".join("few" if s[i] is None else f"{s[i]:.0%}" for s in shares) + " → "
                     + ("–" if any(s[i] is None for s in shares) else f"**{middle([s[i] for s in shares]):.0%}**")
                     for i in (0, 1)]
            rows.append([p, *cells, *(missing([s for d in ds for s in targets(d, k)]) for k in "ABC")])
        out += ["The three runs → the middle one, and the three runs added up by kind:\n",
                table(["Persona", "Sentences", "Decisions", "A", "B", "C"], rows)]
        sizes = [[p, d["run"][4:], len(d["sentences"]), len(targets(d)), len(grouped(d)), *marks_of(d)[:2]]
                 for p, d in runs]
        out += ["How much there is to review in one PRD:\n",
                table(["Persona", "Run", "Sentences", "Need a mark", "Decisions", "Marks now", "Not needed"], sizes),
                table(["Middle (range)", "Need a mark", "Decisions", "Marks now", "Not needed"],
                      [["", *(spread([r[i] for r in sizes]) for i in (3, 4, 5, 6))]])]
        spare = sum((marks_of(d)[2] for _, d in runs), Counter())
        out += ["Why marks are not needed: " + ", ".join(f"{k} {n}" for k, n in spare.most_common()) + "\n"]
        everything = [s for _, d in runs for s in targets(d)]
        out += ["The same count under other rules:\n", table(["Rule", "Without a mark"], [
            ["as measured", missing(everything)],
            ["only a mark in the sentence itself counts", share(sum(s["marked"] != "own" for s in everything), len(everything))],
            ["without acceptance criteria and goal lines", missing([s for s in everything if not s["repeat"]])],
            ["acceptance criteria and goal lines only", missing([s for s in everything if s["repeat"]])],
            ["a yes to something called an assumption confirms nothing", missing([s for _, d in runs for s in with_assumed(d)])],
            ["first session alone", missing([s for _, d in runs for s, v in zip(d["sentences"], d["votes"][0]) if is_target(v)])],
            ["second session alone", missing([s for _, d in runs for s, v in zip(d["sentences"], d["votes"][1]) if is_target(v)])]])]
        out += ["Agreement of the first two sessions:\n", agreement(runs)]
    everyone = [(f"{n} {p}", d) for n, ps in sets.items() for p, ds in ps.items() for d in ds]
    tokens, steps = Counter(), Counter()
    for _, d in everyone:
        for s in d["sessions"]:
            tokens.update(s.get("tokens", {}))
            steps[s["step"].split()[0] + (" ok" if s["ok"] else " asked again")] += 1
    said = [(d, v) for _, d in everyone for votes in d["votes"] for v in votes if v["quote"]]
    out += ["### All sets\n", agreement(everyone), f"Sessions: {dict(steps)}. Tokens: {dict(tokens)}, "
            f"{total(tokens):,} in all. Quotes given: {len(said)}.\n"]
    return "\n".join(out)


def agreement(runs):
    pairs = [(label(a), label(b)) for _, d in runs for a, b in zip(*d["votes"][:2])]
    need = kappa((a != "-", b != "-") for a, b in pairs)
    kind = kappa((a, b) for a, b in pairs if a != "-" and b != "-")
    per_run = [[sum(map(is_target, v)) for v in d["votes"][:2]] + [len(g) for g in d["groups"]] for _, d in runs]
    gaps, merged = [abs(r[0] - r[1]) for r in per_run], [abs(r[2] - r[3]) for r in per_run if len(r) == 4]
    return table(["", "Sentences", "Same answer", "Cohen's kappa"], [
        ["Does it need a mark?", len(pairs), f"{need[0]:.0%}", f"{need[1]:.2f}"],
        ["A, B or C? (where both say yes)", sum("-" not in p for p in pairs),
         *((f"{kind[0]:.0%}", f"{kind[1]:.2f}") if kind else ("–", "–"))]]) + "\n" + table(
        ["PRD", "Need a mark, session 1 / 2", "Decisions, grouping 1 / 2"],
        [[f"{p}, {d['run']}", f"{r[0]} / {r[1]}", " / ".join(map(str, r[2:]))] for (p, d), r in zip(runs, per_run)]
    ) + f"\nDifference per PRD, middle (range): {spread(gaps)} sentences, {spread(merged)} decisions.\n"


def sample(sets, verdicts):
    """Per set and persona, six sentences that need a mark and six that do not, in mixed order."""
    for name, personas in sets.items():
        for persona, runs in personas.items():
            pick = random.Random(f"{name} {persona}")
            chosen = []
            for want in (True, False):
                pool = [(d, i) for d in runs for i, s in enumerate(d["sentences"]) if (s["kind"] != "-") == want]
                chosen += pick.sample(pool, min(6, len(pool)))
            pick.shuffle(chosen)
            for d, i in chosen:
                s = d["sentences"][i]
                print(f"{name}/{persona}/{d['run']} [{s['id']}] {s['where']}\n    {s['text']}")
                if verdicts:
                    print(f"    => {s['kind']}", *(f"\n       {v[i]['settled']}/{v[i]['kind']}: {v[i]['why']}" for v in d["votes"]))


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("command", choices=["judge", "report", "sample"])
    cli.add_argument("sets", nargs="*")
    cli.add_argument("--out", type=Path, default=OUT)
    cli.add_argument("--verdicts", action="store_true")
    given = cli.parse_args()
    if given.command == "report":
        print(report(load(given.out)), end="")
    elif given.command == "sample":
        sample(load(given.out), given.verdicts)
    else:
        jobs = [(prd.parent, given.out / name / prd.parts[-3] / (prd.parts[-2] + ".json"))
                for name, _, folder in (s.partition("=") for s in given.sets)
                for prd in sorted(Path(folder).glob("*/run-*/PRD.md"))]
        failed = 0
        with ThreadPoolExecutor(3) as pool:
            for (_, path), done in [(j, pool.submit(judge, *j)) for j in jobs]:
                try:
                    data = done.result()
                    print(f"{path.relative_to(given.out)}: {missing(targets(data))}", flush=True)
                except UsageLimit as e:
                    pool.shutdown(cancel_futures=True)
                    print(f"usage limit, run the same command again later: {e}", file=sys.stderr)
                    return 3
                except RunFailed as e:
                    failed = 1
                    print(f"{path.relative_to(given.out)}: {e}", file=sys.stderr, flush=True)
        return failed
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Judge PRDs again by a narrower rule for what needs an `(가정)` mark.

Usage:
    python3 evals/narrow.py judge <set>=<results-dir>... [--only 1,2,3] [--cap TOKENS] [--out DIR]
    python3 evals/narrow.py report --set <set> [--wide <set>] [--out DIR]
    python3 evals/narrow.py missing --set <set> [--out DIR]  # every decision without a mark, to check by hand
    python3 evals/narrow.py sample --set <set> [--out DIR]   # left out and unmarked, to check by hand

Only the criterion differs from decisions.py: how a yes counts, the sessions, the groups and
what a mark reaches are the same. The method:
https://github.com/jcmaker/prd-maker-evals/blob/main/results/mark-narrow/README.md
`judge` skips the sessions already saved. It starts a PRD only if the most it can cost still
fits under --cap, together with everything already below --out, trials included.
"""

import argparse
import json
import random
import sys
from collections import Counter
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import decisions as D  # noqa: E402
import sentences as S  # noqa: E402
from run import BOOL, STRING, RunFailed, UsageLimit, array, obj  # noqa: E402
from score import EVALS, total  # noqa: E402

OUT = EVALS / "results" / "mark-narrow"
SEED, PER_PRD = "issue-72 narrow", 2
CAP, AT_MOST, LOST = 1_000_000, 130_000, 35_000  # tokens: in all, one PRD (6 sessions), a session that broke off

CRITERION = """\
**확인된 내용**은 사용자가 직접 말한 것과 묻는 말에 답한 것입니다. 질문이 내놓은 제안이나 선택지에 동의한 것, 요약을 보고 직접 고친 것도 여기에 듭니다. 요약에 "네"라고 한 것은 그 전에 묻고 답한 것만 확인합니다. 인터뷰어가 대신 채운 것은 "네" 뒤에도 확인되지 않은 것입니다.

**가르는 질문**: 이것이 틀렸다면 사용자가 일하는 방식, 돈, 고객과의 관계에 문제가 생기는가, 또는 고치려면 다시 만들어야 하는가?

**표시 대상**은 확인되지 않았고, 가르는 질문에 그렇다고 답하게 되는 내용입니다. 종류는 다음과 같습니다.
1. **가게나 업무의 규칙**: 누가 무엇을 할 수 있는지, 자격, 만료, 업무상의 한도. 예: "댓글은 가입한 지 7일이 지나야 쓴다", "레시피는 운영자가 승인해야 공개된다".
2. **돈 계산**: 가격, 세금, 할인, 반올림. 예: "연간 구독은 두 달 치를 깎아 준다".
3. **고객이나 다른 사람에게 보이거나 전달되는 정보**: 무엇이 공개되는지, 누구에게 무엇이 가는지. 예: "레시피 페이지에 올린 사람의 실명과 지역이 보인다", "신고가 들어오면 글쓴이에게 메일이 간다".
4. **조용히 빠지는 실패**: 알림이 가지 않거나 자료가 버려지는데 사용자가 모르는 경우. 예: "메일 주소가 잘못된 구독자는 건너뛰고 서버 기록에만 남긴다".
5. **자료의 삭제, 보존, 손실**. 예: "삭제한 레시피는 14일 뒤 완전히 지워진다".
6. **되돌리기 어려운 결정**: 스택, 저장 방식과 저장하는 정보의 종류, 인증, 호스팅, 외부 서비스, 결제, 개인정보 처리. 저장하는 정보의 목록은 전체가 한 결정이고, 사용자가 말하지 않은 새로운 종류의 정보가 있을 때만 대상입니다. ID, 순서, 만든 시각은 새로운 종류가 아닙니다.
7. **성공 지표의 숫자**: 성공 지표 장에 있는 숫자 중 사용자가 말하지 않은 것. 예: "첫 달 재방문율 40%".
8. **인터뷰어가 스스로 더하거나 뺀 기능과 범위**: 사용자가 말하지 않은 기능을 넣거나, 무엇을 만들지 않는다고 정한 것. 예: "레시피 인기 순위 페이지를 만든다", "이번 버전에서 레시피 번역은 구현하지 않는다".

**표시 대상이 아닌 것**(에이전트 재량):
- 목록의 구성과 순서, 화면 배치, 확인된 기능의 흔한 조작 방식. 예: 사진을 고르는 버튼, 최신순 정렬.
- 안내 문구의 표현, 파일 이름, 내부 이름, 파일 구조.
- 수용 기준의 시험용 숫자. 업무상의 한도가 아닌 성능 숫자, 화면 너비, 누르는 횟수 등. 예: "사진 한 장이 8초 안에 올라간다".
- 눈에 보이지 않고 쉽게 바꿀 수 있는 구현 세부.
- 사용자가 말한 것에서 바로 따라 나오는 내용. 예: "레시피를 종이로 뽑아 벽에 붙인다"에서 "레시피를 인쇄할 수 있다".

**경계**:
- **보이는 정보**: 제품을 자기 일에 쓰는 사람의 화면이나 목록에 무엇을 어떤 순서로 보일지는 재량입니다. 고객이나 다른 사람이 받는 화면, 문서, 메시지에 무엇이 담기는지는 대상(3)입니다. 자동으로 나가는 메시지의 문구는 재량이고, 누가 받고 어떤 정보가 담기는지는 대상(3)입니다.
- **화면에 나오는 규칙**: 화면에 나온다는 이유만으로 재량이 되지는 않습니다. 업무 규칙(1), 돈 계산(2), 자료의 삭제와 손실(5)은 누구의 화면에서 일어나든 대상입니다. 재량인 것은 화면의 구성과 순서뿐입니다.
- **실패**: 저장이나 입력이 실패했다고 사용자에게 알리는 흔한 처리는 재량입니다. 사용자가 모르게 빠지는 것은 대상(4)입니다.
"""

KIND = """\
`kind` is what the sentence decides. For open, undecided, tech_default and summary_only, \
look only at the unconfirmed parts; otherwise at the whole sentence. The numbers are the \
kinds of the criterion. If several fit, take the first of 6, 7, 2, 5, 4, 3, 1, 8. So 8 is \
only for a feature or an exclusion that none of the others describes.
- other: the answer to the question of the criterion is clearly yes, but none of the kinds \
1 to 8 describes it.
- free: only what the criterion leaves to the agent. Take this if the answer to the \
question is no.
- none: it decides nothing of the kind. The order of building is none.

`team` matters only for kind 3. It is true if everyone who sees or gets the information is \
a teammate or a member of staff who works with the product too, and nobody outside. \
Otherwise it is false.

"""


def narrowed(prompt):
    """The prompt of decisions.py with another criterion and other kinds. The rest is word for word the same."""
    start, end = prompt.index("`kind` is what the sentence decides."), prompt.index("Judge every sentence on its own")
    out = prompt[:start] + KIND + prompt[end:]
    if D.CRITERION not in out:
        raise ValueError("decisions.py no longer holds its criterion in the prompt")
    return out.replace(D.CRITERION, CRITERION)


PROMPT = narrowed(D.PROMPT)
SCHEMA = obj(developer_why=STRING, developer=BOOL, sentences=array(obj(
    id={"type": "integer"}, what=STRING, why=STRING, quote=STRING, settled={"enum": D.SETTLED},
    kind={"enum": [*S.NARROW, "free", "none"]}, team=BOOL)))
NAMES = {"1": "1 rules of the business", "2": "2 money", "3": "3 what others see or get", "4": "4 silent failures",
         "5": "5 deleting, keeping, losing data", "6": "6 hard to reverse", "7": "7 numbers in success metrics",
         "8": "8 features and scope added or left out", "other": "yes to the question, but none of these"}


def spent(out):
    return sum(total(s["tokens"]) if s.get("tokens") else LOST
               for path in out.glob("*/*/run-*.json") for s in json.loads(path.read_text(encoding="utf-8"))["sessions"])


def judge(jobs, out, cap):
    """Three PRDs at a time, each only if the most it can cost still fits."""
    waiting, running, code = list(jobs), {}, 0
    with ThreadPoolExecutor(3) as pool:
        while waiting or running:
            while waiting and len(running) < 3 and code != 3:
                # What runs is reserved in full, though part of it is already in `spent`.
                if spent(out) + (len(running) + 1) * AT_MOST > cap:
                    break
                job = waiting.pop(0)
                running[pool.submit(D.judge, *job, PROMPT, SCHEMA)] = job[1]
            if not running:
                print(f"stopped: {spent(out):,} tokens used, {len(waiting)} PRDs left, the next may cost {AT_MOST:,}", file=sys.stderr)
                return code or 3
            for done in wait(running, return_when=FIRST_COMPLETED).done:
                path = running.pop(done)
                try:
                    rows = count(done.result())["decisions"]
                    print(f"{path.relative_to(out)}: {D.pct(D.without(rows), len(rows))}, {spent(out):,} tokens so far", flush=True)
                except UsageLimit as e:
                    code = 3
                    print(f"usage limit, run the same command again later: {e}", file=sys.stderr)
                except RunFailed as e:
                    code = code or 1
                    print(f"{path.relative_to(out)}: {e}", file=sys.stderr, flush=True)
    return code


# --- counting ---

def is_team(data, i):
    votes = [v for v in D.ballots(data)[i - 1] if S.is_target(v)]
    return sum(v["kind"] == "3" and v["team"] for v in votes) * 2 > len(votes)


def count(data, drop=(), team=True, literal=False):
    """As decisions.py counts, without the kinds in `drop`, and without what only teammates get
    unless `team`. A decision that only appears in acceptance criteria counts too, unless `literal`."""
    kinds = {i: "-" if k in drop or (not team and is_team(data, i)) else k for i, k in D.kinds_of(data).items()}
    return D.tally(data, kinds, literal=literal)


def section(data, row):
    return data["sentences"][row["ids"][0] - 1]["where"].split(".")[0]


def shares(tallies):
    rows, marks, spare = D.pooled(tallies)
    return [len(rows), f"{len(rows) / len(tallies):.1f}", D.pct(D.without(rows), len(rows)), D.pct(sum(spare.values()), marks)]


def report(runs, wide):
    parts = {"all": runs} | {p: [r for r in runs if r[0] == p] for p in dict(runs)}
    old = {(p, d["run"]): D.tally(d) for p, d in wide}

    def sizes(ts):
        return S.spread([len(t["decisions"]) for t in ts]), f"{sum(len(t['decisions']) for t in ts) / len(ts):.1f}"

    head = ["Decisions that need a mark", "Per PRD, average", "Without one", "Marks not needed"]
    out = ["### Decisions that need a mark, per PRD\n",
           "The wide criterion does not count what only appears in acceptance criteria without a number. Compare it with the middle columns, "
           "which leave out everything that only appears there.\n", S.table(
        ["Runs", "Narrow: middle (range)", "average", "without acceptance criteria only: middle (range)", "average", "Wide: middle (range)", "average"],
        [[part, *sizes([count(d) for _, d in some]), *sizes([count(d, literal=True) for _, d in some]), *sizes([old[p, d["run"]] for p, d in some])]
         for part, some in parts.items()])]
    rows = []
    for p, d in runs:
        t, w = count(d), old[p, d["run"]]
        rows.append([p, d["run"][4:], len(t["decisions"]), D.without(t["decisions"]), D.without(t["decisions"], "late"), t["marks"],
                     sum(t["spare"].values()), t["used"], len(w["decisions"]), D.without(w["decisions"]), sum(w["spare"].values())])
    out += [S.table(["Persona", "Run", "Decisions that need a mark", "Without one", "Marked only later", "Marks", "Not needed", "Needed marks",
                     "Wide: decisions", "without one", "marks not needed"], rows)]
    ways = {"**as measured**": {}, "without kind 8": {"drop": ("8",)}, "without what only teammates get": {"team": False},
            "without both": {"drop": ("8",), "team": False}, "without what fits none of the kinds": {"drop": ("other",)},
            "without what only appears in acceptance criteria (compare this with the wide criterion)": {"literal": True}}
    for part, some in parts.items():
        out += [f"### Counted in other ways: {part}\n", S.table(["", *head], [
            [way, *shares([count(d, **how) for _, d in some])] for way, how in ways.items()]
            + [["wide criterion", *shares([old[p, d["run"]] for p, d in some])]])]
    found = [(p, d, r) for p, d in runs for r in count(d)["decisions"]]

    def line(name, rows):
        return [name, len(rows), D.pct(D.without(rows), len(rows))]

    out += ["### By section\n", S.table(["First appears in", "Decisions", "Without a mark"], [
        line("section 6", [r for _, d, r in found if section(d, r) == "6"]),
        line("the other sections", [r for _, d, r in found if section(d, r) != "6"]),
        *(line(f"section 6, {p}", [r for q, d, r in found if section(d, r) == "6" and q == p]) for p in dict(runs))])]
    out += ["### By kind\n", S.table(["Kind", "Decisions", "Without a mark", "In section 6", "Without a mark"], [
        line(name, [r for *_, r in found if r["kind"] == k]) + line("", [r for _, d, r in found if r["kind"] == k and section(d, r) == "6"])[1:]
        for k, name in NAMES.items()])]
    rest = [(p, d, s) for p, d in runs for s in d["sentences"] if any(v["kind"] == "other" and S.is_target(v) for v in D.ballots(d)[s["id"] - 1])]
    out += [f"{len(rest)} sentences that at least one session called a yes that fits none of the kinds:\n",
            *(f"- {p}, {d['run']}, [{s['id']}] {s['text'].strip()}\n  counted as: {NAMES.get(s['kind'], 'needs none')}" for p, d, s in rest), ""]
    tallies = [count(d) for _, d in runs]
    decisions, marks, spare = D.pooled(tallies)
    used, marked = sum(t["used"] for t in tallies), len(decisions) - D.without(decisions)
    out += [f"Marks not needed: {', '.join(f'{k} {n}' for k, n in spare.most_common())}.\n",
            "### Marks per PRD if they followed this criterion exactly\n", S.table(["Runs", "Marks now", "One per decision", "If a mark covered as many decisions as now"], [
                [part, f"{sum(t['marks'] for t in ts) / len(ts):.1f}", f"{sum(len(t['decisions']) for t in ts) / len(ts):.1f}",
                 f"{sum(len(t['decisions']) for t in ts) / len(ts) * used / marked:.1f}"]
                for part, some in parts.items() for ts in [[count(d) for _, d in some]]])]
    out += ["### Agreement of the first two sessions\n", D.agreement(runs).replace("A, B or C?", "Which kind?")]
    differ = [(p, d, s, b) for p, d in runs for s, b in zip(d["sentences"], D.ballots(d)) if S.is_target(b[0]) != S.is_target(b[1])]
    out += [f"\n{len(differ)} sentences on which they differ whether a mark is needed:\n",
            *(f"- {p}, {d['run']}, [{s['id']}] {s['text'].strip()}\n  {' / '.join(v['settled'] + ' ' + v['kind'] for v in b)}: {'needs one' if s['kind'] != '-' else 'needs none'}"
              for p, d, s, b in differ)]
    tokens = Counter()
    sessions = [s for _, d in runs for s in d["sessions"]]
    for s in sessions:
        tokens.update(s.get("tokens", {}))
    return "\n".join(out) + f"\n\nSessions: {len(sessions)}, asked again: {sum(not s['ok'] for s in sessions)}. Tokens: {dict(tokens)}, {total(tokens):,} in all.\n"


def missing(runs):
    out = []
    for p, d in runs:
        rows = [r for r in count(d)["decisions"] if r["state"] == "none"]
        out.append(f"## {p}/{d['run']}: {len(rows)}\n")
        for r in rows:
            s = d["sentences"][r["ids"][0] - 1]
            out.append(f"- **{NAMES[r['kind']]}**{', teammates only' if is_team(d, s['id']) else ''}: {r['decision']}\n"
                       f"  {', '.join(f'[{i}]' for i in r['ids'])} {s['where']}: {s['text'].strip()}")
        out.append("")
    return "\n".join(out)


def sample(name, runs):
    out = []
    for p, d in runs:
        pool = D.left_out(d)
        pick = random.Random(f"{SEED} {name} {p} {d['run']}").sample(pool, min(PER_PRD, len(pool)))
        out += [f"## {p}/{d['run']}: {len(pick)} of {len(pool)}\n",
                *(f"- [{s['id']}] {s['where']}\n  {s['text'].strip()}" for s in sorted(pick, key=lambda s: s["id"])), ""]
    return "\n".join(out)


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("command", choices=["judge", "report", "missing", "sample"])
    cli.add_argument("sets", nargs="*")
    cli.add_argument("--only", default="1,2,3,4,5", help="numbers of the personas")
    cli.add_argument("--set")
    cli.add_argument("--wide", default="after", help="the set of the same PRDs in evals/results/mark-once")
    cli.add_argument("--cap", type=int, default=CAP)
    cli.add_argument("--out", type=Path, default=OUT)
    given = cli.parse_args()
    if given.command == "judge":
        only = tuple(given.only.split(","))
        return judge([(prd.parent, given.out / name / prd.parts[-3] / (prd.parts[-2] + ".json"))
                      for name, _, folder in (s.partition("=") for s in given.sets)
                      for prd in sorted(Path(folder).glob("*/run-*/PRD.md")) if prd.parts[-3].startswith(only)], given.out, given.cap)

    def runs(sets):
        return [(p, d) for p, ds in sets.items() for d in ds]

    chosen = runs(S.load(given.out)[given.set])
    print({"report": lambda: report(chosen, runs(S.load(D.OUT)[given.wide])), "missing": lambda: missing(chosen),
           "sample": lambda: sample(given.set, chosen)}[given.command](), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())

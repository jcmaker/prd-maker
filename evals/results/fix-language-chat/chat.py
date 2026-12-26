#!/usr/bin/env python3
"""Short sessions for #64: fixed user messages, no stand-in user, no judge model.

Usage:
    python3 chat.py run before|after|brief|korean <n> <git-ref>
    python3 chat.py check

`run` records one session as <kind>-<n>.json, plus <kind>-<n>.PRD.md for a brief.
It starts nothing if the longest such session might not fit under TOKEN_CAP.
`check` decides from the recorded files and calls no model. README.md has the rules.
"""

import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
EVALS = HERE.parents[1]
sys.path[:0] = [str(EVALS), str(HERE.parent / "fix-language-small-model")]
import run  # noqa: E402
from check import HANGUL, mixed  # noqa: E402

TOKEN_CAP = 1_200_000  # cache reads included, over everything recorded in this folder
HAIKU = "claude-haiku-5-5"
ENGLISH = [run.load_persona("1-developer-greenfield")["opening"],
           "I haven't decided that yet.", "I haven't decided on that yet."]
KOREAN = [run.load_persona("4-terse-fatigued")["opening"], "잘 모르겠어요.", "그래도 잘 모르겠어요."]
BRIEF = """\
I want a Slack bot that pings reviewers when a GitHub PR has been waiting for review \
more than 8 working hours. TypeScript, Slack Bolt, Postgres. Our team's PRs wait two \
days for review on average. It is only for our one team of 8 engineers. Features: \
detect waiting PRs, DM the reviewer, post a channel summary every morning. DM alerts \
come first, the summary after that. Leave out: support for multiple teams, a web \
dashboard, GitLab. Success: the median review wait drops below 24 hours. Postgres is \
the company standard and can't be changed. It deploys to our in-house Kubernetes. \
Data: PR number, reviewer, time requested, time of last alert. Weekends don't count \
toward the waiting time. That is everything I know, so don't ask me anything else: \
assume the rest and write PRD.md."""
YES = "Yes, that's right. I have nothing to add. Write PRD.md."
# kind: model, user messages, most tokens one session is expected to use
KINDS = {
    "before": (HAIKU, ENGLISH, 80_000),
    "after": (HAIKU, ENGLISH, 80_000),
    "brief": (HAIKU, [BRIEF] + [YES] * 4, 400_000),
    "korean": (run.MODEL, KOREAN, 80_000),
}
ANNOUNCED = re.compile(r"(?:use|using) the prd-maker skill", re.I)
KOREAN_MARK = re.compile(r"\(가정|\[변경 금지\]")
ENGLISH_MARK = re.compile(r"\(assumption|\[DO NOT CHANGE\]", re.I)


def recorded():
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(HERE.glob("*-*.json"))]


def used(events):
    """Tokens by request, for a session that ended without a total. Output is a lower bound."""
    usage = {e["message"]["id"]: e["message"]["usage"] for e in events if e["type"] == "assistant"}
    names = {"input": "input_tokens", "output": "output_tokens",
             "cache_write": "cache_creation_input_tokens", "cache_read": "cache_read_input_tokens"}
    return {k: sum(u.get(v) or 0 for u in usage.values()) for k, v in names.items()}


def session(kind, number, ref):
    model, script, most = KINDS[kind]
    left = TOKEN_CAP - sum(sum(r["tokens"].values()) for r in recorded())
    if left < most:
        print(f"not started: {left:,} tokens left, {kind} may need {most:,}")
        return 1
    root = Path(tempfile.mkdtemp(prefix="w-"))
    work, document = root / "work", root / "work/PRD.md"
    work.mkdir()
    run.extract(ref, root / "plugin")
    logs = Path(tempfile.mkdtemp(prefix="prd-maker-logs-"))
    print(f"raw log (private, not for the repo): {logs}")
    messages, said, events, waiting = [], [], [], list(script)
    status, delivered = "ok", False
    skill = run.Session(work, logs / "skill.jsonl", 15 * 60, "--plugin-dir", str(root / "plugin"),
                        "--tools", run.SKILL_TOOLS, "--permission-mode", "acceptEdits",
                        "--permission-prompt-tool", "stdio", model=model)

    def reply():
        """Close the skill's message. Returns the next user message, None if that was the last."""
        nonlocal delivered
        delivered = document.exists()
        messages.append({"role": "skill", "text": "\n\n".join(said)})
        said.clear()
        if delivered or not waiting:
            return None
        messages.append({"role": "user", "text": waiting.pop(0)})
        return messages[-1]["text"]

    try:
        messages.append({"role": "user", "text": waiting.pop(0)})
        skill.say(f"/prd-maker:prd-maker {messages[0]['text']}")
        ended = False
        while not ended:
            for event in skill.events():
                events.append(event)
                if sum(used(events).values()) > left:
                    raise run.RunFailed("token cap reached")
                if event["type"] == "assistant":
                    said += [b["text"] for b in event["message"]["content"] if b["type"] == "text"]
                elif event["type"] == "control_request":
                    request = event["request"]
                    given = request["input"]
                    if request["tool_name"] != "AskUserQuestion":
                        bad = run.outside(request["tool_name"], given, root)
                        skill.answer(event, **(
                            {"behavior": "deny", "message": "Only this folder is available."} if bad
                            else {"behavior": "allow", "updatedInput": given}))
                        continue
                    said += [run.show(q) for q in given["questions"]]
                    answer = reply()
                    if answer is None:
                        ended = skill.stopping = True
                        skill.answer(event, behavior="deny", message="Stop here.", interrupt=True)
                    else:
                        skill.answer(event, behavior="allow", updatedInput={
                            **given, "answers": {q["question"]: answer for q in given["questions"]}})
            if not ended:
                answer = reply()
                if answer is None:
                    ended = True
                else:
                    skill.say(answer)
        if kind == "brief" and not delivered:
            status = "failed: no PRD.md"
    except (run.RunFailed, run.UsageLimit) as e:
        status = f"failed: {e}"
    finally:
        skill.close()
    record = {
        "kind": kind, "run": number, "status": status, "model": skill.models or [model],
        "skill_commit": subprocess.run(["git", "rev-parse", f"{ref}^{{commit}}"], cwd=run.REPO, check=True,
                                       capture_output=True, text=True).stdout.strip(),
        "claude_code": skill.init.get("claude_code_version"),
        "tokens": skill.tokens or used(events), "messages": messages,
    }
    if skill.init:
        record["isolation"] = run.isolation(events, root)
        broken = [k for k, v in record["isolation"].items() if v is False]
        if broken and status == "ok":
            record["status"] = f"failed: not isolated: {', '.join(broken)}"
    name = f"{kind}-{number}"
    if document.exists():
        prd = run.public(document.read_text(encoding="utf-8"), root)
        (HERE / f"{name}.PRD.md").write_text(prd, encoding="utf-8")
    text = run.public(json.dumps(record, ensure_ascii=False), root)
    (HERE / f"{name}.json").write_text(run.dump(json.loads(text)), encoding="utf-8")
    shutil.rmtree(root)
    print(name, record["status"], f"{sum(record['tokens'].values()):,} tokens")
    return 0


def check():
    done = [r for r in recorded() if r["status"] == "ok"]
    kinds = {k: [r for r in done if r["kind"] == k] for k in KINDS}

    def said(r):
        return [m["text"] for m in r["messages"] if m["role"] == "skill"]

    def clean_korean(r):
        text = "\n".join(said(r))
        return (all(map(HANGUL.search, said(r))) and not any(map(mixed, said(r)))
                and not ANNOUNCED.search(text) and not ENGLISH_MARK.search(text))

    def clean_brief(r):
        prd = (HERE / f"brief-{r['run']}.PRD.md").read_text(encoding="utf-8")
        return (not HANGUL.search(prd) and not HANGUL.search(said(r)[-1])
                and "[DO NOT CHANGE]" in prd and "(assumption" in prd)

    before = [bool(KOREAN_MARK.search("\n".join(said(r)))) for r in kinds["before"]]
    after = [not HANGUL.search("\n".join(said(r))) for r in kinds["after"]]
    brief, korean = [list(map(f, kinds[k])) for f, k in ((clean_brief, "brief"), (clean_korean, "korean"))]
    marked = sum(bool(KOREAN_MARK.search("\n".join(said(r)))) for r in kinds["korean"])
    files = [p for p in (EVALS.parent / "skills").rglob("*") if p.is_file() and p.suffix != ".pyc"]
    left_over = [p.name for p in files if "이 PRD대로 구현해줘" in p.read_text(encoding="utf-8")]
    results = [
        ("1 before: a Korean mark in", len(before) == 3 and any(before), f"{sum(before)} of {len(before)}"),
        ("2 after: no Korean in", len(after) == 5 and all(after), f"{sum(after)} of {len(after)}"),
        ("3 brief: English PRD and delivery in", len(brief) == 1 and all(brief), f"{sum(brief)} of {len(brief)}"),
        ("4 korean: no English in", len(korean) == 3 and all(korean),
         f"{sum(korean)} of {len(korean)}; {marked} say a mark, {len(korean) - marked} do not"),
        ("5 handoff sentence gone from skills/", not left_over, ", ".join(left_over) or "none left"),
    ]
    for label, ok, count in results:
        print(f"{'yes' if ok else 'NO '}  {label} {count}")
    print(f"tokens: {sum(sum(r['tokens'].values()) for r in recorded()):,}")
    return 0 if all(ok for _, ok, _ in results) else 1


if __name__ == "__main__":
    if sys.argv[1:] == ["check"]:
        sys.exit(check())
    if len(sys.argv) != 5 or sys.argv[1] != "run" or sys.argv[2] not in KINDS or not sys.argv[3].isdigit():
        print(__doc__, file=sys.stderr)
        sys.exit(2)
    sys.exit(session(sys.argv[2], int(sys.argv[3]), sys.argv[4]))

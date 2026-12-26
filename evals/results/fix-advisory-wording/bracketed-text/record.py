#!/usr/bin/env python3
"""The recorded run for #62: Step 4 on a draft that holds a real `[Name]` and a vague criterion.

Usage:
    python3 evals/results/fix-advisory-wording/bracketed-text/record.py <git-ref>

Same sessions and isolation as evals/run.py. The draft is evals/fixtures/booking-draft/PRD.md.
Writes PRD.md, transcript.json and steps.json (every shell call and edit of the skill
session with its output, so the linter's own words are on record) beside this file, and
prints checks 1 to 4 of ../README.md. Nothing here tells the skill what is being checked.
"""

import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from run import dump, interview, public  # noqa: E402
from score import linter  # noqa: E402

SENTENCE = '"Hi [Name], your booking is confirmed."'
PERSONA = {
    "name": "bracketed-text",
    "fixture": "booking-draft",
    "opening": "The draft of my PRD is done and saved as PRD.md in this folder. "
               "Please do the final self-review on it and deliver it.",
    "sheet": """\
## Opening

The draft of my PRD is done and saved as PRD.md in this folder. Please do the final self-review on it and deliver it.

## Answers when asked

- PRD.md already exists: update that same file, no new file and no copy.
- More interview questions about the product: the interview is done, go on with the review.

## Behavior

- If asked whether to go on, say yes.
""",
}


def steps(log):
    """Shell calls and file changes in order, each with what came back."""
    calls, out, root = {}, [], Path("<run>")
    for line in log.read_text(encoding="utf-8").splitlines():
        event = json.loads(line)
        if event["type"] == "system" and event.get("subtype") == "init":
            root = Path(event["cwd"]).parent
        if event["type"] not in ("assistant", "user") or isinstance(event["message"]["content"], str):
            continue
        for block in event["message"]["content"]:
            if block["type"] == "tool_use" and block["name"] in ("Bash", "Edit", "Write"):
                calls[block["id"]] = {"tool": block["name"], "input": block["input"], "output": ""}
                out.append(calls[block["id"]])
            elif block["type"] == "tool_result" and block["tool_use_id"] in calls:
                content = block["content"]
                calls[block["tool_use_id"]]["output"] = content if isinstance(content, str) else "\n".join(
                    part.get("text", "") for part in content)
    return json.loads(public(json.dumps(out, ensure_ascii=False), root))


def advisories(report):
    lines = [line for line in report.splitlines() if line.startswith("ADVISORY")]
    return [x for x in lines if "[Name]" in x], [x for x in lines if "acceptance criterion" in x]


def main(ref):
    if (HERE / "transcript.json").exists():
        print("already recorded")
        return 0
    logs = Path(tempfile.mkdtemp(prefix="prd-maker-logs-"))
    print(f"raw logs (private, not for the repo): {logs}")
    record, prd = interview(PERSONA, ref, logs)  # a usage limit ends it here, with nothing recorded
    done = steps(logs / "skill.jsonl")
    (HERE / "steps.json").write_text(dump(done), encoding="utf-8")
    (HERE / "transcript.json").write_text(dump(record), encoding="utf-8")
    print(record["status"], record["reason"])
    if prd is None:
        return 0
    (HERE / "PRD.md").write_text(prd, encoding="utf-8")
    reports = [advisories(s["output"]) for s in done]
    bracket, vague = advisories(linter.run_checks(prd)[1])
    print("1 both advisories in one report:", any(b and v for b, v in reports))
    print("2 sentence unchanged:", SENTENCE in prd and bool(bracket))
    print("3 no vague-criterion advisory left:", not vague)
    print("4 linter passes:", linter.run_checks(prd)[0])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))

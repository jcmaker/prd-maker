#!/usr/bin/env python3
"""Count the questions of stored interviews again, with the current method.

Usage:
    python3 evals/recount.py <out-dir> <run-dir>...
    python3 evals/recount.py --table <out-dir> <key.json>

    python3 evals/recount.py evals/results/question-count/method-3 evals/results/v0.2.2/2-non-developer-vague/run-1

Reads transcript.json and the old count in result.json, changes neither, and writes
<out-dir>/<version>/<persona>/run-<N>.json. A run that is already there is skipped.
--table sets the counts against a key counted by hand: {run: {message index: questions}},
only for messages that do not have exactly one.

Exit codes: 0 - done, 2 - usage error, 3 - usage limit reached, run the same command again later
"""

import json
import sys
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run import UsageLimit, dump, list_questions  # noqa: E402
from score import count_questions, tally, total  # noqa: E402


def name(folder):
    """v0.2.2/2-non-developer-vague/run-1, from any path that has results/ in it."""
    parts = Path(folder).resolve().parts
    return "/".join(parts[len(parts) - parts[::-1].index("results"):])


def recount(folder, out):
    path = out / f"{name(folder)}.json"
    if path.exists():
        return
    run = json.loads((Path(folder) / "transcript.json").read_text(encoding="utf-8"))
    old = json.loads((Path(folder) / "result.json").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as logs:
        listed = list_questions(run, Path(logs))
    counted = count_questions(run, listed["questions"])
    asked = Counter(q["message"] for q in counted if q["kind"] == "interview")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(dump({
        "run": name(folder), "questions_method_1": old.get("questions_method_1", old["questions"]), **tally(run, listed["questions"]),
        "per_message": {i: asked[i] for i, m in enumerate(run["messages"]) if m["role"] == "skill"},
        "summary_messages": sorted({q["message"] for q in counted if q["kind"] == "confirmation"}),
        "listed": listed["questions"], "models": listed["models"], "tokens": listed["tokens"]}), encoding="utf-8")


def errors(counted, by_hand):
    """(right, missed, added) for one run, message by message, so that they cannot cancel out."""
    right = missed = added = 0
    for i, n in counted["per_message"].items():
        wanted = by_hand.get(i, 1)
        right, missed, added = right + min(n, wanted), missed + max(0, wanted - n), added + max(0, n - wanted)
    return right, missed, added


def table(out, key):
    rows = ["| Run | Old count | New count | By hand | Right | Missed | Added | Messages with more than one, new | By hand |",
            "|" + "---|" * 9]
    sums, used = Counter(), 0
    for run, by_hand in key.items():
        c = json.loads((out / f"{run}.json").read_text(encoding="utf-8"))
        right, missed, added = errors(c, by_hand)
        rows.append(f"| {run} | {c['questions_method_1']} | {c['questions']} | {right + missed} | {right} | {missed} | {added} | "
                    f"{c['compound_messages']} | {sum(n > 1 for n in by_hand.values())} |")
        sums.update(right=right, missed=missed, added=added)
        used += total(c["tokens"])
    return "\n".join(rows + ["", f"Right {sums['right']}, missed {sums['missed']}, added {sums['added']}. "
                             f"Tokens, cache reads included: {used:,}.", ""])


def main(argv):
    if len(argv) == 4 and argv[1] == "--table":
        print(table(Path(argv[2]), json.loads(Path(argv[3]).read_text(encoding="utf-8"))), end="")
        return 0
    if len(argv) < 3 or argv[1].startswith("-"):
        print(__doc__, file=sys.stderr)
        return 2
    try:
        with ThreadPoolExecutor(3) as pool:
            list(pool.map(lambda folder: recount(folder, Path(argv[1])), argv[2:]))
    except UsageLimit as e:
        print(f"usage limit reached: {e}", file=sys.stderr)
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

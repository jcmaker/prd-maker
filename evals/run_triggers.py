#!/usr/bin/env python3
"""Measure how often the skill's description triggers, with skill-creator's own loop.

Usage:
    python3 evals/run_triggers.py <skill-creator-dir> <git-ref> [--out FILE]

<skill-creator-dir> is the folder holding skill-creator's SKILL.md and scripts/.
Runs its scripts/run_loop.py for one iteration, which measures the description
and never rewrites it: 60/40 split (seed 42, the loop's default), three runs per
query. Writes the loop's JSON plus how it was run to
evals/results/<git-ref>/triggers.json.

Exit codes: 0 - measured, 1 - a session broke off (error, usage limit, time
limit), so nothing was written: the loop would have counted it as "not triggered"
"""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run import MODEL, extract  # noqa: E402
from score import EVALS  # noqa: E402

# The loop calls plain `claude`, which would load the user's plugins, including an
# installed prd-maker that competes with the copy under test. This stands in front
# of it on PATH. It keeps a log because the loop kills each session early.
SHIM = """\
#!/bin/sh
{claude} "$@" --setting-sources project --strict-mcp-config --no-session-persistence \\
    --no-chrome --include-hook-events </dev/null | tee "{logs}/$$.jsonl"
"""


def read_logs(logs, expected):
    """Models, tokens, isolation and errors as the sessions themselves reported them."""
    models, usage, plugins, servers, hooks, sessions, errors = set(), {}, set(), 0, 0, 0, []
    paths = sorted(logs.glob("*.jsonl"))
    for path in paths:
        # The loop has its answer at the first tool call, at the end of a message, or
        # at a clean result. A session that never got that far did not decline the skill.
        outcome = "ended before it answered"
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue  # cut off when the loop killed the session
            hooks += str(event.get("subtype")).startswith("hook_")
            if event.get("subtype") == "init":
                sessions += 1
                plugins |= {p["name"] for p in event["plugins"] if p["path"] != "builtin"}
                servers += len(event["mcp_servers"])
            inner = event.get("event", {})
            if outcome is not None:
                if event.get("type") == "result" and event.get("is_error"):
                    outcome = str(event.get("result") or event.get("errors") or event.get("subtype"))
                elif (event.get("type") == "result" or inner.get("type") == "message_stop"
                      or inner.get("content_block", {}).get("type") == "tool_use"):
                    outcome = None
            if inner.get("type") == "message_start":
                current = inner["message"]["id"]
                models.add(inner["message"]["model"])
                usage[current] = inner["message"]["usage"]
            elif inner.get("type") == "message_delta":
                usage[current] = usage[current] | {k: v for k, v in inner["usage"].items() if v}
        if outcome is not None:
            errors.append(outcome)
    errors += ["never started"] * (expected - len(paths))
    return {
        "sessions": sessions, "errors": errors, "models": sorted(models),
        "tokens": {name: sum(u.get(key) or 0 for u in usage.values())
                   for name, key in (("input", "input_tokens"), ("output", "output_tokens"),
                                     ("cache_write", "cache_creation_input_tokens"),
                                     ("cache_read", "cache_read_input_tokens"))},
        "isolation": {"no_plugins": not plugins, "no_mcp_servers": not servers, "no_hooks": not hooks},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("skill_creator", type=Path)
    parser.add_argument("ref")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--eval-set", type=Path, default=EVALS / "triggers.json")
    args = parser.parse_args()
    out = args.out or EVALS / "results" / args.ref.replace("/", "-") / "triggers.json"
    loop = args.skill_creator.resolve() / "scripts"

    root = Path(tempfile.mkdtemp(prefix="t-"))
    project, shim, logs = root / "project", root / "bin", root / "logs"
    for folder in (project / ".claude", shim, logs):
        folder.mkdir(parents=True)
    extract(args.ref, root / "plugin")
    (shim / "claude").write_text(SHIM.format(claude=shutil.which("claude"), logs=logs))
    (shim / "claude").chmod(0o755)
    env = {k: os.environ[k] for k in ("HOME", "USER", "LOGNAME", "TMPDIR", "LANG", "SHELL") if k in os.environ}
    env |= {"PATH": f"{shim}:{os.environ['PATH']}", "PYTHONPATH": str(loop.parent), "PYTHONUTF8": "1",
            "PYTHONDONTWRITEBYTECODE": "1", "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1"}
    options = {
        "--model": MODEL, "--max-iterations": "1", "--holdout": "0.4", "--runs-per-query": "3",
        # One worker: parallel ones each add a copy of the skill to the same project,
        # and a session that picks another worker's copy is counted as a miss.
        "--num-workers": "1",
        # The default 30 s can cut off a session that is still thinking.
        "--timeout": "120",
        "--report": "none",
    }
    result = subprocess.run(
        [sys.executable, "-m", "scripts.run_loop", "--eval-set", str(args.eval_set.resolve()),
         "--skill-path", str(root / "plugin/skills/prd-maker"), "--verbose",
         *(word for pair in options.items() for word in pair)],
        cwd=project, env=env, stdout=subprocess.PIPE, text=True, encoding="utf-8", check=True)
    runs = len(json.loads(args.eval_set.read_text(encoding="utf-8"))) * int(options["--runs-per-query"])
    seen = read_logs(logs, runs)
    if seen["errors"]:
        print(f"not measured: {len(seen['errors'])} of {runs} sessions broke off, nothing written; raw logs: {logs}",
              *sorted(set(seen["errors"])), sep="\n- ", file=sys.stderr)
        return 1
    measured = {
        "skill_ref": args.ref,
        "loop": {
            "options": options, "split_seed": 42,
            "sha256": {n: hashlib.sha256((loop / n).read_bytes()).hexdigest() for n in ("run_loop.py", "run_eval.py")},
        },
        **seen, "output": json.loads(result.stdout),
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(measured, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{out} written; raw logs (private, not for the repo): {logs}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

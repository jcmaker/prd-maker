#!/usr/bin/env python3
"""Lint the example PRDs in docs/examples/ with validate_prd.py.

CI and scripts/check-all.sh both call this script, so they check the same
files the same way. A missing or empty docs/examples/ fails: the examples are
expected to exist.

Usage: python3 .github/scripts/check_examples.py
Exit 0 if every example passes, 1 otherwise.
"""

import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
EXAMPLES = ROOT / "docs" / "examples"
LINTER = ROOT / "skills" / "prd-maker" / "scripts" / "validate_prd.py"


def check(folder):
    """Lint every .md file in folder and print the reports. Returns a list of errors."""
    files = sorted(folder.glob("*.md"))
    if not files:
        return ["no .md files in docs/examples/ - the example PRDs are expected to exist"]

    errors = []
    for path in files:
        print(f"--- docs/examples/{path.name}", flush=True)
        if subprocess.run([sys.executable, str(LINTER), str(path)]).returncode != 0:
            errors.append(f"docs/examples/{path.name} does not pass the linter")
    return errors


def main():
    print("== example PRD checks ==")
    errors = check(EXAMPLES)
    if errors:
        for e in errors:
            print(f"FAIL - {e}")
        print("\nExample PRD checks failed.")
        return 1
    print("PASS - every example PRD passes the linter.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/bin/sh
export PYTHONIOENCODING=utf-8
set -e
cd "$(dirname "$0")/.."

python3 skills/prd-maker/scripts/test_validate_prd.py
python3 skills/prd-maker/scripts/test_prd_to_html.py
python3 evals/test_score.py
python3 .github/scripts/test_check_examples.py
python3 .github/scripts/check_examples.py
python3 .github/scripts/test_check_skill_structure.py
python3 .github/scripts/check_skill_structure.py
python3 .github/scripts/test_check_hidden_chars.py
python3 .github/scripts/check_hidden_chars.py
python3 .github/scripts/test_check_manifests.py
python3 .github/scripts/check_manifests.py
python3 .github/scripts/test_check_readme_sync.py
python3 .github/scripts/check_readme_sync.py

if command -v ruff >/dev/null 2>&1; then
    ruff check .
else
    echo "ruff not installed - skipping (CI will run it)"
fi

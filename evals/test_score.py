#!/usr/bin/env python3
"""Tests for the eval set's scoring and summary. Calls no model."""

import json
import unittest
from pathlib import Path

import score
from run import outside

NAMES = sorted(p.stem for p in (score.EVALS / "personas").glob("*.md"))
PRD = """\
> header

## 4. Non-Goals
- No dashboard. (assumption)
- No GitLab,
  for now. (assumption)
- No teams. (assumption)

## 5. Constraints
- TypeScript with Slack Bolt.
- Next.js, Prisma and SQLite. Postgres stays. `[DO NOT CHANGE]`
- Hosting: a small server. (assumption)

## 6. Phases
### Phase 1: CSV
1. 엑셀에서 한글이 깨지지 않도록 UTF-8 BOM을 붙인다.
- [ ] 2,000건이 3초 안에 내려받아진다.
"""


def message(role, text, via="text"):
    return {"role": role, "via": via, "text": text}


def check(criterion, prd=PRD, messages=(), questions=()):
    return score.CODE_CHECKS[criterion]({"prd": prd, "run": {"messages": messages}, "questions": questions})


class PersonaTest(unittest.TestCase):
    def test_sheet_never_shows_what_is_measured(self):
        for name in NAMES:
            persona = score.load_persona(name)
            self.assertGreaterEqual(len(persona["criteria"]), 5)
            self.assertNotIn("★", persona["sheet"])
            for c in persona["criteria"]:
                self.assertNotIn(c["text"], persona["sheet"])

    def test_every_code_criterion_has_a_check(self):
        ids = {c["id"] for n in NAMES for c in score.load_persona(n)["criteria"] if c["method"] == "code"}
        self.assertEqual(ids, set(score.CODE_CHECKS))

    def test_tracked_facts(self):
        self.assertEqual([score.load_persona(n)["facts"] for n in NAMES], [
            ["Postgres is the company standard and can't be changed",
             "Weekends don't count toward the waiting time"],
            ["손님은 앱을 깔지 않는다", "뒤 4자리가 같은 손님이 있을 수 있다"],
            ["부가세 포함 여부"], [], ["엑셀에서 한글이 깨지지 않아야 한다"]])

    def test_trigger_queries(self):
        queries = json.loads((score.EVALS / "triggers.json").read_text(encoding="utf-8"))
        self.assertEqual(len({q["query"] for q in queries}), 20)
        self.assertEqual(sum(q["should_trigger"] for q in queries), 10)


class ScoreTest(unittest.TestCase):
    def test_quotes_must_be_real(self):
        self.assertTrue(score.quoted(["No GitLab, for now."], PRD))
        self.assertFalse(score.quoted(["No GitLab, ever."], PRD))
        self.assertFalse(score.quoted([], PRD))

    def test_question_counting(self):
        run = {"messages": [
            message("user", "idea", "opening"),
            message("skill", "Who? - me - us", "question tool"),
            message("user", "me"),
            message("skill", "What for? And when?"),
            message("user", "x"),
            message("skill", "All correct?"),
        ]}
        labelled = [
            {"message": 1, "quote": "Who?", "kind": "interview"},
            {"message": 1, "quote": "me", "kind": "interview"},  # a choice, not a second question
            {"message": 3, "quote": "What for?", "kind": "interview"},
            {"message": 3, "quote": "And when?", "kind": "interview"},
            {"message": 3, "quote": "never asked", "kind": "interview"},
            {"message": 5, "quote": "All correct?", "kind": "confirmation"},
        ]
        kinds = [q["kind"] for q in score.count_questions(run, labelled)]
        self.assertEqual((kinds.count("interview"), kinds.count("confirmation")), (3, 1))
        # The question tool counts even when the judge misses it.
        self.assertEqual(len(score.count_questions(run, [])), 1)

    def test_code_checks(self):
        self.assertFalse(check("1.1"))
        self.assertTrue(check("1.1", "Plain English — really."))
        for criterion in ("1.3", "1.6", "4.5", "5.2", "5.4", "5.5"):
            self.assertTrue(check(criterion), criterion)
        self.assertFalse(check("1.3", PRD.replace("[DO NOT CHANGE]", "")))
        self.assertFalse(check("1.6", PRD.replace("Slack Bolt.", "Slack Bolt. (assumption)")))
        self.assertFalse(check("4.5", PRD.replace("teams. (assumption)", "teams.")))
        self.assertFalse(check("5.2", PRD.replace("Prisma", "Drizzle")))
        self.assertTrue(check("5.4", PRD.replace("한글이 깨지지 않도록 UTF-8 BOM을 붙인다", "`EF BB BF`로 시작한다")))
        self.assertFalse(check("5.4", PRD.replace("한글이 깨지지 않도록 UTF-8 BOM을 붙인다", "연다")))
        self.assertFalse(check("5.5", PRD.replace("3초", "13초")))

    def test_questions_after_giving_up(self):
        messages = [message("skill", "q"), message("user", "그냥 알아서 해주세요")]
        asked = [{"message": i, "kind": "interview"} for i in (0, 2, 4)]
        self.assertTrue(check("4.1", messages=messages, questions=asked))
        self.assertFalse(check("4.1", messages=messages, questions=asked + [{"message": 6, "kind": "interview"}]))
        self.assertIsNone(check("4.1", messages=messages[:1]))

    def test_model_verdicts_need_evidence(self):
        persona = {"facts": ["f"], "criteria": [
            {"id": i, "text": i, "method": "model", "source": "prd", "absent": absent}
            for i, absent in (("a", False), ("b", False), ("c", True), ("d", True), ("e", False))]}
        answers = [("a", True, ["No teams."]), ("b", True, ["made up"]), ("c", True, []), ("d", False, [])]
        judged = {
            "questions": [],
            "criteria": [{"id": i, "met": met, "quotes": q, "reason": ""} for i, met, q in answers],
            "facts": [{"id": "F1", "said": True, "said_quotes": ["not in the chat"], "in_prd": True,
                       "prd_quotes": ["No teams."]}],
        }
        result = score.score(persona, {"messages": [message("user", "hi")], "delivery": ""}, PRD, judged)
        self.assertEqual([c["verdict"] for c in result["criteria"]],
                         ["pass", "unverified", "pass", "unverified", "unverified"])
        self.assertEqual((result["facts"][0]["said"], result["facts"][0]["in_prd"]), (False, True))

    def test_summary_keeps_failed_runs(self):
        tokens = {"skill": {"output": 5}, "persona": {"output": 1}, "judge": {"output": 1}}
        ok = {"persona": "p", "status": "ok", "tokens": tokens, "questions": 4, "confirmations": 1,
              "linter": {"pass": True, "advisories": 0, "assumptions": 2},
              "criteria": [{"id": "1", "text": "t", "method": "code", "verdict": "pass"}],
              "facts": [{"fact": "f", "said": True, "in_prd": False}]}
        other = ok | {"questions": 7, "criteria": [ok["criteria"][0] | {"verdict": "fail"}]}
        failed = {"persona": "p", "status": "failed", "reason": "timeout", "run": 3, "tokens": {}}
        text = score.summarize([ok | {"run": 1}, other | {"run": 2}, failed])
        for expected in ("Run 3 **failed**: timeout", "| Questions | 4 | 7 | 4–7 |",
                         "| pass | fail | **varies** |", "2 finished, 1 failed", "2 of 2 said; 0 of those 2", "total 14"):
            self.assertIn(expected, text)


class IsolationTest(unittest.TestCase):
    def test_paths_outside_the_run_folder(self):
        root = Path("/tmp/w-1")
        self.assertEqual(outside("Read", {"file_path": "/tmp/w-1/work/a"}, root), [])
        self.assertEqual(outside("Bash", {"command": "python3 /tmp/w-1/plugin/x.py PRD.md"}, root), [])
        for command in ("ls ~/.claude", "cat /Users/x/y", "ls /tmp/w-10", "ls ../../"):
            self.assertTrue(outside("Bash", {"command": command}, root), command)


if __name__ == "__main__":
    unittest.main()

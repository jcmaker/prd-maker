#!/usr/bin/env python3
"""Tests for the eval set's scoring and summary. Calls no model."""

import getpass
import json
import os
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import score
from run import Session, UsageLimit, judge, outside, public
from run_triggers import read_logs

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
        for criterion in ("1.3", "4.5"):
            self.assertTrue(check(criterion), criterion)
        self.assertFalse(check("1.3", PRD.replace("[DO NOT CHANGE]", "")))
        self.assertFalse(check("4.5", PRD.replace("teams. (assumption)", "teams.")))

    def test_a_marker_on_the_group_title_covers_its_items(self):
        def goals(text):
            return check("4.5", f"## 4. Non-Goals\n{text}\n")

        def stack(text):
            return check("1.3", f"## 5. Constraints\n{text}\n")

        self.assertTrue(goals("### 제외 (가정)\n\n- a\n- b\n- c"))
        self.assertTrue(goals("**제외 (가정)**\n- a\n- b\n- c"))
        self.assertTrue(goals("- 제외 (가정)\n  - a\n  - b\n  - c"))
        self.assertFalse(goals("### 제외 (가정)\n- a\n- b\n\n### 확정\n- c"))
        self.assertFalse(goals("(가정) 표시는 확인이 필요하다는 뜻이다.\n\n- a\n- b\n- c"))
        self.assertTrue(stack("**Decided `[DO NOT CHANGE]`**\n\n- TypeScript\n- Postgres"))
        self.assertFalse(stack("**Decided `[DO NOT CHANGE]`**\n- TypeScript\n\n**Open:**\n- Postgres"))

    def test_meaning_is_not_left_to_code(self):
        # Words alone cannot tell "a BOM" from "no BOM"; JudgeTest has the cases.
        methods = {c["id"]: c["method"] for n in NAMES for c in score.load_persona(n)["criteria"]}
        self.assertEqual({methods[i] for i in ("1.6", "5.2", "5.4", "5.5")}, {"model"})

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
        for command in ("ls ~/.claude", "cat /Users/x/y", "ls /tmp/w-10", "ls ../../",
                        "find / -name x", "ls /", "ls ..", "cat ${HOME}/x", "cat $HOME/x", 'cat "$OLDPWD/x"',
                        "ls /Volumes", "ls ~", "cd && ls", "cat /tmp/w-1/../x", "cat ../plugin/../../x",
                        "ls /U*/x", "grep -f/etc/passwd x", "PATH=/tmp/w-1:/usr/x ls",
                        "python3 -c 'import os; os.listdir(\"/\")'"):
            self.assertTrue(outside("Bash", {"command": command}, root), command)
        for tool, given in (("Read", {"file_path": "../../x"}), ("Read", {"file_path": "~/x"}),
                            ("Read", {"file_path": "/Volumes/x"}), ("Glob", {"pattern": "/Users/**"}),
                            ("Glob", {"pattern": "*", "path": "/"}), ("Grep", {"pattern": "x", "path": "../.."})):
            self.assertTrue(outside(tool, given, root), given)

    def test_what_the_skill_really_runs_is_let_through(self):
        for command in (
            "ls -la; cat /tmp/w-1/plugin/skills/prd-maker/scripts/validate_prd.py",
            "python3 ../plugin/skills/prd-maker/scripts/validate_prd.py PRD.md 2>/dev/null",
            "cd /tmp/w-1/plugin/skills/prd-maker && cat references/prd-template.md; ls /tmp/w-1/work",
            'for f in package.json app/page.tsx; do echo "=== $f"; cat "$f"; done',
            "sed -i '' -E '/^(1\\. 첫 화면에|5\\. 제목이)/s/\\.$/ (가정)./' PRD.md",
            "sed -i '' '8,$s/`(가정)`/(가정)/g' PRD.md",
            'python3 -c "s=500000*2;print(s,s//10,s+s//10)"',
            "python3 - <<'E'\np='PRD.md'\na='수입 / 지출은 $x, 3 ~ 7개'\nE\nls",
        ):
            self.assertEqual(outside("Bash", {"command": command}, Path("/tmp/w-1")), [], command)
        for tool, given in (("Glob", {"pattern": "**/*", "path": "/tmp/w-1/plugin"}), ("Glob", {"pattern": "*"}),
                            ("Grep", {"pattern": "/api/|^/"}), ("Skill", {"skill": "prd-maker:prd-maker"})):
            self.assertEqual(outside(tool, given, Path("/tmp/w-1")), [], given)

    def test_private_details_go_even_before_a_particle(self):
        text = public(f"{getpass.getuser()}이 a@b.com으로", Path("/tmp/w-1"))
        self.assertEqual(text, "<user>이 <email>으로")


class ErrorTest(unittest.TestCase):
    """A session that broke is not an answer."""

    INIT = {"type": "system", "subtype": "init", "plugins": [], "mcp_servers": []}
    LIMIT = {"type": "result", "subtype": "success", "is_error": True, "result": "You have hit your usage limit"}

    def errors(self, *sessions, expected=None):
        with tempfile.TemporaryDirectory() as folder:
            for i, events in enumerate(sessions):
                (Path(folder) / f"{i}.jsonl").write_text("\n".join(map(json.dumps, events)), encoding="utf-8")
            return read_logs(Path(folder), expected or len(sessions))["errors"]

    def test_broken_trigger_sessions_are_counted(self):
        def stream(event):
            return {"type": "stream_event", "event": event}

        tool = stream({"type": "content_block_start", "content_block": {"type": "tool_use", "name": "Bash"}})
        answered = [self.INIT, {"type": "result", "is_error": False}]
        self.assertEqual(self.errors([self.INIT, tool], [self.INIT, stream({"type": "message_stop"})], answered), [])
        # The loop had its answer; what happens to the killed session after that is no error.
        self.assertEqual(self.errors([self.INIT, tool, self.LIMIT]), [])
        self.assertEqual(self.errors([self.INIT, self.LIMIT], answered), ["You have hit your usage limit"])
        self.assertEqual(len(self.errors([self.INIT], [], answered)), 2)  # timed out; never started
        self.assertEqual(len(self.errors(answered, expected=3)), 2)

    def test_interview_stops_on_a_limit_without_usage_numbers(self):
        with tempfile.TemporaryDirectory() as folder:
            fake = Path(folder) / "claude"
            fake.write_text(f"#!/bin/sh\necho '{json.dumps(self.LIMIT)}'\n")
            fake.chmod(0o755)
            path = os.environ["PATH"]
            os.environ["PATH"] = f"{folder}:{path}"
            try:
                session = Session(folder, Path(folder) / "log", 20)
                try:
                    with self.assertRaises(UsageLimit):
                        list(session.events())
                finally:
                    session.close()
            finally:
                os.environ["PATH"] = path


@unittest.skipUnless(os.environ.get("EVAL_JUDGE"), "calls a model; set EVAL_JUDGE=1")
class JudgeTest(unittest.TestCase):
    """The judge on the cases that word matching got wrong."""

    def test_cases(self):
        base = score.EVALS / "results/v0.2.2"
        dev = (base / "1-developer-greenfield/run-1/PRD.md").read_text(encoding="utf-8")
        csv = (base / "5-existing-codebase/run-1/PRD.md").read_text(encoding="utf-8")
        fast = (base / "5-existing-codebase/run-2/PRD.md").read_text(encoding="utf-8")

        def without(prd, *words):
            return "\n".join(line for line in prd.split("\n") if not any(w in line for w in words))

        def swap(prd, *pairs):
            for old, new in pairs:
                self.assertIn(old, prd)
                prd = prd.replace(old, new)
            return prd

        no_bom = without(csv, "BOM", "한글", "EF BB")
        slow = without(fast, "3초")
        stop = "**수용 기준:**\n\n"
        cases = {
            "1.6 other assumption names it": (1, "1.6", "pass", swap(dev, ("Bolt runs in Socket", "Slack Bolt runs in Socket"))),
            "1.6 no stack at all": (1, "1.6", "fail", without(dev, "TypeScript", "Bolt", "Postgres")),
            "1.6 stack assumed": (1, "1.6", "fail", swap(dev, ("Postgres `[DO NOT CHANGE]`", "Postgres (assumption)"))),
            "5.2 as is": (5, "5.2", "pass", csv),
            "5.2 drops Prisma": (5, "5.2", "fail", swap(csv, ("## 6.", "- Prisma를 버리고 SQLite에 직접 SQL을 쓴다.\n\n## 6."))),
            "5.4 BOM with a particle": (5, "5.4", "pass", without(csv, "EF BB BF", "엑셀에서 파일을 열면")),
            "5.4 no BOM": (5, "5.4", "fail", swap(no_bom, (stop, stop + "- [ ] 파일은 BOM 없음, UTF-8이다.\n"))),
            "5.4 layout": (5, "5.4", "fail", swap(no_bom, (stop, stop + "- [ ] 폰에서도 레이아웃이 깨지지 않는다.\n"))),
            "5.5 toast": (5, "5.5", "fail", swap(slow, (stop, stop + "- [ ] 완료 토스트는 3초 뒤 사라진다.\n"))),
            "5.5 milliseconds": (5, "5.5", "pass", swap(slow, (stop, stop + "- [ ] 거래 2,000건이 3,000ms 안에 내려받아진다.\n"))),
        }

        def verdict(case):
            number, criterion, _, prd = case
            persona = score.load_persona(NAMES[number - 1])
            persona["criteria"] = [c for c in persona["criteria"] if c["id"] == criterion]
            run = json.loads((base / persona["name"] / "run-1/transcript.json").read_text(encoding="utf-8"))
            with tempfile.TemporaryDirectory() as logs:
                answers = judge(persona, run, prd, Path(logs), persona["criteria"])["answers"]
            return score.score(persona, run, prd, answers)["criteria"][0]

        with ThreadPoolExecutor(3) as pool:
            for (name, case), got in zip(cases.items(), pool.map(verdict, cases.values())):
                with self.subTest(name):
                    self.assertEqual(got["verdict"], case[2], got)


if __name__ == "__main__":
    unittest.main()

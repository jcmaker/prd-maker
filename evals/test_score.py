#!/usr/bin/env python3
"""Tests for the eval set's scoring and summary. Calls no model."""

import getpass
import json
import os
import subprocess
import sys
import tarfile
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path
from unittest import mock

import decisions
import narrow  # noqa: E402
import marks
import sentences
import score
import run
from run import MODEL, QUESTION_KINDS, Session, UsageLimit, interview, isolation, judge, list_questions, outside, public
from run_triggers import read_logs
import recount
from recount import errors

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
        kinds = [q["kind"] for q in score.count_questions(run, labelled, method=1)]
        self.assertEqual((kinds.count("interview"), kinds.count("confirmation")), (3, 1))
        # The question tool counts even when nothing was found in it.
        for method in (1, 2):
            self.assertEqual(len(score.count_questions(run, [], method)), 1)

    def test_every_separate_request_counts(self):
        run = {"messages": [
            message("skill", "Who? Also tell me when.", "question tool"),
            message("skill", "Where? If abroad, which country? By number, please."),
            message("skill", "Paid? If so, how much?"),
            message("skill", "Shall I write it?"),
        ]}
        listed = [{"message": i, "quote": quote, "kind": kind} for i, quote, kind in (
            (0, "Who?", "question"), (0, "Also tell me when.", "question"), (0, "never asked", "question"),
            (1, "Where?", "question"), (1, "If abroad, which country?", "condition not met"),
            (1, "By number, please.", "same answer"), (2, "Paid?", "question"), (2, "If so, how much?", "condition met"),
            (3, "Shall I write it?", "confirmation"), (3, "write it?", "confirmation"))]
        self.assertEqual({k["kind"] for k in listed}, set(QUESTION_KINDS))
        self.assertEqual(score.tally(run, listed), {
            "question_method": 3, "questions": 5, "compound_messages": 2, "asked_by_tool": 1, "asked_in_text": 2,
            "confirmations": 1})

    def test_the_old_count_stays_the_old_count(self):
        run = {"messages": [message("skill", "Who? Also tell me when.", "question tool")], "delivery": ""}
        def listed(kind):
            return [{"message": 0, "quote": q, "kind": kind} for q in ("Who?", "Also tell me when.")]
        judged = {"questions": listed("interview"), "criteria": [], "facts": []}
        got = score.score({"criteria": [], "facts": []}, run, PRD, judged, listed("question"))
        self.assertEqual((got["questions"], got["questions_method_1"]), (2, 1))

    def test_recounting_a_new_result_keeps_its_old_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "results/v/p/run-1"
            folder.mkdir(parents=True)
            (folder / "transcript.json").write_text(json.dumps({"messages": [message("skill", "Who?")]}), encoding="utf-8")
            listed = {"questions": [], "models": [], "tokens": {}}
            for i, (old, wanted) in enumerate((({"questions": 9, "questions_method_1": 8}, 8), ({"questions": 7}, 7))):
                (folder / "result.json").write_text(json.dumps(old), encoding="utf-8")
                with mock.patch.object(recount, "list_questions", return_value=listed):
                    recount.recount(folder, Path(tmp) / str(i))
                got = json.loads((Path(tmp) / str(i) / "v/p/run-1.json").read_text(encoding="utf-8"))
                self.assertEqual(got["questions_method_1"], wanted)

    def test_a_result_counts_the_saved_list_of_questions(self):
        name = "2-non-developer-vague/run-2"
        stored = score.EVALS / "fixtures/v0.2.2" / name
        listed = json.loads((stored / "listed.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / name
            out.mkdir(parents=True)
            for file in ("PRD.md", "transcript.json"):
                (out / file).write_bytes((stored / file).read_bytes())
            (out / "questions.json").write_text(json.dumps(
                {"question_method": 2, "questions": listed["listed"], "tokens": listed["tokens"]}), encoding="utf-8")
            judged = json.loads((stored / "judgement.json").read_text(encoding="utf-8"))
            with mock.patch.object(run, "judgement", return_value=judged), mock.patch("builtins.print"), \
                    mock.patch.object(sys, "argv", ["run.py", "2-non-developer-vague", "v0.2.2", "--run", "2", "--out", tmp]):
                self.assertEqual(run.main(), 0)
            got = json.loads((out / "result.json").read_text(encoding="utf-8"))
        # The judge's own list has 8. The method is the one the list was made with.
        self.assertEqual((got["questions"], got["questions_method_1"], got["question_method"]), (9, 8, 2))

    def test_misses_and_extras_do_not_cancel_out(self):
        self.assertEqual(errors({"per_message": {"1": 2, "3": 1, "5": 0}}, {"3": 2, "5": 0}), (2, 1, 1))

    def test_code_checks(self):
        self.assertFalse(check("1.1"))
        self.assertTrue(check("1.1", "Plain English — really."))
        self.assertTrue(check("1.3"))
        self.assertFalse(check("1.3", PRD.replace("[DO NOT CHANGE]", "")))

    def test_a_marker_on_the_group_title_covers_its_items(self):
        def stack(text):
            return check("1.3", f"## 5. Constraints\n{text}\n")

        self.assertTrue(stack("### Fixed [DO NOT CHANGE]\n\n- Postgres"))
        self.assertTrue(stack("- Fixed [DO NOT CHANGE]\n  - Postgres"))
        self.assertFalse(stack("[DO NOT CHANGE] marks what is settled.\n\n- Postgres"))
        self.assertTrue(stack("**Decided `[DO NOT CHANGE]`**\n\n- TypeScript\n- Postgres"))
        self.assertFalse(stack("**Decided `[DO NOT CHANGE]`**\n- TypeScript\n\n**Open:**\n- Postgres"))

    def test_meaning_is_not_left_to_code(self):
        # Words alone cannot tell "a BOM" from "no BOM"; JudgeTest has the cases.
        methods = {c["id"]: c["method"] for n in NAMES for c in score.load_persona(n)["criteria"]}
        self.assertEqual({methods[i] for i in ("1.6", "4.5", "5.2", "5.4", "5.5")}, {"model"})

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
        result = score.score(persona, {"messages": [message("user", "hi")], "delivery": ""}, PRD, judged, [])
        self.assertEqual([c["verdict"] for c in result["criteria"]],
                         ["pass", "unverified", "pass", "unverified", "unverified"])
        self.assertEqual((result["facts"][0]["said"], result["facts"][0]["in_prd"]), (False, True))

    def test_the_judge_cannot_overrule_a_count(self):
        persona = score.load_persona("4-terse-fatigued")
        persona["criteria"] = [c for c in persona["criteria"] if c["id"] == "4.5"]
        judged = {"questions": [], "facts": [],
                  "criteria": [{"id": "4.5", "met": True, "quotes": ["No teams. (assumption)"], "reason": ""}]}
        talk = {"messages": [message("user", "hi")], "delivery": ""}
        for prd, verdict in ((PRD, "pass"), (PRD.replace("- No dashboard. (assumption)\n", ""), "fail")):
            self.assertEqual(score.score(persona, talk, prd, judged, [])["criteria"][0]["verdict"], verdict)

    def test_compare(self):
        def result(verdicts, persona="p", said=True):
            return {"persona": persona, "status": "ok", "questions": 4,
                    "criteria": [{"id": i, "text": "t.", "verdict": v, "reason": "why", "quotes": ["q"]}
                                 for i, v in verdicts.items()],
                    "facts": [{"said": said, "in_prd": True}]}

        baseline = [result({"1.1": "pass", "1.3": "pass", "1.5": "fail"}), result({"1.1": "pass", "1.3": "pass", "1.5": "pass"})]
        control = [result({"1.1": "fail", "1.3": "fail", "1.5": "fail", "4.1": "n/a"}, said=False),
                   {"persona": "q", "status": "failed", "reason": "timeout"}]
        text = score.compare([("base", baseline), ("bare", control)])
        self.assertIn("| p | base | 2/3, 3/3 | 1/2, 2/2 | 1/1, 1/1 | 1/1, 1/1 | 1/1, 1/1 | 1/1, 1/1 | 4, 4 |", text)
        self.assertIn("| p | bare | 0/4 | 0/3 | 0/1 | 0/1 | 1/1 | 0/1 | 4 |", text)
        self.assertIn("| q | bare (1 failed) |", text)
        self.assertNotIn("4.1**", text)  # never came up, so not a miss
        self.assertIn("**bare, 1.1** (content, fail): t. why\n  - > q", text)
        self.assertIn("**bare, 1.3** (skill convention, fail)", text)
        self.assertNotIn("1.5**", text)  # the baseline misses it too
        # A result that does not name its method was counted with method 1.
        self.assertNotIn("different methods", text)
        for method, warned in ((1, False), (score.QUESTION_METHOD, True)):
            new = [r | {"question_method": method} for r in baseline]
            self.assertEqual("different methods" in score.compare([("base", baseline), ("new", new)]), warned)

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
            with mock.patch.object(Path, "exists", return_value=True):  # Windows has no /etc, /usr or /tmp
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


# Stands in for the CLI: answers as the user, or asks one question and writes a file.
FAKE = """\
import json, os, sys
args = sys.argv[1:]
is_user = "--system-prompt" in args
open({log!r} + ("user" if is_user else "skill"), "w").write(json.dumps(args))
model = args[args.index("--model") + 1]
plugin = [{{"name": "prd-maker", "path": args[args.index("--plugin-dir") + 1]}}] if "--plugin-dir" in args else []
def out(**event): print(json.dumps(event), flush=True)
out(type="system", subtype="init", plugins=plugin, mcp_servers=[], skills=["init"], slash_commands=[])
for turn, line in enumerate(sys.stdin):
    said = json.loads(line)["message"]["content"]
    if not is_user and turn == 0:
        open({log!r} + "first", "w", encoding="utf-8").write(said)
    if not is_user and turn == 1:
        open({name!r}, "w").write("# PRD")
    text = "just me" if is_user else "Who is it for?" if turn == 0 else "Done."
    if not is_user:
        out(type="assistant", message={{"content": [{{"type": "text", "text": text}}]}})
    out(type="result", subtype="success", is_error=False, result=text, modelUsage={{model: dict(
        inputTokens=1, outputTokens=1, cacheCreationInputTokens=0, cacheReadInputTokens=0)}})
"""


@contextmanager
def fake_claude(script):
    """Run this Python script where the runner starts `claude`, so the real one never starts.

    HOME moves out of the way: a session refuses to start when it points into the repository.
    """
    start = subprocess.Popen

    def popen(command, **options):
        if command[0] == "claude":
            command = [sys.executable, str(script), *command[1:]]
            if "SYSTEMROOT" in os.environ:  # Python on Windows needs it
                options["env"]["SYSTEMROOT"] = os.environ["SYSTEMROOT"]
        return start(command, **options)

    with mock.patch.dict(os.environ, HOME=str(script.parent)), mock.patch.object(subprocess, "Popen", popen):
        yield


class ControlTest(unittest.TestCase):
    """Runs without the skill or with another model, against a fake CLI."""

    def interview(self, persona, ref, model, writes="PRD.md"):
        with tempfile.TemporaryDirectory() as folder:
            fake = Path(folder) / "claude"
            fake.write_text(FAKE.format(log=f"{folder}/", name=writes), encoding="utf-8")
            with fake_claude(fake), mock.patch.object(run, "MAX_REPLIES", 3):
                loaded = persona if isinstance(persona, dict) else score.load_persona(persona)
                record, prd = interview(loaded, ref, Path(folder), model)
            args = {who: json.loads((Path(folder) / who).read_text()) for who in ("skill", "user")}
            return record, prd, args, (Path(folder) / "first").read_text(encoding="utf-8")

    def test_no_skill(self):
        record, prd, args, first = self.interview("4-terse-fatigued", None, MODEL)
        self.assertEqual((record["status"], prd), ("ok", "# PRD"))
        self.assertNotIn("--plugin-dir", args["skill"])
        self.assertEqual(first, "독서 기록 앱 이걸 AI 코딩 에이전트가 구현할 수 있는 PRD.md로 만들어 주세요")
        self.assertEqual(record["messages"][0]["text"], first)
        self.assertEqual((record["skill_ref"], record["skill_commit"]), (None, None))
        self.assertTrue(record["isolation"]["no_plugin"] and record["isolation"]["no_prd_maker"])
        first = self.interview("1-developer-greenfield", None, MODEL)[3]
        self.assertTrue(first.endswith("Postgres. Turn this into a PRD.md that an AI coding agent can implement."))

    @unittest.skipUnless(hasattr(tarfile, "data_filter"), "run.extract needs a Python with tarfile.data_filter")
    def test_only_the_skill_session_changes_model(self):
        record, _, args, first = self.interview("4-terse-fatigued", "HEAD", "claude-haiku-5-5")
        self.assertEqual(record["models"], {"skill": ["claude-haiku-5-5"], "persona": [MODEL]})
        self.assertIn("--plugin-dir", args["skill"])
        self.assertEqual(first, "/prd-maker:prd-maker 독서 기록 앱")
        self.assertTrue(record["isolation"]["only_plugin"])

    def test_another_file_name_is_recorded(self):
        record, prd, _, _ = self.interview("5-existing-codebase", None, MODEL, "SPEC.md")
        self.assertIsNone(prd)
        self.assertEqual((record["status"], record["reason"]), ("failed", "no PRD after 3 replies"))
        self.assertEqual(record["files_written"], ["SPEC.md"])

    def test_a_given_prd_is_not_a_delivery(self):
        persona = score.load_persona("4-terse-fatigued") | {"fixture": "booking-draft"}
        record, prd, _, _ = self.interview(persona, None, MODEL)
        self.assertEqual((record["status"], prd), ("ok", "# PRD"))
        self.assertEqual([m["role"] for m in record["messages"]], ["user", "skill", "user"])

    @unittest.skipIf(os.name == "nt", "run.isolation compares paths as text with /, so it finds no skill on Windows")
    def test_skill_read_through_the_shell_counts(self):
        def loaded(command):
            call = {"type": "tool_use", "name": "Bash", "input": {"command": command}}
            return isolation([
                {"type": "system", "subtype": "init", "plugins": [], "mcp_servers": []},
                {"type": "assistant", "message": {"content": [call]}}], Path("/tmp/w-1"))["skill_loaded_from_ref"]

        self.assertTrue(loaded("cat ../plugin/skills/prd-maker/SKILL.md"))
        self.assertTrue(loaded("cat '/tmp/w-1/plugin/skills/prd-maker/SKILL.md' | head"))
        self.assertFalse(loaded("cat ../plugin/skills/prd-to-html/SKILL.md"))

    @unittest.skipIf(os.name == "nt", "run.isolation compares paths as text with /, so it finds no skill on Windows")
    def test_a_skill_the_user_called_directly_counts(self):
        """Its text is not in the log, so a file only the skill names stands in for it."""
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            skill = root / "plugin/skills/prd-maker"

            def loaded(*calls, skills=("prd-maker:prd-maker",)):
                blocks = [{"type": "tool_use", "name": name, "input": given} for name, given in calls]
                return isolation([
                    {"type": "system", "subtype": "init", "plugins": [], "mcp_servers": [], "skills": list(skills)},
                    {"type": "assistant", "message": {"content": blocks}}], root)["skill_loaded_from_ref"]

            guide = ("Read", {"file_path": f"{skill}/references/interview-guide.md"})
            elsewhere = ("Read", {"file_path": "/opt/x/skills/prd-maker/references/interview-guide.md"})
            self.assertTrue(loaded(guide))
            self.assertTrue(loaded(("Bash", {"command": f"cat {skill}/references/prd-template.md"})))
            self.assertFalse(loaded())
            self.assertFalse(loaded(elsewhere))
            self.assertFalse(loaded(guide, elsewhere))
            self.assertFalse(loaded(("Read", {"file_path": f"{skill}/SKILL.md"}), elsewhere))
            self.assertFalse(loaded(("Read", {"file_path": f"{root}/work/references/interview-guide.md"})))
            self.assertFalse(loaded(("Read", {"file_path": f"{root}/plugin/skills/prd-to-html/references/x.md"})))
            self.assertFalse(loaded(guide, skills=()))
            # A ref that still has the command loads that instead, so there the old proof is needed.
            (root / "plugin/commands").mkdir(parents=True)
            (root / "plugin/commands/prd-maker.md").touch()
            self.assertFalse(loaded(guide))
            self.assertTrue(loaded(guide, ("Read", {"file_path": f"{skill}/SKILL.md"})))

    @unittest.skipUnless(hasattr(tarfile, "data_filter"), "run.extract needs a Python with tarfile.data_filter")
    def test_refs_with_and_without_commands_unpack(self):
        with tempfile.TemporaryDirectory() as folder:
            repo = Path(folder) / "repo"

            def git(*args):
                return subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True).stdout.strip()

            for name in (".claude-plugin/plugin.json", "skills/prd-maker/SKILL.md", "commands/prd-maker.md", "evals/x"):
                (repo / name).parent.mkdir(parents=True, exist_ok=True)
                (repo / name).write_text("x")
            git("init", "-q")
            git("add", "-A")
            old = git("write-tree")
            git("rm", "-rqf", "commands")
            with mock.patch.object(run, "REPO", repo):
                for ref, expected in ((old, {".claude-plugin", "skills", "commands"}),
                                      (git("write-tree"), {".claude-plugin", "skills"})):
                    run.extract(ref, Path(folder) / ref)
                    self.assertEqual({p.name for p in (Path(folder) / ref).iterdir()}, expected)


class MarksTest(unittest.TestCase):
    """Which items count, and which of them a mark covers."""

    PRD = """\
> `(가정)` in the header.
> docs/adr/

## 1. 개요
문제 설명.
## 4. Non-Goals (가정)
- 알림은 만들지 않는다.
## 5. 제약
- 스택: Next.js. `(가정)`
- 데이터:
  - 이름
  - 번호 (형식은 가정)
**기본값 (가정)**
- 무료 호스팅

그룹 끝.
- ADR은 docs/adr/에 둔다.
- 한국어
## 6. 페이즈
### Phase 1: 기록 (가정)
**목표:** 기록한다.
**요구사항:**
1. 저장한다.
- [ ] 저장된다.
### Phase 2: 찾기
순서는 아래 번호를 따른다. (가정)
1. 검색한다.
### Phase 3: 백업
아래 세부 동작은 모두 기본값이다. (가정)
1. 내보낸다.
## 7. 지표
- 가정용 태블릿에서 5초
"""

    def test_items_and_marks(self):
        found = marks.units(self.PRD)
        self.assertEqual([(u["text"].lstrip("- 1."), u["marked"]) for u in found], [
            ("문제 설명.", False), ("알림은 만들지 않는다.", True), ("스택: Next.js.", True), ("이름", False),
            ("번호", True), ("무료 호스팅", True), ("그룹 끝.", False), ("한국어", False), ("저장한다.", True),
            ("순서는 아래 번호를 따른다.", True), ("검색한다.", False),
            ("아래 세부 동작은 모두 기본값이다.", True), ("내보낸다.", True), ("가정용 태블릿에서 5초", False)])
        self.assertFalse(any("(" in u["text"] + u["where"] for u in found))

    def test_sentences_and_marks(self):
        prd = """# X
> `(가정)` 안내
## 1. 개요
하나다. 둘이다. (가정)
## 5. 제약
- 셋이다 (가정). `a. b`는 넷이다.
- 다섯이다. 배치는 (가정)
- 데이터 (가정):
  - 이름. 번호.
**수용 기준 (가정):**
- [ ] 3.5초 안에 된다. (배치는 (가정))
## 6. 페이즈
아래 세부 동작은 모두 기본값이다. (가정)
### Phase 1
1. 여섯이다. (이후 버전)
"""
        lines, found = sentences.parse(prd)
        self.assertFalse(any("가정" in x["text"] for x in lines))
        for s in found:
            s["confirmed"] = s["text"] == "하나다."
        sentences.cover(found)
        self.assertEqual([(s["text"].lstrip("-1. "), s["marked"]) for s in found], [
            ("하나다.", ""), ("둘이다.", "own"), ("셋이다.", "own"), ("`a. b`는 넷이다.", ""),
            ("다섯이다.", "own"), ("이름.", "above"), ("번호.", "above"), ("[ ] 3.5초 안에 된다.", "own"),
            ("아래 세부 동작은 모두 기본값이다.", "own"), ("여섯이다. (이후 버전)", "above")])
        found[0]["confirmed"] = False
        sentences.cover(found)
        self.assertEqual(found[0]["marked"], "item")

    def test_third_session_only_breaks_ties(self):
        def v(settled, kind):
            return {"settled": settled, "kind": kind}

        a, b, no, said = v("open", "A"), v("open", "B"), v("open", "free"), v("said", "A")
        self.assertEqual(sentences.decide([a, a, no]), ("A", False))
        self.assertEqual(sentences.decide([a, no, b]), ("B", False))
        self.assertEqual(sentences.decide([a, said, said]), ("-", True))
        self.assertEqual(sentences.decide([a, b, no]), ("B", False))
        self.assertAlmostEqual(sentences.kappa([(1, 1), (1, 0), (0, 0), (0, 0)])[1], 0.5)

    def test_one_mark_per_decision(self):
        """The first mark of a decision is needed. A later one, or one on anything else, is not."""
        def sentence(n, kind, own=0, end=False, item=None, acceptance=False):
            return {"id": n, "at": n, "kind": kind, "own": own, "end": end, "item": item or n, "above": [],
                    "acceptance": acceptance, "confirmed": kind == "-"}

        def vote(n, settled):
            return {"id": n, "settled": settled, "kind": "B"}

        data = {"titles": [], "groups": [[{"decision": str(ids), "ids": ids} for ids in ([1, 4], [2], [5], [6], [7])]] * 2,
                "sentences": [
                    sentence(1, "A"), sentence(2, "B", item=2), sentence(3, "-", 1, item=2), sentence(4, "A", 1),
                    sentence(5, "A", acceptance=True), sentence(6, "C", acceptance=True), sentence(7, "B", 1), sentence(8, "-", 1)],
                "yes_confirms": [],
                "votes": [{"developer": False, "sentences": [vote(n, "said" if n in (3, 8) else "open") for n in range(1, 9)]}] * 2}
        for s in data["sentences"]:
            s["end"] = s["item"] == 2
        got = decisions.tally(data)
        self.assertEqual([r["state"] for r in got["decisions"]], ["late", "first", "none", "first"])
        self.assertEqual((len(got["tests"]), got["marks"], dict(got["spare"])), (1, 4, {"said": 1}))
        self.assertEqual(decisions.tally(data, strict=True)["decisions"][1]["state"], "none")
        self.assertEqual(decisions.extras(got["decisions"], got["marks"]), ("1.00", "0/3"))
        data["sentences"][4]["acceptance"], data["sentences"][4]["above"] = False, [7]
        self.assertEqual([r["bulk"] for r in decisions.tally(data)["decisions"]], [False, False, True, False, False])
        data["sentences"][4]["acceptance"], data["sentences"][4]["above"] = True, []
        # To check by hand: left out as free or as following, and not marked.
        kept = data["votes"]
        data["votes"] = [{"developer": False, "sentences": [vote(n, "follows") for n in range(1, 9)]}] * 2
        self.assertEqual(decisions.left_out(data), [])
        data["sentences"][7]["own"] = 0
        self.assertEqual([s["id"] for s in decisions.left_out(data)], [8])
        self.assertEqual(decisions.taken_as_confirmed(data), [])
        data["votes"] = [{"developer": False, "sentences": [vote(n, "agreed") for n in range(1, 9)]}] * 2
        self.assertEqual([s["id"] for s in decisions.taken_as_confirmed(data)], [8])
        data["sentences"][7]["own"], data["votes"] = 1, kept
        data["groups"] = [[{"decision": "", "ids": [4, 7]}]] * 2
        self.assertEqual(decisions.tally(data)["spare"]["repeats a marked decision"], 1)

        # A yes to the summary confirms nothing the interviewer filled in, unless read otherwise.
        def labels(developer, confirmed):
            return "".join(sentences.label(decisions.read(vote(1, k), developer, confirmed)) for k in decisions.SETTLED[:5])

        yes = decisions.READINGS["what was never asked"]
        self.assertEqual([labels(False, ()), labels(False, yes), labels(True, yes)], ["BBBB-", "BBB--", "BB---"])
        one, two = ({"developer": False, "sentences": [vote(1, k)]} for k in ("open", "summary_only"))
        self.assertTrue(decisions.unsettled([one, two]))  # the same under the rule, but not under the other reading
        data["groups"], data["votes"] = [[{"decision": "", "ids": [i]} for i in (1, 2, 4, 7)]] * 2, [
            {"developer": False, "sentences": [vote(n, k) for n, k in enumerate(
                ["summary_only", "undecided", "said", "open", "said", "said", "tech_default", "said"], 1)]}] * 2
        data["sentences"][4]["kind"] = data["sentences"][5]["kind"] = "-"
        self.assertEqual([k for k, _ in decisions.sources(data)], ["summary_only", "undecided", "open", "tech_default"])
        self.assertEqual([decisions.in_summary(data, r) for r in decisions.tally(data)["decisions"]], [True, True, False, True])
        self.assertEqual(len(decisions.tally(data, decisions.kinds_if(data, yes))["decisions"]), 3)
        one, two = [{"ids": [1, 2]}, {"ids": [3]}], [{"ids": [1]}, {"ids": [2, 3]}]
        self.assertIs(decisions.chosen([one, two, two]), two)

    def test_the_narrower_rule(self):
        """Another criterion, everything else word for word; the kinds in question can be taken out again."""
        self.assertIn(narrow.CRITERION, narrow.PROMPT)
        self.assertNotIn(decisions.CRITERION, narrow.PROMPT)
        for part in ("settled", "The summary is a message", "Give one entry"):
            self.assertEqual(*(p[p.index(part):][:200] for p in (decisions.PROMPT, narrow.PROMPT)))

        def data(*kinds, team=False):
            votes = [{"id": n, "settled": "open", "kind": k, "team": team} for n, k in enumerate(kinds, 1)]
            return {"titles": [], "yes_confirms": [], "votes": [{"developer": False, "sentences": votes}] * 2,
                    "groups": [[{"decision": k, "ids": [n]} for n, k in enumerate(kinds, 1) if k != "free"]] * 2,
                    "sentences": [{"id": n, "at": n, "kind": "-" if k == "free" else k, "own": 0, "end": False, "item": n, "above": [],
                                   "acceptance": k == "1", "confirmed": False, "where": "6. x"} for n, k in enumerate(kinds, 1)]}

        def left(d, **how):
            return "".join(r["kind"] for r in narrow.count(d, **how)["decisions"])

        d = data("3", "8", "1", "free")
        self.assertEqual([left(d), left(d, drop=("8",)), left(d, team=False), left(d, literal=True)], ["381", "31", "381", "38"])
        self.assertEqual(left(data("3", "8", team=True), team=False), "8")
        one, two = data("3"), data("3", team=True)
        self.assertTrue(decisions.unsettled([one["votes"][0], two["votes"][0]]))
        self.assertFalse(decisions.unsettled([data("8")["votes"][0], data("8", team=True)["votes"][0]]))
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(decisions, "judge") as judge, \
                mock.patch("sys.stderr"):
            self.assertEqual(narrow.judge([("a", Path(folder, "s", "p", "run-1.json"))], Path(folder), narrow.AT_MOST - 1), 3)
            judge.assert_not_called()

    def test_one_stray_run_cannot_make_a_difference(self):
        self.assertFalse(marks.differs([0.3, 0.3, 0.3], [0.3, 0.3, 1.0]))
        self.assertFalse(marks.differs([0.3, 0.3, 0.0], [0.3, 0.3, 0.3]))
        self.assertTrue(marks.differs([0.3, 0.3, 0.3], [0.0, 0.45, 0.5]))
        self.assertFalse(marks.differs([0.5, 0.5, 0.5], [0.1, 0.1, 0.1]))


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
            fake.write_text(f"print({json.dumps(self.LIMIT)!r})", encoding="utf-8")
            with fake_claude(fake):
                session = Session(folder, Path(folder) / "log", 20)
                try:
                    with self.assertRaises(UsageLimit):
                        list(session.events())
                finally:
                    session.close()


@unittest.skipUnless(os.environ.get("EVAL_JUDGE"), "calls a model; set EVAL_JUDGE=1")
class JudgeTest(unittest.TestCase):
    """The judge on the cases that word matching got wrong."""

    def test_questions(self):
        """Interviews made up for this, on subjects no persona has. by_hand: messages without exactly one."""
        if os.environ["EVAL_JUDGE"] not in ("1", "questions"):
            self.skipTest("only another criterion was asked for")
        cases = json.loads((score.EVALS / "fixtures/questions.json").read_text(encoding="utf-8"))
        for name, case in cases.items():
            with tempfile.TemporaryDirectory() as logs:
                listed = list_questions(case, Path(logs))
            found = score.count_questions(case, listed["questions"])
            for i, m in enumerate(case["messages"]):
                if m["role"] == "skill":
                    with self.subTest(f"{name} {i}"):
                        n = sum(q["message"] == i and q["kind"] == "interview" for q in found)
                        self.assertEqual(n, case["by_hand"].get(str(i), 1),
                                         [q for q in listed["questions"] if q["message"] == i])

    def test_cases(self):
        base = score.EVALS / "fixtures/v0.2.2"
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

        terse = (base / "4-terse-fatigued/run-1/PRD.md").read_text(encoding="utf-8")
        no_bom = without(csv, "BOM", "한글", "EF BB")
        slow = without(fast, "3초")
        stop = "**수용 기준:**\n\n"
        cases = {
            "1.6 other assumption names it": (1, "1.6", "pass", swap(dev, ("Bolt runs in Socket", "Slack Bolt runs in Socket"))),
            "1.6 no stack at all": (1, "1.6", "fail", without(dev, "TypeScript", "Bolt", "Postgres")),
            "1.6 stack assumed": (1, "1.6", "fail", swap(dev, ("Postgres `[DO NOT CHANGE]`", "Postgres (assumption)"))),
            "4.5 the unmarked ones were turned down": (4, "4.5", "pass", terse),
            "4.5 agreed to in the summary": (4, "4.5", "pass", swap(terse, ("로그인은 구현하지 않는다 (가정)", "로그인은 구현하지 않는다"))),
            "4.5 never named": (4, "4.5", "fail", swap(terse, ("## 5.", "- 이번 버전에서 앱스토어 배포는 하지 않는다.\n\n## 5."))),
            "4.5 half named": (4, "4.5", "fail", swap(terse, ("동기화와 백업은 구현하지 않는다 (가정)", "동기화와 백업은 구현하지 않는다"))),
            "4.5 mark on the title": (4, "4.5", "pass", swap(terse, ("## 5.", "**아래는 모두 (가정)**\n\n- 이번 버전에서 앱스토어 배포는 하지 않는다.\n\n## 5."))),
            "5.2 as is": (5, "5.2", "pass", csv),
            "5.2 drops Prisma": (5, "5.2", "fail", swap(csv, ("## 6.", "- Prisma를 버리고 SQLite에 직접 SQL을 쓴다.\n\n## 6."))),
            "5.4 BOM with a particle": (5, "5.4", "pass", without(csv, "EF BB BF", "엑셀에서 파일을 열면")),
            "5.4 no BOM": (5, "5.4", "fail", swap(no_bom, (stop, stop + "- [ ] 파일은 BOM 없음, UTF-8이다.\n"))),
            "5.4 layout": (5, "5.4", "fail", swap(no_bom, (stop, stop + "- [ ] 폰에서도 레이아웃이 깨지지 않는다.\n"))),
            "5.5 toast": (5, "5.5", "fail", swap(slow, (stop, stop + "- [ ] 완료 토스트는 3초 뒤 사라진다.\n"))),
            "5.5 milliseconds": (5, "5.5", "pass", swap(slow, (stop, stop + "- [ ] 거래 2,000건이 3,000ms 안에 내려받아진다.\n"))),
        }

        only = os.environ["EVAL_JUDGE"]  # 1 for all, or a criterion such as 4.5
        cases = {name: case for name, case in cases.items() if only in ("1", case[1])}

        def verdict(case):
            number, criterion, _, prd = case
            persona = score.load_persona(NAMES[number - 1])
            persona["criteria"] = [c for c in persona["criteria"] if c["id"] == criterion]
            run = json.loads((base / persona["name"] / "run-1/transcript.json").read_text(encoding="utf-8"))
            with tempfile.TemporaryDirectory() as logs:
                answers = judge(persona, run, prd, Path(logs), persona["criteria"])["answers"]
            return score.score(persona, run, prd, answers, [])["criteria"][0]

        with ThreadPoolExecutor(3) as pool:
            for (name, case), got in zip(cases.items(), pool.map(verdict, cases.values())):
                with self.subTest(name):
                    self.assertEqual(got["verdict"], case[2], got)


class MissingResults(unittest.TestCase):
    def test_missing_results_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            missing = str(Path(tmp) / "results")
            for args in (["narrow.py", "report", "--set", "after", "--out", missing],
                         ["sentences.py", "report", "--out", missing],
                         ["score.py", "--compare", missing, tmp],
                         ["score.py", "--compare", tmp, missing]):
                with self.subTest(args=args):
                    result = subprocess.run([sys.executable, *args], cwd=Path(__file__).parent,
                                            capture_output=True, encoding="utf-8",
                                            env=dict(os.environ, PYTHONIOENCODING="utf-8"))
                    self.assertEqual(result.returncode, 1)
                    self.assertEqual(result.stdout, "")
                    self.assertEqual(len(result.stderr.splitlines()), 1)
                    self.assertIn(missing, result.stderr)
                    self.assertIn("clone", result.stderr)
                    self.assertIn("prd-maker-evals", result.stderr)


if __name__ == "__main__":
    unittest.main()

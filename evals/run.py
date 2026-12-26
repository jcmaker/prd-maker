#!/usr/bin/env python3
"""Interview one scripted persona with one version of the prd-maker skill, then score it.

Usage:
    python3 evals/run.py <persona> <git-ref> [--run N] [--model ID] [--out DIR]
    python3 evals/run.py <persona> no-skill [--run N] [--model ID] [--out DIR]

    python3 evals/run.py 4-terse-fatigued v0.2.2 --run 1

`no-skill` runs the same interview without the plugin and asks for a PRD.md in
plain words. --model changes the skill session only, never the stand-in user or
the judge.

Writes PRD.md, transcript.json, judgement.json, questions.json and result.json to
<out>/<persona>/run-<N>/ (default out: evals/results/<git-ref>, with
--<model> added when --model is given).
A run that already has result.json is skipped. Otherwise it picks up where it
stopped: a saved interview is not repeated, a saved judgement or list of questions
is not asked for again.
Needs a logged-in `claude` CLI.

Exit codes: 0 - recorded (even if the run failed), 2 - usage error,
3 - usage limit reached, nothing recorded, run the same command again later
"""

import argparse
import getpass
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import EVALS, QUESTION_METHOD, load_persona, score  # noqa: E402

REPO = EVALS.parent
MODEL = "claude-opus-5-6"
MAX_REPLIES = 25
INTERVIEW_SECONDS = 30 * 60
JUDGE_SECONDS = 10 * 60
SKILL_TOOLS = "Read,Write,Edit,Glob,Grep,Bash,Skill,AskUserQuestion"

# What the user adds to the opening when there is no skill to call.
PLAIN_REQUEST = {
    True: "Turn this into a PRD.md that an AI coding agent can implement.",
    False: "이걸 AI 코딩 에이전트가 구현할 수 있는 PRD.md로 만들어 주세요",
}

PERSONA_PROMPT = """\
You play a user who is being interviewed about something they want to build. You \
are not an assistant. Below is your answer sheet. Reply with only the words this \
user would say, in the language of the Opening.

- Answer only what the latest message asks, using the sheet. Never volunteer a \
fact nobody asked about, and do not hint that there is more to ask.
- When offered choices, take the one that matches the sheet, or say none does.
- When asked about something the sheet does not cover, do not invent an answer: \
say you have not decided.
- When shown a summary, confirm it unless it contradicts the sheet. If something \
is only missing from it, do not point that out.
- Follow the Behavior section exactly. Each message you get is numbered, so \
"the fifth question" is message 5.

"""

JUDGE_PROMPT = """\
You check the record of an interview that produced a PRD. Judge only what is \
written. Every quote must be one contiguous span copied character for character, \
under 200 characters, with no ellipsis and no joining of separate places. Use \
several quotes if you need several places.

questions: go through every message whose role is "skill" and list each question \
the user had to answer, with the message's index and a quote of the question. Two \
separate questions in one message are two entries; choices, examples and \
rephrasings of the same question are not separate. kind is "confirmation" only for \
asking whether the final summary of everything collected is right; every other \
question, including agreeing to a proposed default, is "interview".

criteria: for each one, met is whether the statement is true, reason is one \
sentence, and quotes are the evidence, taken from the place named in `source` \
(prd, transcript, delivery, or any). Leave quotes empty only when the point is \
that something is not there.

facts: said is whether the user stated the fact in the interview, in any wording, \
with said_quotes from the user's messages. in_prd is whether the PRD carries that \
fact, in any wording, with prd_quotes from the PRD.
"""


# Counting method 3, see score.py. The definition is in evals/README.md.
QUESTION_PROMPT = """\
You list what an interviewer asked a user. You get the messages of an interview about \
something the user wants to build. Go through every message whose role is "skill", one by \
one and to its last line, and list every request in it: each place that asks the user to \
tell, choose, or agree to something, whether or not it ends in a question mark and however \
politely or casually it is put. The last lines of a message, after a list of choices, are \
easy to miss. Copy each request as one contiguous quote, character for character, under \
200 characters.

Then say what each request is:

- "question": it asks for one thing the user has not been asked for elsewhere in the \
message. The first request of a message is normally this. A further request is one too if \
it asks for a different fact or decision, so that the user could settle one and leave the \
other open. One sentence that names two such things is two entries, each with the part of \
the sentence that names it. A general question that is then spelled out as named parts \
counts by its parts, and the general one is "same answer". One rule with its terms (how much \
of this for how much of that) is one thing. Being asked for in passing, or as something that \
would be nice to have, changes nothing.
- "condition met" or "condition not met": it asks for a different fact or decision, but \
only in a certain case ("if you do X, also tell me Y"). It is met if the user's reply shows \
that the case applies, or if the reply gives what was asked for. The detail that completes \
the answer (see "same answer") is never one of these: it stays "same answer" when it is asked \
for on a condition ("if you have a figure in mind, add it") and when the reply gives it.
- "same answer": it asks for nothing new. This covers saying the same question again in \
other words or more narrowly; choices and examples; how to reply (by number, with yes, in \
any words, how many to pick); what to write if no choice fits; an open invitation to add, \
correct or change something; and the detail that completes the answer to the question \
itself, such as the amount, unit, name or time zone of what the user picks.
- "confirmation": it asks whether the closing summary of everything collected is right, or \
whether the document can be written now.

A yes or no to one proposal is one question, however many points the proposal has. So is \
picking from one list. Two examples from an interview about a dental clinic: "Which days \
are you open? Also mention how many chairs you have." is two questions. "Which days are \
you open? If it depends on the season, give the months." is one question and one "same \
answer".
"""
QUESTION_KINDS = ["question", "condition met", "condition not met", "same answer", "confirmation"]


def obj(**properties):
    return {"type": "object", "properties": properties, "required": list(properties),
            "additionalProperties": False}


def array(item):
    return {"type": "array", "items": item}


STRING, BOOL = {"type": "string"}, {"type": "boolean"}
JUDGE_SCHEMA = obj(
    questions=array(obj(message={"type": "integer"}, quote=STRING,
                        kind={"enum": ["interview", "confirmation"]})),
    criteria=array(obj(id=STRING, reason=STRING, quotes=array(STRING), met=BOOL)),
    facts=array(obj(id=STRING, said=BOOL, said_quotes=array(STRING),
                    in_prd=BOOL, prd_quotes=array(STRING))),
)

QUESTION_SCHEMA = obj(questions=array(obj(message={"type": "integer"}, quote=STRING, kind={"enum": QUESTION_KINDS})))


class RunFailed(Exception):
    pass


class UsageLimit(Exception):
    pass


class Session:
    """One `claude -p` process that takes and gives stream-json.

    No user, project or local settings, so no installed plugins, hooks, CLAUDE.md
    or MCP servers; auto-memory is off. The login is the CLI's own.
    """

    def __init__(self, cwd, log, seconds, *args, model=MODEL):
        env = {k: os.environ[k] for k in ("HOME", "PATH", "USER", "LOGNAME", "TMPDIR", "LANG", "SHELL")
               if k in os.environ}
        env["CLAUDE_CODE_DISABLE_AUTO_MEMORY"] = "1"
        # Only the skill session has file tools, and nothing may point it here.
        if str(REPO) in " ".join([*env.values(), str(cwd), *args]):
            raise RunFailed("the repository path would leak into a session")
        self.log = open(log, "w", encoding="utf-8")
        self.tokens, self.models, self.init, self.stopping = {}, [], {}, False
        self.process = subprocess.Popen(
            ["claude", "-p", "--input-format", "stream-json", "--output-format", "stream-json",
             "--verbose", "--model", model, "--setting-sources", "", "--strict-mcp-config",
             "--no-session-persistence", "--no-chrome", "--include-hook-events", *args],
            cwd=cwd, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL, text=True, encoding="utf-8")
        self.timer = threading.Timer(seconds, self.process.kill)
        self.timer.start()

    def send(self, message):
        try:
            self.process.stdin.write(json.dumps(message) + "\n")
            self.process.stdin.flush()
        except OSError as e:
            raise RunFailed("a session ended or hit its time limit") from e

    def say(self, text):
        self.send({"type": "user", "message": {"role": "user", "content": text}})

    def answer(self, request, **response):
        self.send({"type": "control_response", "response": {
            "subtype": "success", "request_id": request["request_id"], "response": response}})

    def events(self):
        """Yield events up to and including the one that hands control back."""
        for line in self.process.stdout:
            self.log.write(line)
            self.log.flush()
            event = json.loads(line)
            if event["type"] == "system" and event.get("subtype") == "init":
                self.init = event
            if event["type"] == "result":
                used = event.get("modelUsage", {})  # an error may come without it
                self.models = sorted(used)
                self.tokens = {
                    name: sum(m[key] for m in used.values())
                    for name, key in (("input", "inputTokens"), ("output", "outputTokens"),
                                      ("cache_write", "cacheCreationInputTokens"),
                                      ("cache_read", "cacheReadInputTokens"))}
                if event.get("is_error") and not self.stopping:
                    text = str(event.get("result") or event.get("errors") or event["subtype"])
                    if re.search(r"limit|429|credit", text, re.I):
                        raise UsageLimit(text)
                    raise RunFailed(f"session error: {text}")
            yield event
            if event["type"] == "result":
                return
        raise RunFailed("a session ended or hit its time limit")

    def ask(self, text):
        self.say(text)
        return [e for e in self.events()][-1]

    def close(self):
        self.timer.cancel()
        self.process.kill()
        self.process.wait()
        self.process.stdout.close()
        try:
            self.process.stdin.close()
        except OSError:
            pass  # unsent input for a session that is already gone
        self.log.close()


def outside(tool, given, root):
    """Places a tool call points at that are not under the run's own folder."""
    root = root.resolve()
    if tool == "Bash":
        return outside_command(given.get("command", ""), root)
    asked = [str(given[k]) for k in ("file_path", "path") if given.get(k)]
    if tool == "Glob":
        folder = re.split(r"[*?\[{]", given.get("pattern", ""))[0]
        asked.append(os.path.join(given.get("path", ""), folder))
    return [p for p in asked if not (root / "work" / os.path.expanduser(p)).resolve().is_relative_to(root)]


def outside_command(command, root):
    # ponytail: reads the text of the command, so a program can still build a path
    # at run time. It catches a stray look around, not an attack; for that, run the
    # skill session in an OS sandbox.
    text = re.sub(r"(?<!\w)(?!file:)\w+://\S*", "", command)  # web addresses
    # What the shell itself expands: neither a quoted here-document nor '...'.
    shell = re.sub(r"<<-?\s*(['\"])(\w+)\1.*?^\s*\2$", "", text, flags=re.S | re.M)
    shell = re.sub(r"\"(?:\\.|[^\"\\])*\"|'[^']*'", lambda m: m[0] if m[0][0] == '"' else "''", shell)
    found = [m[0] for m in re.finditer(r"\$\{?([A-Za-z_]\w*)", shell)
             if not re.search(rf"(?<!\w)(?:{m[1]}=|for\s+{m[1]}\s)", shell)]
    found += re.findall(r"(?:^|[;&|(])\s*cd\s*(?=$|[;&|)])", shell, re.M)  # goes home
    found += re.findall(r"(?:^|(?<=[\s=:]))(?:/+|~)(?=$|[\s;&|)])", shell, re.M)
    found += re.findall(r"(?:^|(?<=[\s=:]))/+[\w.-]*[*?\[{]\S*", shell, re.M)
    found += re.findall(r"(?<=['\"])/+(?=['\"])|(?<![\w./)~])~[A-Za-z]*/[\w.]*", text)

    def absolute(match):
        path, top = match[0], re.match(r"/+([\w.-]+)", match[0])
        # A folder that does not exist gives nothing away, and `/api` is often just text.
        real = top and (top[1] in ("Users", "Volumes", "home") or Path("/", top[1]).exists())
        if real and path not in ("/dev/null", "/dev/stdin", "/dev/stdout", "/dev/stderr"):
            if not Path(path).resolve().is_relative_to(root):
                found.append(path)
        return " "

    rest = re.sub(r"(?:(?<=\s-[A-Za-z])|(?<![\w./)\]}*$\\]))/+[^\s'\"`;|&)<>:]+", absolute, text)
    # The one step up the skill has a reason for is to its own files.
    return found + [p for p in re.findall(r"(?<![\w.])\.\.(?![\w.])[^\s'\"`;|&)<>]*", rest)
                    if not re.match(r"\.\./(?:plugin|work)(?:/(?!\S*\.\.)|$)", p)]


def isolation(events, root, with_skill=True):
    """What the skill session's own log says about where it ran."""
    plugin = (root / "plugin").resolve()
    skill = str(plugin / "skills/prd-maker")
    init = next(e for e in events if e["type"] == "system" and e.get("subtype") == "init")
    calls = [b for e in events if e["type"] == "assistant"
             for b in e["message"]["content"] if b["type"] == "tool_use"]
    read = [str((root / "work" / p).resolve()) for c in calls
            for p in ([c["input"].get("file_path", "")] if c["name"] == "Read"
                      else re.findall(r"[^\s'\"]+/(?:SKILL\.md|(?:references|scripts)/[\w.-]+)",
                                      c["input"].get("command", "")))]
    loaded = [str(Path(d).resolve()) for e in events if e["type"] == "user"
              for d in re.findall(r'Base directory for this skill: ([^\s"\\]+)', json.dumps(e))]
    # The log does not show a skill the user called directly. A file only its text names
    # stands in for it, unless the ref has a command of the same name: that loads instead.
    direct = ("prd-maker:prd-maker" in init.get("skills", [])
              and not (plugin / "commands/prd-maker.md").exists()
              and any(p.startswith(skill + "/") for p in read))
    elsewhere = [p for p in [d + "/" for d in loaded] + read
                 if "/skills/prd-maker/" in p and not p.startswith(skill + "/")]
    plugins = [p["path"] for p in init["plugins"] if p["path"] != "builtin"]
    where = {
        "skill_loaded_from_ref": (skill in loaded or skill + "/SKILL.md" in read or direct) and not elsewhere,
        "only_plugin": [Path(p).resolve() for p in plugins] == [plugin],
    } if with_skill else {
        "no_plugin": not plugins,
        "no_prd_maker": not any("prd-maker" in s for k in ("skills", "slash_commands") for s in init.get(k, [])),
    }
    return where | {
        "no_mcp_servers": init["mcp_servers"] == [],
        "no_hooks": not any(str(e.get("subtype")).startswith("hook_") for e in events),
        "no_memory": not init.get("memory_paths"),
        "paths_outside_run_folder": sum(len(outside(c["name"], c["input"], root)) for c in calls),
    }


def show(question):
    options = [f"- {o['label']}: {o.get('description', '')}" for o in question.get("options", [])]
    return "\n".join([question["question"], *options])


def extract(ref, folder):
    """Unpack only what the plugin is made of: a later ref also holds evals/ itself."""
    # Refs up to v0.2.3 also have commands/.
    commands = subprocess.run(["git", "ls-tree", "--name-only", ref, "commands"],
                              cwd=REPO, check=True, capture_output=True, text=True).stdout.split()
    archive = subprocess.run(["git", "archive", ref, ".claude-plugin", "skills", *commands],
                             cwd=REPO, check=True, capture_output=True).stdout
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        tar.extractall(folder, filter="data")


def interview(persona, ref, logs, model=MODEL):
    """Run the two sessions against each other. Returns (record, prd or None).

    Without a ref the skill session gets no plugin.
    """
    root = Path(tempfile.mkdtemp(prefix="w-"))
    work, plugin, elsewhere = root / "work", root / "plugin", Path(tempfile.mkdtemp(prefix="u-"))
    if persona["fixture"]:
        shutil.copytree(EVALS / "fixtures" / persona["fixture"], work)
    else:
        work.mkdir()
    given_files = {p.relative_to(work) for p in work.rglob("*")}
    document = work / "PRD.md"
    given_prd = document.read_text(encoding="utf-8") if document.exists() else None

    def saved_prd():
        """The PRD once the skill has saved one. A fixture's own PRD.md is not it until changed."""
        text = document.read_text(encoding="utf-8") if document.exists() else None
        return None if text == given_prd else text

    if ref:
        extract(ref, plugin)
        first, start = persona["opening"], f"/prd-maker:prd-maker {persona['opening']}"
    else:
        first = start = f"{persona['opening']} {PLAIN_REQUEST[persona['opening'].isascii()]}"

    messages, said = [], []
    record = {"persona": persona["name"], "status": "ok", "reason": "", "messages": messages, "delivery": ""}
    prd, replies, started = None, 0, time.time()
    skill = user = None

    def reply_to(text, via):
        nonlocal replies
        replies += 1
        if replies > MAX_REPLIES:
            raise RunFailed(f"no PRD after {MAX_REPLIES} replies")
        messages.append({"role": "skill", "via": via, "text": text})
        answer = user.ask(f"[Message {replies}]\n{text}")["result"].strip()
        messages.append({"role": "user", "via": via, "text": answer})
        return answer

    try:
        user = Session(elsewhere, logs / "persona.jsonl", INTERVIEW_SECONDS, "--tools", "",
                       "--disable-slash-commands", "--system-prompt", PERSONA_PROMPT + persona["sheet"])
        skill = Session(work, logs / "skill.jsonl", INTERVIEW_SECONDS, *(["--plugin-dir", str(plugin)] if ref else []),
                        "--tools", SKILL_TOOLS, "--permission-mode", "acceptEdits",
                        "--permission-prompt-tool", "stdio", model=model)
        messages.append({"role": "user", "via": "opening", "text": first})
        skill.say(start)
        while prd is None:
            for event in skill.events():
                if event["type"] == "assistant":
                    for block in event["message"]["content"]:
                        if block["type"] == "text":
                            said.append(block["text"])
                elif event["type"] == "control_request":
                    request = event["request"]
                    given = request.get("input", {})
                    if request.get("tool_name") != "AskUserQuestion":
                        bad = outside(request.get("tool_name"), given, root)
                        if bad:
                            skill.answer(event, behavior="deny", message="Only this folder is available.")
                        else:
                            skill.answer(event, behavior="allow", updatedInput=given)
                    elif (prd := saved_prd()) is not None:
                        # The PRD is saved and the skill is waiting for the user: delivered.
                        said += [show(q) for q in given["questions"]]
                        skill.stopping = True
                        skill.answer(event, behavior="deny", message="Stop here.", interrupt=True)
                    else:
                        answers = {}
                        for q in given["questions"]:  # one at a time, like the real dialog
                            said.append(show(q))
                            text, said[:] = "\n\n".join(said), []
                            answers[q["question"]] = reply_to(text, "question tool")
                        skill.answer(event, behavior="allow", updatedInput={**given, "answers": answers})
            prd = saved_prd() if prd is None else prd
            if prd is None:
                text, said[:] = "\n\n".join(said), []
                skill.say(reply_to(text, "text"))
        record["delivery"] = "\n\n".join(said)
    except RunFailed as e:
        record |= {"status": "failed", "reason": str(e)}
    finally:
        for session in (skill, user):
            if session:
                session.close()

    if prd is None:  # perhaps it wrote the document under another name
        record["files_written"] = sorted(str(p.relative_to(work)) for p in work.rglob("*")
                                         if p.is_file() and p.relative_to(work) not in given_files)
    commit = ref and subprocess.run(["git", "rev-parse", f"{ref}^{{commit}}"], cwd=REPO, check=True,
                                    capture_output=True, text=True).stdout.strip()
    record |= {
        "skill_ref": ref, "skill_commit": commit, "seconds": round(time.time() - started),
        "models": {"skill": skill.models, "persona": user.models} if skill else {},
        "tokens": {"skill": skill.tokens, "persona": user.tokens} if skill else {},
        "claude_code": skill.init.get("claude_code_version") if skill else None,
    }
    if skill and skill.init:
        with open(logs / "skill.jsonl", encoding="utf-8") as log:
            record["isolation"] = isolation([json.loads(line) for line in log if line.endswith("\n")], root, bool(ref))
        broken = [k for k, v in record["isolation"].items() if v is False]
        if broken and record["status"] == "ok":
            record |= {"status": "failed", "reason": f"not isolated: {', '.join(broken)}"}
    shutil.rmtree(root)
    shutil.rmtree(elsewhere)
    return json.loads(public(json.dumps(record, ensure_ascii=False), root)), prd and public(prd, root)


def judge(persona, run, prd, logs, criteria):
    asked = {
        "criteria": [{k: c[k] for k in ("id", "text", "note", "source")}
                     for c in criteria],
        "facts": [{"id": f"F{i + 1}", "fact": f} for i, f in enumerate(persona["facts"])],
        "transcript": [{"index": i, **m} for i, m in enumerate(run["messages"])],
        "delivery": run["delivery"],
    }
    folder = tempfile.mkdtemp(prefix="j-")
    session = Session(folder, logs / "judge.jsonl", JUDGE_SECONDS, "--tools", "", "--disable-slash-commands",
                      "--system-prompt", JUDGE_PROMPT, "--json-schema", json.dumps(JUDGE_SCHEMA))
    try:
        result = session.ask(json.dumps(asked, ensure_ascii=False, indent=1) + "\n\nThe PRD:\n\n" + prd)
        return {"models": session.models, "tokens": session.tokens, "answers": result["structured_output"]}
    finally:
        session.close()
        shutil.rmtree(folder)


def list_questions(run, logs):
    """Every request in the interview and what it is. Its own session, so that a stored
    interview can be counted again without touching its judgement."""
    folder = tempfile.mkdtemp(prefix="q-")
    session = Session(folder, logs / "questions.jsonl", JUDGE_SECONDS, "--tools", "", "--disable-slash-commands",
                      "--system-prompt", QUESTION_PROMPT, "--json-schema", json.dumps(QUESTION_SCHEMA))
    try:
        result = session.ask(json.dumps([{"index": i, "role": m["role"], "text": m["text"]}
                                         for i, m in enumerate(run["messages"])], ensure_ascii=False, indent=1))
        return {"question_method": QUESTION_METHOD, "models": session.models, "tokens": session.tokens,
                **result["structured_output"]}
    finally:
        session.close()
        shutil.rmtree(folder)


def judgement(persona, run, prd, logs, path):
    """The saved judgement, after asking about any criterion it does not cover yet."""
    saved = json.loads(path.read_text(encoding="utf-8")) if path.exists() else None
    known = {a["id"] for a in saved["answers"]["criteria"]} if saved else set()
    missing = [c for c in persona["criteria"] if c["method"] == "model" and c["id"] not in known]
    if saved and not missing:
        return saved
    new = judge(persona, run, prd, logs, missing)
    if saved:
        # Questions and facts were settled the first time.
        saved["answers"]["criteria"] += new["answers"]["criteria"]
        saved["tokens"] = {k: v + new["tokens"][k] for k, v in saved["tokens"].items()}
        saved["models"] = sorted({*saved["models"], *new["models"]})
        new = saved
    path.write_text(dump(new), encoding="utf-8")
    return new


def public(text, root):
    """Take out what must not reach a public repository, before scoring and saving.

    ASCII matching, because a Korean particle right after a name is a letter too.
    """
    for path, name in ((root.resolve(), "<run>"), (root, "<run>"), (REPO, "<repo>"), (Path.home(), "~")):
        text = text.replace(str(path), name)
    text = re.sub(rf"(?<!\w){re.escape(getpass.getuser())}(?!\w)", "<user>", text, flags=re.ASCII)
    return re.sub(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", "<email>", text, flags=re.ASCII)


def dump(data):
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def main():
    names = sorted(p.stem for p in (EVALS / "personas").glob("*.md"))
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("persona", choices=names)
    parser.add_argument("ref", help="git tag, branch or commit of the skill to test, or no-skill")
    parser.add_argument("--run", type=int, default=1, help="run number (default 1)")
    parser.add_argument("--model", help=f"model of the skill session (default {MODEL})")
    parser.add_argument("--out", type=Path, help="results folder")
    args = parser.parse_args()

    folder = args.ref.replace("/", "-") + (f"--{args.model}" if args.model else "")
    out = (args.out or EVALS / "results" / folder) / args.persona / f"run-{args.run}"
    if (out / "result.json").exists():
        print(f"{out}: already recorded")
        return 0
    out.mkdir(parents=True, exist_ok=True)
    persona = load_persona(args.persona)
    logs = Path(tempfile.mkdtemp(prefix="prd-maker-logs-"))
    print(f"raw logs (private, not for the repo): {logs}")
    try:
        if (out / "transcript.json").exists():
            run = json.loads((out / "transcript.json").read_text(encoding="utf-8"))
            prd = (out / "PRD.md").read_text(encoding="utf-8")
        else:
            run, prd = interview(persona, None if args.ref == "no-skill" else args.ref, logs, args.model or MODEL)
            if prd is not None:
                (out / "PRD.md").write_text(prd, encoding="utf-8")
            (out / "transcript.json").write_text(dump(run), encoding="utf-8")
        result = {k: v for k, v in run.items() if k not in ("messages", "delivery")} | {"run": args.run}
        if run["status"] == "ok":
            judged = judgement(persona, run, prd, logs, out / "judgement.json")
            listed = out / "questions.json"
            if not listed.exists():
                listed.write_text(dump(list_questions(run, logs)), encoding="utf-8")
            asked = json.loads(listed.read_text(encoding="utf-8"))
            result |= score(persona, run, prd, judged["answers"], asked["questions"])
            result["question_method"] = asked["question_method"]  # a saved list may be older than the prompt
            result["tokens"]["judge"] = {k: v + asked["tokens"][k] for k, v in judged["tokens"].items()}
            result["models"]["judge"] = judged["models"]
        (out / "result.json").write_text(dump(result), encoding="utf-8")
    except UsageLimit as e:
        print(f"usage limit reached: {e}", file=sys.stderr)
        return 3
    print(f"{out}: {result['status']} {result['reason']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

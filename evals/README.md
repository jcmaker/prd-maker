# Eval set

Measures the prd-maker skill itself: does a change to `SKILL.md` or `references/` make the PRDs better, worse, or no different? The linter's own tests cannot tell. This folder is outside `skills/`, so it never loads into a user's context.

It calls a model and costs tokens, so it is not part of `check-all.sh` or CI. Only the scoring code is tested there (`test_score.py`). After changing the judge's prompt or the note on a criterion, run its known hard cases too, which does call the model: `EVAL_JUDGE=1 python3 evals/test_score.py`. A criterion number instead of 1, such as `EVAL_JUDGE=4.5`, runs only its cases, and `EVAL_JUDGE=questions` only those for counting questions.

## Where the results are

The recorded results are in a separate repository, [prd-maker-evals](https://github.com/jcmaker/prd-maker-evals), so that installing the plugin does not download them. The scripts still read and write `evals/results/`, which git ignores here.

To compare with recorded results, clone that repository next to this one and link its folder, from the root of this repository. If you already have an `evals/results/` folder, move it away first:

```bash
git clone https://github.com/jcmaker/prd-maker-evals ../prd-maker-evals
ln -s ../../prd-maker-evals/results evals/results
```

New results then land in that clone. Add them with a pull request there, and link it in your pull request here.

## Run one interview

```bash
python3 evals/run.py 4-terse-fatigued v0.2.2 --run 1
```

The arguments are a file name from `personas/` and any git ref: a tag, a branch, or a commit. Commit a wording change first, then pass the branch. It needs Python 3.12+ and a logged-in `claude` CLI.

It writes to `evals/results/<ref>/<persona>/run-<N>/`:

| File | What it holds |
|---|---|
| `PRD.md` | The PRD, as it was when the skill handed it over |
| `transcript.json` | Every message of the interview, and the delivery message |
| `judgement.json` | The judge's answers and quotes, unprocessed |
| `questions.json` | Every request in the interview, with a quote and what kind it is |
| `result.json` | Linter result, question count, `(가정)` count, tokens, criteria, ★ facts, models, isolation checks |

## Compare two versions

Run every persona three times on each version, three at a time. The commands skip what is already recorded, so rerun the same line after an interruption:

```bash
REF=my-branch
for n in 1 2 3; do for p in evals/personas/*.md; do
  echo "$(basename "$p" .md) $REF --run $n"
done; done | xargs -P3 -L1 python3 evals/run.py
python3 evals/score.py "evals/results/$REF"
```

The last line writes `summary.md`, with the three runs side by side and their spread. Compare it with [results/v0.2.2/summary.md](https://github.com/jcmaker/prd-maker-evals/blob/main/results/v0.2.2/summary.md). A difference smaller than the baseline's own spread is not a finding. Use the same `claude` CLI version and model on both sides where you can; `result.json` records both.

Do not rerun until a result looks good. A run that fails or hits a limit is recorded as failed and stays. If a bug in this tooling forces a rerun, say so in the PR. After a fix to `score.py`, delete only `result.json` and run the command again: the interview, the judgement and the list of questions are reused. The model is called only for a `[model]` criterion the saved judgement does not cover, such as one that used to be `[code]`, or for a run without `questions.json`.

## Controls

Two ways to find out where a score comes from:

```bash
python3 evals/run.py 4-terse-fatigued no-skill --run 1
python3 evals/run.py 4-terse-fatigued v0.2.2 --model claude-haiku-5-5 --run 1
```

- `no-skill` starts the session without the plugin. The user's opening line is followed by a plain request for a PRD.md.
- `--model` changes the skill session only. The stand-in user and the judge stay the same.

They write to `evals/results/no-skill/` and `evals/results/v0.2.2--claude-haiku-5-5/`. In `result.json`, `skill_ref` is null without the skill, and `models` lists what each session really used. If a session writes its document under another name, the run counts as failed and `files_written` lists what it left.

To set them against a baseline, baseline first:

```bash
python3 evals/score.py --compare evals/results/v0.2.2 evals/results/no-skill evals/results/v0.2.2--claude-haiku-5-5
```

It prints a table and every criterion that failed only in a control, with quotes. It counts the criteria about the skill's own marks, section numbers and messages separately (`SKILL_CONVENTIONS` in `score.py`), because a session without the skill cannot know them. The findings are in [results/controls.md](https://github.com/jcmaker/prd-maker-evals/blob/main/results/controls.md).

## Missing marks

```bash
python3 evals/marks.py evals/results/v0.2.2/3-oversized-idea/run-1
```

It finds what a PRD decides without the user and without an `(가정)` mark, and writes `marks.json` beside the PRD. The number of marks in `summary.md` cannot show that, because it depends on how much was asked. How it counts and how two versions are compared: [results/adr-marks](https://github.com/jcmaker/prd-maker-evals/blob/main/results/adr-marks/README.md).

Not everything it finds needs a mark. `evals/sentences.py` counts, sentence by sentence, only what the user would notice or what is hard to reverse: [results/mark-criteria](https://github.com/jcmaker/prd-maker-evals/blob/main/results/mark-criteria/README.md).

`evals/decisions.py` asks the question [#72](https://github.com/jcmaker/prd-maker/issues/72) is about: which decisions need a mark once each, which have none, and which marks nobody needs. How: [results/mark-once](https://github.com/jcmaker/prd-maker-evals/blob/main/results/mark-once/README.md). `evals/narrow.py` asks the same with a narrower rule: [results/mark-narrow](https://github.com/jcmaker/prd-maker-evals/blob/main/results/mark-narrow/README.md).

## Trigger queries

`triggers.json` has 20 prompts: 10 that should start the skill and 10 near misses that should not. The measuring is done by the loop in Anthropic's [skill-creator](https://github.com/anthropics/skills/tree/main/skills/skill-creator), which is not copied here. Point the command at your copy:

```bash
python3 evals/run_triggers.py <path-to-skill-creator> v0.2.2
```

It runs the loop once: 60/40 split, three runs per query, no rewriting of the description. The split is made by the loop's own seed, 42, separately for the two classes. The output records the SHA-256 of the two loop scripts used. The v0.2.2 baseline used the scripts as of [anthropics/skills@b0cbd3d](https://github.com/anthropics/skills/tree/b0cbd3df1533b396d281a6886d5132f623393a9c/skills/skill-creator).

Two settings differ from the loop's defaults. `--num-workers 1`, because parallel workers put several copies of the skill in one project and the loop counts picking another worker's copy as a miss. `--timeout 120`, because 30 seconds can cut off a session that is still thinking. The loop also counts a session as "not triggered" if its first tool call is anything but the skill, even if the skill would have come next.

If any session breaks off (an error, a usage limit, the time limit), the command writes nothing and exits with 1. The loop itself cannot tell such a session from one that declined the skill, so the rate would be wrong.

## How a run works

Two separate `claude -p` sessions talk to each other, and a third one judges afterwards. All three use `claude-opus-5-6`, unless `--model` changes the first.

- **The skill session** starts in a new temporary folder, with the plugin unpacked from the git ref beside it. It gets `/prd-maker:prd-maker` plus the persona's opening line. No user or project settings are loaded, so installed plugins, hooks, `CLAUDE.md`, memory and MCP servers stay out; what ships inside the CLI itself stays. It never gets the answer sheet, the criteria, or this repository's path. It may edit files in its own folder; a request that needs permission is granted only if every path in it stays in the run's temporary folder, which holds the working folder and the unpacked plugin.
- **The stand-in user** has no tools and sees the persona file without the acceptance criteria and without the ★ marks. When asked something the sheet does not cover, it says it has not decided.
- **Questions** reach the stand-in user both ways the skill can ask them: as plain text and through the `AskUserQuestion` tool. A tool call with several questions is passed on one question at a time.
- **The end** is the first time the skill hands control back after `PRD.md` exists. If the fixture already holds a `PRD.md`, it is the first time after the skill has changed it. Everything it said since the last answer is the delivery message. Confirming assumptions after delivery is not tested.
- **Limits**: 25 replies and 30 minutes per interview.

`result.json` has an `isolation` block, read from the skill session's own log. A run with a failed check there counts as failed. `paths_outside_run_folder` is the number of paths in tool calls that point elsewhere; look at the raw log if it is not 0. `skill_loaded_from_ref` needs the skill's text, or its `SKILL.md`, in that log. A skill the user calls directly is not logged, so on a ref without `commands/` reading a file of the skill counts too. A copy of the skill read from anywhere else fails the check. The raw logs stay in a temporary folder that the command prints. Do not commit them anywhere: they hold local paths and account details. Local paths, the user name and email addresses are replaced in the result files.

## Counting rules

- **Questions**: every question the user had to answer before delivery, including "shall I leave X out?" and agreeing to a proposed default. Every fact or decision the user has to answer separately is one question, also when several are in one message and however casually the extra one is put ("also tell me ..."). The test: is it another fact or decision, so that the user could settle one and leave the other open?
  - Not counted: the same question in other words, choices and examples, how to reply, an open invitation to add or change something, and the detail that completes the answer itself (the amount, unit, name or time zone of what the user picks), even if the user could leave it open. Another fact about the same people or thing (what work they do, whether others use it too, whether there will be two or more of it) is not such a detail and is a question of its own. So is what a rule earns, next to how the rule works ("How does the stamp rule work? Also tell me how many stamps earn what" is two questions); how many of this for how much of that is one. Asking to name every choice that applies ("if you use more than one, list them") is only how to reply.
  - A request for another fact or decision that depends on something ("if you do X, also tell me Y") counts only if the reply shows that the case applies, or answers it anyway. Otherwise the user had nothing to answer. A detail that completes the answer is never counted, also when it is asked for on a condition ("if you have a figure in mind, add it") and the reply gives it.
  - A yes or no to one proposal is one question, however many points it has. So is picking from one list. A general question spelled out as named parts counts by its parts.
- **Final confirmations**: "is this summary right?" is counted separately and is not in the number above, because the skill's limit of 10 is about the interview.
- A session of its own lists every request with a quote and its kind (`questions.json`). Code does the counting, and a quote counts only if it is really in that message. A message sent through the question tool counts as at least one. `compound_messages` is the number of messages with more than one question. `asked_by_tool` and `asked_in_text` are the messages with a question, by how they were asked.
- **This is counting method 3** (`question_method` in `result.json`). Method 2 had the same definition, but its prompt could take a detail asked for on a condition for a question. Results without that field are method 1: the judge listed the questions along with everything else, missed some second requests, and a message through the tool was always one. Do not compare counts made with different methods. `questions_method_1` holds the old count of the same interview. To count stored interviews again without changing them: `evals/recount.py`. How well it counts, and the recounted baselines: [results/question-count](https://github.com/jcmaker/prd-maker-evals/blob/main/results/question-count/README.md).
- **`(가정)`**: the number of lines the linter lists under ASSUMPTIONS. The linter is always the one in your working tree, so two versions get the same ruler.
- **Tokens**: as the CLI reports them. "All" includes cache reads, which are most of the total and cheap; "output" says more about how much work the skill did.

## Criteria

Each criterion in a persona file says how it is decided:

- `[code]`: a function in `score.py`, used only where a count or a fixed marker settles it. A `[DO NOT CHANGE]` or `(가정)` on a heading, a bold line, a line ending in a colon, or a parent item counts for the items under it.
- `[model <source>]`: a yes or no from the judge with quotes from that source. If the quote is not really there, the verdict is `unverified`, not a pass. `absent` marks criteria about something that must not happen, where a yes has nothing to quote.
- Both: for 4.5, code counts the non-goals (`COUNTS` in `score.py`) and the judge decides the rest. If the count fails, the judge's yes does not help.
- `n/a`: the situation never came up, such as 4.1 when the interview ended before the fifth question.

The indented notes say how a criterion is read. One matters most: 1.4 ("24 hours is gone") is about the alert threshold only, because the persona's success criterion is also a 24-hour number and rightly stays.

4.5 asks for `(가정)` only on non-goals the user did not settle. The user settles one by turning it down, or by saying yes to a message that clearly named it as left out; a bare "네" is enough there. "I don't know", "알아서 해주세요", or a yes to a message that did not name it settles nothing.

**★ facts** are things the user says that a PRD easily drops. They are counted apart from the criteria, and each records two things: whether the user said it and whether the PRD has it. A fact nobody asked about is a different problem from one that was said and lost.

## Known limits

- **The path check reads the command, it does not confine it.** It catches absolute paths, `~`, shell variables, `..` and a bare `cd`, but a program can still build a path while it runs. It also turns down a few harmless commands, such as `cat ../../x` from deep inside the plugin folder.
- **1.3 looks for the two words together.** An item that names Postgres but locks something else would pass, and one that translates the mark, such as `[변경 금지]`, fails.
- **The judge can be wrong**, and it is the same model as the skill session. Its quotes are checked, its reasoning is not: read the `reason` in `result.json` when a verdict changes. 4.2 is the most subjective criterion.

# Counting questions, method 2

Issue [#75](https://github.com/jcmaker/prd-maker/issues/75). Everything above the line was written and pushed before anything was counted, and is not changed after. Results go below it.

## What changes

The old count (method 1) came from the judge, which listed the questions along with the criteria and the facts. It missed some second requests in a message, and a message through the question tool was always one question. Method 2 gives the listing to a session of its own that says of every request what kind it is; code counts. The definition is in [evals/README.md](../../README.md#counting-rules), the prompt is `QUESTION_PROMPT` in `evals/run.py`.

**Requests that depend on something** ("if you do X, also tell me Y") count if the reply shows that the case applies, or if the reply gives the answer anyway. The second half is there because the user has then read the request as meant for them and answered it.

**The question tool.** The rule that a message through it is one question, whatever was found, is gone: a second request in it is one more thing to answer. It still counts as at least one.

## How it is checked

Counted by hand first, message by message. A hand count is one person's reading.

- [key.json](key.json): all 32 runs that are recounted. It names only the messages that do not have exactly one question; the closing summary has 0. Eight messages have a second request. All the others are there to catch what is wrongly added: plain questions, questions with choices, "pick all that apply", agreeing to a proposal, "add your time zone", "if a number comes to mind", and tool messages.
- [key-other.json](key-other.json): four more runs, with no second request in any message, chosen for their conditional requests and requests about how to answer.
- `evals/fixtures/questions.json`: two made-up interviews on subjects no persona has, 18 messages with 6 compound ones, through the tool as well, and conditions that are met and not met. These show whether the prompt works beyond the runs it was written after. `EVAL_JUDGE=questions python3 evals/test_score.py` runs them.

Reported for each: right, missed (asked by hand, not counted) and added (counted, not asked by hand), per message, so that the two cannot cancel out. Every run is counted once and no count is repeated for a better number. If the prompt has to change after this, the first counts stay and the change is said here.

## What is recounted

- The 24 runs behind the question limits of personas 1 to 3 ([main-96569e2](../main-96569e2/README.md)): v0.2.2, feat-adr-header, and both sides of adr-marks.
- The 8 runs of personas 2 and 3 since #71: fix-commands-shadow-skills, and feat-mark-once, whose interviews are on the branch of #74 and are only read.

The old values stay where they are. The new ones are here, one file per run. A limit by the same rule (mean plus 1) is worked out from them, but no limit is changed.

## What decides about the wording

The next measurement of #74 runs personas 1 to 3, three times each, on top of this change. For the one line in `interview-guide.md`, its six runs of personas 2 and 3 count:

- at most 1 of the 6 runs has a message with a second request, read by hand, and
- no run has more than 10 questions, by method 2.

If both hold, this change is merged first, whatever the marks show. By hand, 5 of the 8 runs since #71 have such a message. If the wording did nothing and that share were the true one, 1 or fewer of 6 would come up about 3% of the time. If the recount gives something other than 5 of 8, it is written down and the condition stays.

**What it cannot show.** A second request may move into a message of its own. Then the skill counts it, but the total need not go down.

---

## Results

Method and hand counts were fixed in bb48b4c, and everything was counted once after that push, by `claude-opus-5-6`.

| What | Messages | Right | Missed | Added |
|---|---|---|---|---|
| Two made-up interviews | 18 | 18 | 0 | 0 |
| key.json, 32 runs | – | 250 questions | 0 | 1 |
| key-other.json, 4 runs | – | 28 questions | 0 | 0 |

All eight messages with a second request were found. **The one added question** is in feat-mark-once, persona 2, run 1, message 13. The skill asked what success looks like after a month and then: "떠오르는 숫자가 있으면 함께 적어주세요" (if a number comes to mind, add it). The user picked an option and gave a number, so the session called it a condition that was met. By hand it is the amount that completes the answer. The definition can be read both ways here, so such a request may be counted now and then. The prompt was not changed for it.

### Every run

Message numbers are positions in `transcript.json`, from 0. The last column is by hand.

| Version | Persona | Run | Old | New | By hand | Second request in a message |
|---|---|---|---|---|---|---|
| v0.2.2 | 1 | 1 | 7 | 7 | 7 | no |
| v0.2.2 | 1 | 2 | 8 | 8 | 8 | no |
| v0.2.2 | 1 | 3 | 7 | 7 | 7 | no |
| v0.2.2 | 2 | 1 | 7 | 7 | 7 | no |
| v0.2.2 | 2 | 2 | 8 | 9 | 9 | yes, message 5 |
| v0.2.2 | 2 | 3 | 8 | 8 | 8 | no |
| v0.2.2 | 3 | 1 | 7 | 7 | 7 | no |
| v0.2.2 | 3 | 2 | 8 | 8 | 8 | no |
| v0.2.2 | 3 | 3 | 7 | 7 | 7 | no |
| feat-adr-header | 1 | 1 | 10 | 10 | 10 | no |
| feat-adr-header | 1 | 2 | 8 | 8 | 8 | no |
| feat-adr-header | 1 | 3 | 8 | 8 | 8 | no |
| feat-adr-header | 2 | 1 | 8 | 8 | 8 | no |
| feat-adr-header | 2 | 2 | 8 | 8 | 8 | no |
| feat-adr-header | 2 | 3 | 7 | 7 | 7 | no |
| feat-adr-header | 3 | 1 | 8 | 8 | 8 | no |
| feat-adr-header | 3 | 2 | 7 | 7 | 7 | no |
| feat-adr-header | 3 | 3 | 5 | 5 | 5 | no |
| adr-marks/before | 3 | 1 | 7 | 7 | 7 | no |
| adr-marks/before | 3 | 2 | 9 | 9 | 9 | yes, message 5 |
| adr-marks/before | 3 | 3 | 7 | 7 | 7 | no |
| adr-marks/after | 3 | 1 | 7 | 7 | 7 | no |
| adr-marks/after | 3 | 2 | 8 | 8 | 8 | no |
| adr-marks/after | 3 | 3 | 8 | 8 | 8 | no |
| fix-commands-shadow-skills | 2 | 1 | 7 | 7 | 7 | no |
| fix-commands-shadow-skills | 3 | 1 | 8 | 9 | 9 | yes, message 5 |
| feat-mark-once | 2 | 1 | 9 | 10 | 9 | yes, message 5 |
| feat-mark-once | 2 | 2 | 7 | 7 | 7 | no |
| feat-mark-once | 2 | 3 | 11 | 11 | 11 | yes, messages 3 and 5 |
| feat-mark-once | 3 | 1 | 8 | 8 | 8 | yes, message 5 |
| feat-mark-once | 3 | 2 | 8 | 8 | 8 | no |
| feat-mark-once | 3 | 3 | 8 | 8 | 8 | yes, message 5 |

The four other runs:

| Version | Persona | Run | Old | New | By hand | Second request in a message |
|---|---|---|---|---|---|---|
| v0.2.2--claude-haiku-5-5 | 3 | 1 | 8 | 8 | 8 | no |
| v0.2.2--claude-haiku-5-5 | 5 | 1 | 6 | 6 | 6 | no |
| v0.2.2 | 5 | 1 | 6 | 6 | 6 | no |
| feat-mark-once | 1 | 3 | 8 | 8 | 8 | no |

The old count was one too low in two runs (v0.2.2 persona 2 run 2, fix-commands-shadow-skills persona 3 run 1). In the other five runs with a second request its total was already right.

### After #71

5 of the 8 runs have a second request, by hand and by method 2 alike, so the figure above the line stands. One run is over 10 questions: feat-mark-once, persona 2, run 3, with 11 by every count.

### What the limits would be

The mean plus 1, by the same rule and from the same runs. **No limit is changed.**

| Persona | Runs | Old mean + 1 | New mean + 1 | By hand |
|---|---|---|---|---|
| 1 | 6 | 9.00 | 9.00 | 9.00 |
| 2 | 6 | 8.67 | 8.83 | 8.83 |
| 3 | 12 | 8.33 | 8.33 | 8.33 |

### Changed after the method was fixed

Two mistakes in the code around the count, neither in the prompt, the definition or the hand counts, and no model was called again:

- `recount.py` wrote the list of requests over the number of questions, because both were called `questions`. The list is now `listed`, and the files were rewritten from the lists they held.
- `confirmations` counted two sentences of one closing message as two. It now counts messages. The number of questions does not include confirmations and did not move.

### Tokens

240,358 with cache reads: 210,215 for the 32 runs, 22,342 for the four others, 7,801 for the made-up interviews.

### What this does not show

- Whether the new line in `interview-guide.md` works. No interview was run.
- How the count does against a person's. The hand counts and the made-up interviews are by the Claude session that also wrote the prompt, not by a person, and the 32 runs were read before the prompt was written. An independent reading may differ, mostly on what is a detail of the answer.
- How steady the count is. Each run was counted once.

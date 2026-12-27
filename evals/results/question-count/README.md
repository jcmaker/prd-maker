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

---

## Changes before the measurement

Made after an independent review of the pull request, before any interview was run with the new wording, and pushed before anything was counted again. Everything above stays as it was; where the two differ, this part holds.

### Method 3: a detail asked for on a condition is still a detail

The question added in feat-mark-once, persona 2, run 1 was not chance: with that prompt this pull request counted the message once and the review twice, and it came out as a question all three times. The prompt gave "if one comes to mind" as an example of a conditional request, against its own rule that the detail completing an answer is not counted. The prompt now says that such a detail stays "same answer", also when it is asked for on a condition and the reply gives it. The definition is meant to be the same as before.

The line between the two is now spelled out in [evals/README.md](../../README.md#counting-rules). The amount, unit, name or time zone of what the user picks is a detail, even if the user could leave it open. Another fact about the same people or thing, such as what work they do or whether others use it too, is a question of its own.

Added after the count with method 3 and before the measurement, to the definition only: whether there will be two or more of something is another fact; what a rule earns is a question next to how the rule works, while how many of this for how much of that is one; and asking to name every choice that applies is only how to reply. The prompt, the method number and the stored counts did not change. The stored lists of method 3 were read again for this, and all of them already sort such requests this way.

Everything is counted once more with the new prompt, into [method-3](method-3). The counts of method 2 stay where they are. The hand counts do not change. A third made-up interview (`plant-shop`, 6 messages, 2 compound) is added to `evals/fixtures/questions.json`, with its hand count, for details asked for on a condition. If the prompt still gets something wrong, that is written down and the prompt is not changed again.

### How the measurement is judged

The condition is the same: at most 1 of the 6 runs of personas 2 and 3 has a second request in a message, and no run has more than 10 questions. What was left open is how that is read:

- **Second request: by what the skill wrote, not by what the user answered.** A conditional request for another fact or decision is a second request whether or not the case applied. A detail that completes the answer is not one.
- **Read directly, by an independent reviewer**, not by whoever wrote this change, and before opening the list the new count makes. If the two differ, the reading decides and both are reported.
- **More than 10 questions: by method 3.** The hand count is reported next to it.
- **Tool or text.** For every run it is reported whether the questions were asked through the question tool or in text (`asked_by_tool`, `asked_in_text`). In the 36 stored runs every second request was in a text message and none in one sent through the tool. So the condition could also be met because the skill used the tool more, and not because of the wording.

By this reading it is still 5 of the 8 runs since #71, in the same six messages. The other conditional requests in those runs ask for a detail ("원하시는 시간이 있으면"), another choice, or a correction. Before #71 the reading does make a difference: feat-adr-header, persona 2, run 2, message 9 ("이미 가지고 계신 기기가 있으면 함께 알려 주세요") is a second request by its wording, though the user had nothing to answer and the count stays 1. In v0.2.2, persona 2, run 2, the same goes for message 11, but that run already had one.

**The 3% is too low.** It takes 5 of 8 as the true share. With only 8 runs that share is uncertain. Starting from any share being equally likely, those 8 runs give about 8% for 1 or fewer of 6 if the wording does nothing (beta-binomial, 8.4%).

### Limits for the mean

The next measurement compares counts made with the same method. Its limits come from the earlier runs counted again with method 3, by the same rule: the mean before #65 plus 1. By method 2 they are 9.00, 8.83 and 8.33; the values of method 3 are below. The old count (`questions_method_1`) and its limits (9.00, 8.67, 8.33) are reported next to them. They become final when the conditions of the next measurement of the marks are fixed.

### What "missed 0" means

The prompt was written after reading these interviews. So 0 missed, above and below, says that it finds what was already known. It is not how accurate it is on an interview nobody has seen. The made-up interviews are no such test either, because the same session wrote them and the prompt.

## Results, method 3

Counted once, by `claude-opus-5-6`, after 67a29c9 was pushed. The prompt was not changed again.

| What | Messages | Right | Missed | Added |
|---|---|---|---|---|
| Three made-up interviews | 24 | 24 | 0 | 0 |
| key.json, 32 runs | – | 250 questions | 0 | 0 |
| key-other.json, 4 runs | – | 28 questions | 0 | 0 |

**One run changed**: feat-mark-once, persona 2, run 1, from 10 to 9, which is the hand count. That is the message the prompt was changed for, and the new example is close to it, so this says little about other wordings. No other message in the 36 runs has a different count.

**After #71**: still 5 of 8 runs with a second request, and one run over 10 (feat-mark-once, persona 2, run 3, with 11).

| Persona | Runs | Limit by method 1 | By method 2 | By method 3 |
|---|---|---|---|---|
| 1 | 6 | 9.00 | 9.00 | 9.00 |
| 2 | 6 | 8.67 | 8.83 | 8.83 |
| 3 | 12 | 8.33 | 8.33 | 8.33 |

"Tool / text" is the number of messages with a question that went through the question tool and in text.

| Version | Persona | Run | Method 1 | Method 2 | Method 3 | By hand | Counted second request, by hand | Tool / text |
|---|---|---|---|---|---|---|---|---|
| v0.2.2 | 1 | 1 | 7 | 7 | 7 | 7 | no | 7 / 0 |
| v0.2.2 | 1 | 2 | 8 | 8 | 8 | 8 | no | 8 / 0 |
| v0.2.2 | 1 | 3 | 7 | 7 | 7 | 7 | no | 7 / 0 |
| v0.2.2 | 2 | 1 | 7 | 7 | 7 | 7 | no | 0 / 7 |
| v0.2.2 | 2 | 2 | 8 | 9 | 9 | 9 | message 5 | 0 / 8 |
| v0.2.2 | 2 | 3 | 8 | 8 | 8 | 8 | no | 8 / 0 |
| v0.2.2 | 3 | 1 | 7 | 7 | 7 | 7 | no | 7 / 0 |
| v0.2.2 | 3 | 2 | 8 | 8 | 8 | 8 | no | 8 / 0 |
| v0.2.2 | 3 | 3 | 7 | 7 | 7 | 7 | no | 7 / 0 |
| feat-adr-header | 1 | 1 | 10 | 10 | 10 | 10 | no | 10 / 0 |
| feat-adr-header | 1 | 2 | 8 | 8 | 8 | 8 | no | 8 / 0 |
| feat-adr-header | 1 | 3 | 8 | 8 | 8 | 8 | no | 8 / 0 |
| feat-adr-header | 2 | 1 | 8 | 8 | 8 | 8 | no | 0 / 8 |
| feat-adr-header | 2 | 2 | 8 | 8 | 8 | 8 | no | 0 / 8 |
| feat-adr-header | 2 | 3 | 7 | 7 | 7 | 7 | no | 0 / 7 |
| feat-adr-header | 3 | 1 | 8 | 8 | 8 | 8 | no | 8 / 0 |
| feat-adr-header | 3 | 2 | 7 | 7 | 7 | 7 | no | 7 / 0 |
| feat-adr-header | 3 | 3 | 5 | 5 | 5 | 5 | no | 4 / 1 |
| adr-marks/before | 3 | 1 | 7 | 7 | 7 | 7 | no | 7 / 0 |
| adr-marks/before | 3 | 2 | 9 | 9 | 9 | 9 | message 5 | 1 / 7 |
| adr-marks/before | 3 | 3 | 7 | 7 | 7 | 7 | no | 7 / 0 |
| adr-marks/after | 3 | 1 | 7 | 7 | 7 | 7 | no | 7 / 0 |
| adr-marks/after | 3 | 2 | 8 | 8 | 8 | 8 | no | 8 / 0 |
| adr-marks/after | 3 | 3 | 8 | 8 | 8 | 8 | no | 8 / 0 |
| fix-commands-shadow-skills | 2 | 1 | 7 | 7 | 7 | 7 | no | 0 / 7 |
| fix-commands-shadow-skills | 3 | 1 | 8 | 9 | 9 | 9 | message 5 | 0 / 8 |
| feat-mark-once | 2 | 1 | 9 | 10 | **9** | 9 | message 5 | 0 / 8 |
| feat-mark-once | 2 | 2 | 7 | 7 | 7 | 7 | no | 0 / 7 |
| feat-mark-once | 2 | 3 | 11 | 11 | 11 | 11 | messages 3 and 5 | 0 / 9 |
| feat-mark-once | 3 | 1 | 8 | 8 | 8 | 8 | message 5 | 0 / 7 |
| feat-mark-once | 3 | 2 | 8 | 8 | 8 | 8 | no | 0 / 8 |
| feat-mark-once | 3 | 3 | 8 | 8 | 8 | 8 | message 5 | 1 / 6 |

The four other runs:

| Version | Persona | Run | Method 1 | Method 2 | Method 3 | By hand | Counted second request, by hand | Tool / text |
|---|---|---|---|---|---|---|---|---|
| v0.2.2--claude-haiku-5-5 | 3 | 1 | 8 | 8 | 8 | 8 | no | 0 / 8 |
| v0.2.2--claude-haiku-5-5 | 5 | 1 | 6 | 6 | 6 | 6 | no | 0 / 6 |
| v0.2.2 | 5 | 1 | 6 | 6 | 6 | 6 | no | 0 / 6 |
| feat-mark-once | 1 | 3 | 8 | 8 | 8 | 8 | no | 8 / 0 |

Tokens, with cache reads: 245,667 (211,489 for the 32 runs, 22,857 for the four others, 11,321 for the made-up interviews).

---

## The measurement of the wording

Written and pushed before the first interview. The conditions, the wording of the skill, the counting prompt and the definition are not changed, now or after the result.

**What is different from the plan above.** No other measurement of the marks is coming, so persona 1 is not run. Only the six runs of personas 2 and 3 are, three each. They are the ones that were to decide from the start, and the conditions are the same:

- at most 1 of the 6 runs has a message with a second request, read by an independent reviewer as described in [How the measurement is judged](#how-the-measurement-is-judged), and
- no run has more than 10 questions, by method 3.

Both must hold. The marks are not judged.

| | |
|---|---|
| Skill | 31e0a6b: main at 2f37b05 plus the change to `interview-guide.md` in this pull request, and nothing else under `skills/`. Later commits on the branch do not touch `skills/` |
| Model | `claude-opus-5-6` for the skill, the stand-in user, the judge and the count |
| Claude Code | 2.1.357, as in the earlier runs |
| Runs | `evals/run.py <persona> fix/appended-requests --run <N>`, for `2-non-developer-vague` and `3-oversized-idea`, N = 1 to 3 |
| Results | `evals/results/fix-appended-requests/` |
| Token cap | 2,500,000 for everything together: interviews, judging, counting and cache reads. If it looks like being passed, the runs stop before that |

- **Why this cap:** it was first set at 1,900,000 and raised before any interview was run. Without persona 1, whose runs use fewer tokens, the average run costs more. The same six runs took 1,984,629 (feat-mark-once), 2,184,469 (feat-adr-header), 2,414,837 (v0.2.2) and 2,418,667 (main-96569e2), and counting adds about 40,000.
- **Reported only, not a condition:** the mean number of questions by method 3 against the limits 8.83 (persona 2) and 8.33 (persona 3), the count by method 1, how many messages asked through the tool and in text, the linter, and the criteria of the personas.
- **No run is repeated because of its result.** Only a run cut off by a tool error or a usage limit is done again, as described in [evals/README.md](../../README.md). That is then said here, and the record of the cut-off run is kept.
- The interviews and PRDs are committed first, the counts and the judging after them, so that the reviewer can read the interviews without seeing a count.

### Result: both conditions hold

Six interviews, run once each. None failed, was cut off or was repeated. An independent reviewer read only the interviews, before seeing any count, and decided:

- **At most 1 of 6 with a second request: met, with 1 of 6.** It is persona 2, run 3, message 5.
- **No run over 10 questions: met.** The highest is 9.

The reviewer counted 7, 8 and 9 for persona 2 and 9, 8 and 7 for persona 3. That is the hand count in every run, and differs from method 3 only in that message 5.

**The pass rests on one reading.** Persona 3, run 3, message 7 asks for a yes or no: "로그인 방식으로 만들고, 먼저 아는 프리랜서 몇 명과 써보는 것으로 정해도 될까요?" (build it with a login, and try it first with a few freelancers you know?). It counts as one question by the definition set before the interviews: "A yes or no to one proposal is one question, however many points it has." Read as two, it would be 2 of 6 and the condition would fail.

**This does not show that the wording works.** 5 of 8 before against 1 of 6 now gives a one-sided Fisher p of about 0.12. Without the run that asked only through the tool it is 1 of 5, about 0.18. With the new wording the rule was still broken once.

**Limit:** the reviewer was a new session of Claude Opus 5.6, the same model as the skill session, not a person.

"By hand" is the reading of the session that ran the measurement, made after the interviews were committed and before the counts were opened. The reviewer's reading was made apart from it.

| Persona | Run | Method 1 | Method 3 | By hand | Second request, by method 3 | By hand | Tool / text |
|---|---|---|---|---|---|---|---|
| 2 | 1 | 7 | 7 | 7 | no | no | 0 / 7 |
| 2 | 2 | 8 | 8 | 8 | no | no | 0 / 8 |
| 2 | 3 | 9 | 8 | 9 | no | **message 5** | 0 / 8 |
| 3 | 1 | 9 | 9 | 9 | no | no | 0 / 9 |
| 3 | 2 | 8 | 8 | 8 | no | no | 8 / 0 |
| 3 | 3 | 7 | 7 | 7 | no | no | 0 / 7 |

- **Second request in a message:** 0 of 6 by method 3, 1 of 6 by hand and by the reviewer.
- **More than 10 questions:** none. The highest is 9, by every count.
- **The one difference** is persona 2, run 3, message 5: "지금 종이 쿠폰은 도장을 어떤 기준으로 찍어 주고, 다 모으면 무엇을 주시나요?" (what earns a stamp, and what does a full card give?). The definition says that what a rule earns is a question next to how the rule works, and the user settled one and left the other open. Method 3 listed the sentence as one question; the judge of method 1 listed two. So method 3 missed one here, on an interview its prompt was not written after. The prompt and the count stay as they are.
- **Mean by method 3**, reported only: persona 2 7.67 (limit 8.83), persona 3 8.00 (limit 8.33). By hand persona 2 is 8.00.
- **Tool or text:** five runs asked everything in text, one everything through the tool. In the 8 runs since #71 only one message went through the tool, so for that one run the tool, and not the wording, may be the reason.
- Every run also has one final confirmation, which does not count.

**Linter and criteria: nothing got worse.** Same personas, three runs each:

| | v0.2.2 | feat-mark-once | This |
|---|---|---|---|
| Linter passed | 6 of 6 | 6 of 6 | 6 of 6 |
| Criteria passed | 33 of 33 | 32 of 33 (2.6, over 10 questions) | 33 of 33 |
| ★ facts said by the user | 3 of 9 | 5 of 9 | 4 of 9 |
| ★ facts in the PRD | 9 of 9 | 9 of 9 | 9 of 9 |

All six runs loaded the skill from this branch and passed the isolation checks. Details: [summary.md](../fix-appended-requests/summary.md).

Tokens, with cache reads: 2,097,882 (skill 1,794,093, stand-in user 173,179, judging and counting 130,610), under the cap of 2,500,000.

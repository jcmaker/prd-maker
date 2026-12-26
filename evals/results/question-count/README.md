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

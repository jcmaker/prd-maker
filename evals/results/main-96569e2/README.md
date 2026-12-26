# Does `main` show the same thing without #67?

Written and committed before the runs it judges, and not changed after them. Results go below the line at the end.

The six runs on the #67 branch failed the regression check: persona 2 missed criterion 2.3, and personas 2 and 3 got 9 questions against a limit of 8. That record and [the way it was judged](../fix-advisory-wording/README.md) stay as they are. This is an added check, not a new verdict on them.

The sentence #67 changes only acts after the linter has given an advisory, and none of those sessions saw one. If `main`, which does not have the sentence, shows the same thing, #67 is not the cause.

**What is run.** Personas 2 and 3, three times each, with the skill of `main` at `96569e2` (#65 merged, #67 not). All sessions `claude-opus-5-6`, everything else as before. Nothing is run on the #67 branch.

**A new limit for questions.** The limit of 8 was meant to be the highest stored count, but adr-marks was left out when it was set, and persona 3 has a run with 9 questions there. A highest count also gets stricter or looser with the number of runs behind it. Instead:

- **Fail**: a run with more than 10 questions, the number the skill promises.
- **Warning**: a persona's mean is more than 1 above its mean before #65.

Question counts before #65:

| Persona | v0.2.2 | feat-adr-header | adr-marks, before | adr-marks, after | Mean | Warning above |
|---|---|---|---|---|---|---|
| 1 | 7, 8, 7 | 10, 8, 8 | – | – | 8.00 (6 runs) | 9.00 |
| 2 | 7, 8, 8 | 8, 8, 7 | – | – | 7.67 (6 runs) | 8.67 |
| 3 | 7, 8, 7 | 8, 7, 5 | 7, 9, 7 | 7, 8, 8 | 7.33 (12 runs) | 8.33 |
| 4 | 5, 5, 5 | 5, 5, 5 | – | – | 5.00 (6 runs) | 6.00 |
| 5 | 6, 5, 6 | 6, 5, 5 | – | – | 5.50 (6 runs) | 6.50 |

**2.3** is read run by run, as pass or fail.

**The rule.** The first line that applies decides:

1. 2.3 fails in 2 or 3 of the 3 runs of persona 2: this may be a regression from #65. Stop and report; #67 stays a draft.
2. Any of the six runs has 9 or more questions, or 2.3 fails once: #67 is taken not to be the cause. #67 becomes ready for review.
3. Neither happens in any of the six runs: the #67 side needs six runs too. They are not started; report, and #67 stays a draft.

If only one of the two shows up, line 2 still applies, and it is said which one did not. The new question limit is reported for these runs and does not change which line applies. A failed run is recorded, not replaced; only a bug in the tooling allows a rerun, with the reason given.

---

## Results

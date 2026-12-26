# Was the 2.3 failure on the #67 branch chance?

Written and committed before the runs it judges, and not changed after them. Results go below the line at the end.

[The six runs on `main`](../main-96569e2/README.md) were clean, so the #67 side had to be looked at again. What is left open is the one failure of 2.3 in persona 2. Persona 3 is not run: its 9 questions are not a fail under the corrected limit, and its mean on `main` is inside the warning limit. The earlier rules and records stay as they are.

**A correction.** Both earlier records argue that the changed sentence only acts when the linter gives an advisory. That is not certain. The sentence is in Step 4, and so is the semantic review that should catch a technical decision without a reason (rule 5 in `quality-rules.md`). The hypothesis to test: even without an advisory, "leave text unchanged only where … the text is intended" may make the skill correct less in its own review.

**What is run.** Persona 2, three times, with the skill as it is on this branch (the wording has not changed since `d10f4ec`). Same conditions as the runs on `main`: all sessions `claude-opus-5-6`, everything else as before.

**The rule.**

- **Pass**: 2.3 passes in all three new runs, no run has more than 10 questions, and the mean of the three is at most 8.67, which is 1 above the mean before #65 (7.67). The earlier failure is then taken as chance, and #67 becomes ready for review.
- **Fail**: anything else, that is, 2.3 fails even once, a run has more than 10 questions, or the mean is above 8.67. #67 stays a draft.

A run that breaks off is recorded, not replaced, and counts as a fail. Only a bug in the tooling allows a rerun, with the reason given.

**Also read, not part of the rule.** From the session logs: for each run that failed 2.3, the earlier one included, how the Step 4 review went, meaning whether it read `quality-rules.md`, noticed the decision without a reason, started to add one, or never looked. For each run that passed, whether the reasons were in the first draft or were added in Step 4.

Three passes cannot rule out a small effect: if the wording made 2.3 fail one time in four, three passes in a row would still happen about 4 times in 10.

---

## Results

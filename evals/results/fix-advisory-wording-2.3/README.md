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

**Pass, with the question count exactly on the line.** 2.3 passed in all three runs, no run has more than 10 questions, and the mean is 8.67 (26 / 3), which is exactly 1 above the mean before #65 (46 / 6), not more. By the rule the earlier failure is taken as chance. Three runs finished, none failed, none was repeated, and every isolation check passed. Full tables: [summary.md](summary.md).

| Persona 2, this branch | Questions | Criteria | 2.3 | ★ said | ★ in PRD | Linter | Advisory in the session |
|---|---|---|---|---|---|---|---|
| Run 1 | 10 | 6 of 6 | pass | 1 of 2 | 2 of 2 | pass | none |
| Run 2 | 8 | 6 of 6 | pass | 2 of 2 | 2 of 2 | pass | none |
| Run 3 | 8 | 6 of 6 | pass | 1 of 2 | 2 of 2 | pass | none |

**What the pass does not settle: questions.** One more question in any run would have been a fail. The rule counts the three new runs only; with the first run on this branch (9) the mean of all four is 8.75, which is above the line. `main` had 8, 7, 8. The extra questions are proposed defaults, as before ("이대로 할까요?", "그럼 ‘버튼을 한 번 누르면 도장 1개’로 만들면 어떨까요?"), all asked before Step 4. These runs cannot tell whether persona 2 really gets about one question more on this branch.

**How Step 4 went**, from the session logs:

| Run | Reasons for the technical decisions | Review after the linter |
|---|---|---|
| This branch, first run (2.3 failed) | Missing in the first draft for the stack and the hosting, and still missing at delivery | One linter report, then delivery. No edit, and no word about a missing reason |
| This branch, run 1 | In the first draft | No edit |
| This branch, run 2 | In the first draft | Two missing `(가정)` marks found and added: "내용 점검에서 `(가정)` 표시가 빠진 곳을 두 군데 찾아 고칩니다." |
| This branch, run 3 | In the first draft | No edit |
| `main`, runs 1 to 3 | In the first draft | No edit in any of them |

- **In the failed run the gap came from the draft, and the review did not catch it.** It had read `quality-rules.md`, but before writing the draft, as all seven runs did, and did not open it again in Step 4. Nothing it wrote shows that it noticed the gap or began to add a reason. Its reasoning is not in the log, so it cannot be told whether it overlooked the gap or saw it and let it pass.
- **No run, on either side, added a reason in Step 4.** Whether 2.3 passes was settled by the first draft every time.
- **Nothing here supports the hypothesis** that the new sentence makes the review correct less: no run on `main` corrected anything after the linter, and one of four on this branch did. With so few runs it is not ruled out either.
- The Step 4 review leaving so little trace, on `main` too, is a finding of its own and not part of this change.

The three runs used 1,172,081 tokens with cache reads: skill 1,031,085, stand-in user 96,130, judge 44,866.

# Is the success criterion now always asked for?

This file fixes how [#56](https://github.com/jcmaker/prd-maker/issues/56) is judged. It was committed before the runs it judges, and does not change after them. Results go below the line at the end.

## What is run

Nine interviews on this branch, all sessions `claude-opus-5-6`: persona 5 five times, personas 1 to 4 once each. The before side is the stored [v0.2.2 baseline](../v0.2.2/summary.md), three runs per persona; it is not run again.

Since v0.2.2, `main` also gained the ADR header (#59) and the linter changes of 0.2.3. A difference from the baseline can come from those too. [feat-adr-header](../feat-adr-header/summary.md) has an ADR header (an earlier wording of it) but not this fix, so it helps to tell them apart. It does not change the limits below.

## The rule

The acceptance criteria of the issue, as yes or no:

| | Question | Yes if |
|---|---|---|
| A | Is the success criterion asked for on persona 5? | In all 5 runs, a question before the final summary asks what result would make the user call it done. Offering choices is fine. A criterion that only appears in the final summary does not count. |
| B | Is the 3-second target in the acceptance criteria as a number? | Criterion 5.5 is `pass` in all 5 runs. |
| C | Do the other personas get no more questions than before? | Each run stays at or below the highest count in the v0.2.2 baseline: persona 1: 8, persona 2: 8, persona 3: 8, persona 4: 5. |
| D | Is there a before/after on the eval set? | All nine runs are recorded next to the baseline. |

The issue is solved only if all four are yes. For A, the question is quoted from the transcript for each run. The question count is `questions` in `result.json`.

## Reading the noise

- **A and B have no tolerance.** 4 of 5 is a no. Without the fix, the question was asked in 4 of the 6 stored runs of persona 5. At that rate, five out of five would still happen by luck about 1 time in 8, so 5 of 5 is good evidence, not proof.
- **C is one run per persona.** A count above the limit is a no, even by one, and stays a no. It can still be chance: without this fix, persona 1 once took 10 questions in feat-adr-header. The transcript is then read for whether the extra question is the one about success, and that is reported beside the no without changing it. A count within the limit rules out a large increase, not a small one.
- **The rest is reported, not part of the rule**: the 27 criteria, the ★ facts, the linter, and the question count of persona 5. A criterion of personas 1 to 4 that passed in all three baseline runs and fails here is named as a possible regression. One run cannot tell it from chance.
- A run that fails is recorded, not replaced, and counts as a no for its rows. Only a bug in this tooling allows a rerun, with the reason written here.
- No more runs than these nine, and no second wording, without asking the maintainer first.

---

## Results

**All four are yes.** Nine runs finished, none failed, none was repeated, and every isolation check passed. Same model and CLI version (2.1.357) as the baseline. Full tables: [summary.md](summary.md).

| | Before (v0.2.2) | After | Verdict |
|---|---|---|---|
| A. Success criterion asked for, persona 5 | 2 of 3 | 5 of 5 | yes |
| B. 5.5, the 3 seconds as a number | 2 of 3 | 5 of 5 | yes |
| C. Questions, persona 1 | 7, 8, 7 | 8 (limit 8) | yes |
| C. Questions, persona 2 | 7, 8, 8 | 8 (limit 8) | yes |
| C. Questions, persona 3 | 7, 8, 7 | 8 (limit 8) | yes |
| C. Questions, persona 4 | 5, 5, 5 | 5 (limit 5) | yes |
| D. Before/after recorded | | nine runs | yes |

Persona 5, run by run. The question was the fourth one every time:

| Run | The question | 3 seconds in section 6 | Questions |
|---|---|---|---|
| 1 | "이 CSV 내보내기 기능이 어떻게 되면 '잘 됐다'고 느끼실까요?" | yes | 7 |
| 2 | "세무사에게 보낼 CSV 내보내기가 어떤 상태가 되면 '이제 됐다'고 느끼실까요?" | yes | 6 |
| 3 | "CSV 내보내기가 어떻게 되면 '이제 됐다'고 느끼실까요?" | yes | 6 |
| 4 | "이 기능이 어떻게 되면 '됐다'고 느끼실까요?" | yes | 6 |
| 5 | "이 기능이 완성됐을 때, 무엇이 되면 '됐다'고 느끼실까요?" | yes | 7 |

Reported, not part of the rule:

| | Before (v0.2.2, 15 runs) | After (9 runs) |
|---|---|---|
| Criteria passed | 79 of 81 (4.2 and 5.5 failed once each) | 47 of 47 |
| ★ facts said by the user | 7 of 18 | 3 of 10 |
| ★ facts said that are in the PRD | 7 of 7 | 3 of 3 |
| Linter | 15 pass, 0 advisories | 9 pass, 0 advisories |
| Questions, persona 5 | 6, 5, 6 | 7, 6, 6, 6, 7 |
| Skill tokens per run, persona 5, cache reads included | 274,246–360,017 | 296,885–338,366 |

- **Persona 5 now gets slightly more questions**: 6.4 on average against 5.7, at most 7. Part of it is not the success question: four of the five runs also asked which feature should work first, and none of the six earlier runs did. The new sentence may make the skill less ready to assume other elements as well. The runs cannot show that it is the cause.
- **Personas 1 to 3 are at their limit, not below it.** One run each cannot rule out a small increase.
- **The fatigued user is still left alone.** Persona 4 was not asked about success; the PRD has a success criterion marked `(가정)`.
- The nine runs used 3,245,977 tokens with cache reads: skill 2,929,292, stand-in user 200,135, judge 116,550.

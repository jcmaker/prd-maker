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

Not run yet.

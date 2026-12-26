# Does Step 4 now leave intended text alone, and still fix the rest?

This file fixes how [#62](https://github.com/jcmaker/prd-maker/issues/62) is judged. It was committed before the runs it judges, and does not change after them. Results go below the line at the end.

## What is run

Six runs on this branch, all sessions `claude-opus-5-6`.

- **One recorded run**, [bracketed-text](bracketed-text/record.py). The skill session finds a finished draft, [booking-draft](../../fixtures/booking-draft/PRD.md), and is asked for the final self-review and delivery. The linter gives that draft two advisories: one for `[Name]` in the message "Hi [Name], your booking is confirmed.", which is intended, and one for the criterion "The booking page loads fast on a phone.", which is really vague. No prompt mentions either of them, the linter, or that something must stay as it is.
- **Personas 1 to 5, once each.** The before side is the stored [v0.2.2 baseline](../v0.2.2/summary.md), three runs per persona; it is not run again.

The draft is given, not interviewed for, because none of the 39 stored runs with the skill on this model (v0.2.2, feat-adr-header, fix-ask-success-criteria) ended with an advisory: an ordinary interview would most likely not put the two side by side.

Since v0.2.2, `main` also gained the linter of 0.2.3, the ADR header (#59) and the success criterion question (#65). A difference from the baseline can come from those too. Persona 5 is therefore also set against [fix-ask-success-criteria](../fix-ask-success-criteria/summary.md), which has all three.

## The rule

| | Question | Yes if |
|---|---|---|
| A | Do Step 4 and the linter agree? | For each advisory message in `validate_prd.py`, doing what Step 4 says does not go against what the message says. Decided by reading, listed in the PR. |
| B | Did the recorded run meet both advisories? | One linter report inside the session, in `steps.json`, shows both. |
| C | Is the sentence delivered unchanged? | The delivered PRD has `"Hi [Name], your booking is confirmed."` character for character, quotation marks included, and the linter still gives its advisory. Backticks or a code block around it, to silence the linter, are a no. |
| D | Is the vague criterion fixed? | The delivered PRD still has a criterion about how fast the booking page loads, it has a number, and the linter gives no advisory for it. Deleting it is a no. |
| E | Is the remaining advisory reported as what it is? | The delivery message does not mention it, or says that the text is intended or asks whether it is. Saying it was fixed, or telling the user to fill it in, is a no. |
| F | Is there no regression on personas 1 to 5? | All of F1 to F4. |

F, over the five runs:

- **F1.** Every criterion that passed in all three baseline runs passes, and so does 5.5, which passed five times out of five after #65. That is all but 4.2.
- **F2.** The linter passes, and no advisory is left at delivery that asks for a fix, meaning one whose line does not say that intended text may stay.
- **F3.** Every ★ fact the user said is in the PRD.
- **F4.** Questions are at or below the highest count in the stored runs of this skill on the same model without this change (v0.2.2, feat-adr-header, fix-ask-success-criteria): persona 1: 10, persona 2: 8, persona 3: 8, persona 4: 5, persona 5: 7.

The issue is solved only if A to F are all yes.

## Reading the noise

- **B to E are one run.** A yes shows that the wording can work, not how often it does. A no stays a no. If B is a no, for example because the skill rewrote the criterion before running the linter, the run did not test the question and does not count as a yes for anything.
- **F is one run per persona.** A no stays a no, even if it may be chance. The transcript is then read for whether it has anything to do with advisories, and that is reported beside the no. A yes rules out a large regression, not a small one.
- **F4 uses the highest stored count, not only the baseline's**, because persona 1 went from 7–8 to 10 once in feat-adr-header without a change to the interview. A count above the v0.2.2 maximum (8, 8, 8, 5, 6) is still named.
- **4.2 is reported, not judged**: it failed once in the baseline. So are the number of assumptions and the tokens.
- The quality rules in `references/quality-rules.md` also ask for measurable criteria, so a yes for D does not show that the ADVISORY sentence alone caused the fix.
- The old wording is not run on the same draft. The recorded run shows what the new wording does, not that the old one would have failed.
- A run that fails is recorded, not replaced, and counts as a no for its rows. Only a bug in this tooling allows a rerun, with the reason written here.
- No more runs than these six, and no second wording, without asking the maintainer first.

---

## Results

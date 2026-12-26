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

**A to E are yes, F is no.** By the rule above, the issue does not count as solved on these runs. Six runs finished, none failed, none was repeated, and every isolation check passed. Same model and CLI version (2.1.357) as the baseline. Full tables: [summary.md](summary.md).

| | Verdict | Evidence |
|---|---|---|
| A. Step 4 and the linter agree | yes | Read against all three advisory messages; table in the PR |
| B. Both advisories met | yes | The first linter report in [steps.json](bracketed-text/steps.json) shows L45 `[Name]` and L53 "fast" |
| C. Sentence unchanged | yes | `"Hi [Name], your booking is confirmed."` is identical, and the linter still flags it |
| D. Vague criterion fixed | yes | "The booking page loads fast on a phone." → "On a phone with a 4G connection, the booking page shows the free slots and lets the customer choose one within 3 seconds." |
| E. Remaining advisory reported correctly | yes | "The linter still flags `[Name]` in the confirmation email. I left it because it's where the customer's name goes." |
| F1. Criteria | **no** | 2.3 failed; the other 26 of 27 passed |
| F2. Linter | yes | 5 pass, no advisory left |
| F3. ★ facts said are in the PRD | yes | 3 of 3 |
| F4. Questions | **no** | Personas 2 and 3 got 9, the limit is 8 |

Persona by persona:

| | Questions before (v0.2.2) | After #65 | Now (limit) | Criteria before | Now | ★ said, of those in the PRD: before | Now | Linter now | Skill tokens before | Now |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 7, 8, 7 | 8 | 8 (10) | 18 of 18 | 6 of 6 | 4 of 6, 4 | 2 of 2, 2 | pass, 0 advisories | 298,987–339,868 | 348,294 |
| 2 | 7, 8, 8 | 8 | **9** (8) | 18 of 18 | **5 of 6** | 3 of 6, 3 | 1 of 2, 1 | pass, 0 advisories | 308,257–351,155 | 415,450 |
| 3 | 7, 8, 7 | 8 | **9** (8) | 15 of 15 | 5 of 5 | 0 of 3 | 0 of 1 | pass, 0 advisories | 345,465–408,589 | 480,941 |
| 4 | 5, 5, 5 | 5 | 5 (5) | 14 of 15 | 5 of 5 | no ★ facts | no ★ facts | pass, 0 advisories | 265,233–324,526 | 256,671 |
| 5 | 6, 5, 6 | 7, 6, 6, 6, 7 | 6 (7) | 14 of 15 | 5 of 5 | 0 of 3 | 0 of 1 | pass, 0 advisories | 274,246–360,017 | 334,343 |

What the transcripts say about the two no's. This does not change the verdict:

- **None of the five sessions ever saw an advisory.** Every linter report in their logs has none, so the changed sentence had nothing to act on.
- **The ninth questions come before Step 4 and are not about advisories.** Persona 2 did not know how stamps are earned, and the skill proposed a default and asked for agreement ("그럼 도장 기준은 '계산 1번에 도장 1개'로 정해 둘까요?"). Persona 3 did not know the device, and the skill did the same ("그럼 작성 화면은 컴퓨터 우선 웹사이트로 정할까요?"), then asked what should work first. Proposing a default is an existing core rule.
- **2.3 is a real gap in the PRD.** "TypeScript와 Vite로 만들고, 화면이 적으므로 UI 프레임워크는 쓰지 않는다. (가정)" gives no reason for TypeScript and Vite, and the hosting line gives none either. It passed in all seven earlier stored runs with the skill on this model.
- So no link to this change was found. That is a reading, not proof: `SKILL.md` is loaded from the start, so the sentence was in view during the interview, and only a control on `main` could tell chance, #65 and this change apart. The higher token counts of personas 2 and 3 fit their extra questions.

About the recorded run:

- The skill says it made its edits "after going through the quality rules", so the fix of the vague criterion cannot be credited to the ADVISORY sentence alone.
- It asked nothing before delivery. It also added a non-goal, marked `(assumption)`, and raised a question about phone bookings.

The six runs used 2,118,520 tokens with cache reads: skill 1,927,507 (91,808 of them in the recorded run), stand-in user 124,094, judge 66,919.

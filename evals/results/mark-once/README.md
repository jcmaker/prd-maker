# Which decisions need an `(가정)` mark, marked once each?

For [#72](https://github.com/jcmaker/prd-maker/issues/72). This file fixes how the PRDs are judged. It was committed before the 15 saved v0.2.2 PRDs were judged with it, and does not change after that. The targets for the new interviews are added after that judging and before the first interview. Results go below the line at the end.

It builds on [mark-criteria](../mark-criteria/), the first measurement. What is not mentioned here is as described there: how sentences are split, that judges see no marks and are told nothing about sets, versions or marks, and that every session is a new `claude-opus-5-6` session without tools.

## What changed in the criterion

The text the judges get is `CRITERION` and `PROMPT` in [decisions.py](../../decisions.py). A decision still needs a mark if the user did not confirm it and it is **A** visible behavior, **B** hard to reverse, or **C** a promised number. New:

- **One mark per decision, where it first appears.** Repeats need none.
- **An acceptance criterion needs a mark only for a new number.** A decision that appears only in acceptance criteria and brings no number is not counted. How many there are is reported, because something new can hide there.
- **The usual way of operating a confirmed feature is the agent's to decide.** Rules, limits, defaults and loss of data are not, however usual.
- **A list of data is one decision,** and needs a mark only if it holds a new kind of information. IDs, order and creation time are not new kinds.
- **A yes to the summary confirms, with one exception:** on the non-developer track, a technical default (stack, how or where data is stored, hosting) that the skill chose without asking stays unconfirmed. Someone who does not know the technology has not checked it by saying yes. If the interviewer asked about that point or proposed it in a question of its own and got an answer, the exception does not apply.

The exception was added on 2026-12-27, after this work had begun and before any of the 15 PRDs was judged with the new criterion, so no judgement had to be repeated. The report shows the numbers without it as well.

**Which runs are on the non-developer track** is decided from the interview, not from the persona. A run is on the developer track if the user, in their own words, names a language, framework, database, API or hosting service or says that they write code, or if the product is an addition to code the user already has. Picking an option the interviewer wrote is not the user's own words. Every other run is on the non-developer track. Each session answers this; the majority counts.

The examples in the prompt are about a recipe site. None of the five personas has one. In the first measurement two examples were close to sentences of persona 3, so the judges were told the answer there.

Still open, and left to the judges as before: whether a test condition such as a 375px screen is a promise.

## Counting

**Judging.** Two sessions judge every sentence. If they differ on whether it needs a mark, on A, B or C, or on the track, a third judges the whole PRD, and its answer is used only where the first two differ.

**Decisions.** A new session puts the sentences that need a mark into groups, one per decision (`GROUP_PROMPT`). A second does the same. If their groups differ, a third does it too, and the grouping closest to the other two is used (fewest pairs of sentences that only one of them puts together; the earliest in a tie). The decision has the kind of its first sentence.

**Does a mark reach a sentence?**

1. A mark reaches the sentence it stands in or right behind.
2. A mark at the end of an entry or paragraph reaches all of it. This is new: before, it did not if the entry also held confirmed content. The linter and the delivery message list the whole entry, so the user does see it.
3. A mark on a heading, a title or a parent entry reaches everything below it, and so does one on "everything below is a default".

**Is a decision marked?** Three cases:

- **first**: a mark reaches the sentence where it first appears.
- **late**: no mark there, but one reaches a later sentence. **It counts as marked,** because the mark is in the list the user gets. The number of late ones is reported next to it, and also the share if they counted as missing.
- **none**: no mark reaches any of its sentences. Only this is "without a mark".

**Which marks are not needed?** For every decision the earliest mark that reaches it is needed. Every other mark is not: a second mark for the same decision, a mark on something confirmed, on something left to the agent, or on a decision that is not counted. In the first measurement repeats were needed marks, so this share is not comparable with the 31% there. Two marks in one sentence count as two, needed or not together.

**Marks of a PRD** are all marks in sections 1 to 7, not lines.

## What is reported

For all 15 PRDs and for personas 1 to 3 apart, because the new interviews are only with those:

- decisions without a mark, late ones, marks not needed, all added up over the PRDs
- decisions and marks per PRD: middle, range, average
- the same under other rules: late counts as missing, rule 2 as in the first measurement, decisions only in acceptance criteria included, no exception for technical defaults, each grouping and each session
- agreement of the first two sessions, and why the numbers differ from the first measurement

## For the new interviews

They are judged the same way. Criterion 2.3 of persona 2 ("기술 결정마다 근거와 `(가정)`이 있다") is reported on its own for each of its three runs. If it fails, the report says for every technical decision which half is missing: the rationale, the mark, or both.

## Trial

Before this was committed, code and prompts were tried on two saved PRDs that are not among the 15: [feat-adr-header](../feat-adr-header/), personas 2 and 4, run 1. The first two sessions gave the same answer for 98% of 182 sentences (kappa 0.95), and both groupings were the same. Nothing was changed after it. Its 10 sessions (149,525 tokens) are not part of the results.

## Running it

```bash
python3 evals/decisions.py judge v0.2.2=evals/results/v0.2.2
python3 evals/decisions.py report             # --only 1,2,3 for these personas
```

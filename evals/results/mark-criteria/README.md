# Which sentences need an `(가정)` mark, and how many lack one?

This file fixes the method. It was committed before the 21 PRDs were judged, and does not change after that. Results go below the line at the end.

## Why

The count in [adr-marks](../adr-marks/) found about 37% of the items the user did not settle without a mark. It counted every detail. Marking all of them would put more than 40 assumptions in one PRD, which nobody can review. So this measurement starts from a criterion for what needs a mark at all, and counts again. It only measures: the skill's wording is not changed here, and no interview is run.

## What is measured

The 21 saved PRDs with their interviews, unchanged:

- **v0.2.2**: 5 personas, 3 runs each
- **adr-marks-before**: persona 3, 3 runs with `main` at `1ac370b`
- **adr-marks-after**: persona 3, 3 runs with the skill that has the ADR wording

The sets are reported apart and never added up into one share.

## The criterion

The text the judges get is `CRITERION` in [sentences.py](../../sentences.py), word for word as it was drafted, without the paragraph on where a mark must stand (code decides that, and the judges must not think about marks being there). In short: a sentence needs a mark if the user did not confirm it and it is one of

- **A**: behavior the user can see
- **B**: a decision that is hard to reverse
- **C**: a promise in numbers, in success metrics and acceptance criteria

Details the user does not see and that are easy to change, and what follows directly from the user's words, need none.

## Splitting into sentences

Code does this (`parse()` and `split()`).

- Counted: every sentence of sections 1 to 7, also in goal lines and acceptance criteria. The criterion names acceptance criteria for C.
- Not counted: the document header, headings, group titles (a line that is all bold, or ends in a colon), code blocks, table rules. They are shown to the judge without a number.
- A list entry, a nested list entry, a table row or a paragraph is one **item**. An item is cut after `.`, `!` or `?` followed by a space. A full stop in backticks, quotes or parentheses, or in "e.g.", does not cut.
- An entry without a full stop is one sentence. So is a line with a dash and its reason.
- A rest that is only a mark, a tag such as `[변경 금지]`, or something in parentheses belongs to the sentence before it.
- **A sentence with several decisions is one sentence.** It needs a mark if any unconfirmed decision in it does.

## What a mark covers

Code does this too (`cover()`); no judge sees a mark or is told whether one is there. Only `(가정)`, `(assumption)` and forms such as `(가정: 날짜의 의미)` are marks. Words such as "아직 정하지 않았다" or a title such as "기본값으로 정한 결정" are not.

1. A mark covers **the sentence it stands in or right behind**.
2. A mark **at the end of an item** covers the whole item, but only if nothing in the item is confirmed by the user. If confirmed and unconfirmed sentences are mixed, it covers only its own sentence. Sentences that decide nothing do not make an item mixed.
3. A mark on **a heading, a group title, or a parent entry** covers everything below it, up to the next heading of the same or a higher level, the next title or paragraph, or the next entry of the parent's level.
4. A paragraph with a mark that says **all or the remaining details below** are defaults covers the rest of its section.

The criterion does not settle 3 and 4. A mark far from the sentence is taken as a mark here, which is the lenient reading; the strict one (only rule 1) is reported next to it.

## Judging

Each session is a new `claude-opus-5-6` session without tools. It gets the criterion, one interview, and the PRD as numbered sentences with all marks taken out and without the document header, which would give away the ADR version. It is not told which set or run the PRD is from, that there are versions, or that some sentences carry marks. The interview itself is unchanged, so it still has the places where the interviewer talks about assumptions. The prompt is `PROMPT` in [sentences.py](../../sentences.py).

For every sentence it answers two things apart:

- `settled`: open, agreed_as_assumption, agreed, said, follows, or none (decides nothing)
- `kind`: A, B, C, free (the agent's to decide), or none

**A sentence needs a mark if it is `open` and A, B or C.** The session also names the decision, gives a one-sentence reason, and quotes the message that confirms it.

What the criterion leaves open was set as simply as possible:

- **Several kinds fit: C, then B, then A.** C is the narrowest and A the widest. C is only for a number the product has to reach, in a success metric or acceptance criterion. A number that is a rule or limit ("30일 뒤 만료") is A, as in the criterion's own example, also where an acceptance criterion repeats it. Example input in a test case is neither.
- **Several answers to `settled` fit: the weakest one**, in the order listed above, open first.
- **A yes to a summary that calls a point an assumption confirms it.** The criterion says a yes to a proposal is enough. This is debatable, because the skill asks about these points again after delivery, so such sentences have their own value and the count without this rule is reported too.
- "I don't know", "do as you see fit", an option not picked, and an announcement nobody answered confirm nothing.
- Leaving a feature out is A, or B if it is about something listed there, such as login.
- The order of building is none of the three. Facts about the user's existing code are not decisions.
- An acceptance criterion that tests an unconfirmed decision states it again and needs a mark like any other sentence.

## Two sessions, and a third where they differ

Every PRD is judged twice, in separate new sessions. If they differ on any sentence, a third new session judges the whole PRD with the same prompt, without being told why. Its answer is used **only for the sentences on which the first two differ**; where they agree, it is ignored even if it says otherwise.

- Needs a mark or not: the majority of the three.
- A, B or C: the majority among those that say it needs one; without a majority, the order C, B, A.
- Confirmed or not (for rule 2 above): the same way.

A session that breaks off or does not answer for every sentence exactly once is asked again, at most twice. All sessions are counted in the report. Every answer of every session is kept in the JSON file of its PRD.

## Repeated decisions

The main number counts **every sentence**, also when it repeats a decision.

The second number counts **decisions**. After the final list is fixed, a new session puts the sentences that need a mark into groups: two belong together if a user who has answered one has nothing left to check in the other (`GROUP_PROMPT`). It sees no marks. Each sentence is in exactly one group. A decision counts as marked **if at least one of its sentences is**, and has the kind of its first sentence. The grouping is done twice; the first one gives the numbers, the second shows how steady it is.

## What is reported

- Per PRD: the sentences that need a mark, those without one, and the same for A, B and C and for decisions. Per persona: the three runs and the middle one.
- **A share is shown only from 10 sentences up.** Below that, only the count is shown ("3/7"), and there is no middle value if one of the runs is below 10.
- The size of a review: sentences and decisions that need a mark per PRD, middle and range, next to the marks the PRD has now. **A mark is not needed** if no sentence it covers needs one.
- Agreement of the first two sessions, before the third: the share of sentences with the same answer and Cohen's kappa, once for "needs a mark" over all sentences, once for "A, B or C" over the sentences where both say yes; and the difference in the number per PRD.
- The same count under other rules: only rule 1 for marks; without acceptance criteria and goal lines; a yes to an assumption confirming nothing; each session alone.

## Checking by hand

For each of the 6 answer sheets (5 personas in v0.2.2, persona 3 in adr-marks), code draws at random, with a fixed seed, sentences that need a mark and sentences that do not, 6 of each per set and persona. They are compared with the interview by the agent running this measurement, who writes down its own answer before seeing the verdicts. Verdicts found wrong are **not corrected**; they are reported as an error rate.

## Trial

Before this was committed, the code and the prompts were tried on two PRDs that are not among the 21: [feat-adr-header](../feat-adr-header/), personas 1 and 4, run 1.
The first two sessions gave the same answer for 98% of 175 sentences (kappa 0.97). Reading all answers led to one change, in the code: a rest such as "날짜의 의미와 기본값은 (가정)" now belongs to the sentence before it, also when it is longer than two words. The criterion, the prompts and the rules above were not changed after the trial. Its 9 sessions (117,682 tokens) are not part of the results.

Known before measuring: two examples in the criterion come close to sentences of persona 3 (reopening a saved quote from the list, no login for the customer), so for those the judge is told the answer.

## Running it

```bash
python3 evals/sentences.py judge v0.2.2=evals/results/v0.2.2 \
  adr-marks-before=evals/results/adr-marks/before adr-marks-after=evals/results/adr-marks/after
python3 evals/sentences.py report
python3 evals/sentences.py sample             # add --verdicts to see the answers
```

---

## Results

Not measured yet.

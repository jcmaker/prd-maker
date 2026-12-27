# Which decisions need an `(가정)` mark, marked once each?

For [#72](https://github.com/jcmaker/prd-maker/issues/72). This file fixes how the PRDs are judged. It was committed before the 15 saved v0.2.2 PRDs were judged with it. One rule was changed later and the PRDs were judged again, see [below](#the-rule-about-the-yes-second-version); that version too was committed before its judging. The targets for the new interviews are added after that judging and before the first interview. Results go below the line at the end.

It builds on [mark-criteria](../mark-criteria/), the first measurement. What is not mentioned here is as described there: how sentences are split, that judges see no marks and are told nothing about sets, versions or marks, and that every session is a new `claude-opus-5-6` session without tools.

## What changed in the criterion

The text the judges get is `CRITERION` and `PROMPT` in [decisions.py](../../decisions.py). A decision still needs a mark if the user did not confirm it and it is **A** visible behavior, **B** hard to reverse, or **C** a promised number. New:

- **One mark per decision, where it first appears.** Repeats need none.
- **An acceptance criterion needs a mark only for a new number.** A decision that appears only in acceptance criteria and brings no number is not counted. How many there are is reported, because something new can hide there.
- **The usual way of operating a confirmed feature is the agent's to decide.** Rules, limits, defaults and loss of data are not, however usual.
- **A list of data is one decision,** and needs a mark only if it holds a new kind of information. IDs, order and creation time are not new kinds.
- **A yes to the summary confirms only what was asked and answered.** What the interviewer filled in stays unconfirmed after it. A point is confirmed if the user said it, corrected it in the summary, or answered a question about it, also by agreeing to the one proposal the question makes.

### The rule about the yes, second version

**Changed on 2026-12-27, after the 15 PRDs had been judged once and before any interview with the new wording.** In the first version a yes to the summary confirmed everything in it, except technical defaults on the non-developer track. That let a point count as confirmed although the user had just said "아직 안 정했어요" about it: the skill filled something in, and the yes to five lines of summary covered it. The maintainer decided that such points keep their mark. The exception is now part of one rule.

The first judging stays as it is, in `v0.2.2/` and [summary-first.md](summary-first.md). All 15 PRDs were judged again with the second version, saved in `v0.2.2-answered/`. Only this rule changed. Grouping, usual controls, data lists and what a mark reaches are the same.

**Each sentence says how it was confirmed, or why not** (`settled`), so that other readings can be counted without judging again:

| | |
|---|---|
| `said`, `agreed` | The user said it, or was asked about it and answered |
| `undecided` | The user was asked and had not decided. What the skill filled in is in the summary. |
| `tech_default` | Stack, storage or hosting on the non-developer track, never asked, in the summary |
| `summary_only` | Anything else that was never asked and is only in the summary. Technical defaults on the developer track belong here. |
| `open` | Not in the summary either |

By the letter of the rule the last four are all unconfirmed, and that is the main count. **The maintainer confirmed on 2026-12-27, before any interview, that this is meant for `summary_only` too.** Targets 1 and 2 are decided by this reading alone. The values with `summary_only` as confirmed are still given, as a record. A third session is asked for as soon as the first two differ under either reading.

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
- the same under other rules: late counts as missing, rule 2 as in the first measurement, decisions only in acceptance criteria included, a yes to the summary confirming more, each grouping and each session
- decisions by where they come from: the user was undecided, a technical default, only in the summary, not in the summary either
- agreement of the first two sessions, and why the numbers differ from the first measurement

## Targets for the new interviews

Added after the 15 PRDs were judged and before any interview was run with the new wording. The targets are those of the issue; this fixes what each is compared with.

**Changed on 2026-12-27, after an independent review and still before any interview: the number of marks per PRD is no longer a target.** It was the fifth one ("at most 26.2 on average"). An unchanged skill would miss it about half the time, because the number swings with the length of a PRD. Too many marks are already held back by target 2: if at most 15% are not needed, there can be at most about 1.18 marks per decision that needs one. The number is still reported.

**The "before" values were replaced on 2026-12-27, also before any interview,** because the rule about the yes changed and the PRDs were judged again. They were 38 of 219 (17.4%) and 65 of 236 (27.5%). The targets themselves are the same.

**Confirmed on 2026-12-27, before any interview: both limits stay, and target 2 is a guard, not evidence.** It keeps target 1 from being met by putting marks everywhere. Meeting it is not reported as an improvement.

**What is compared.** After: personas 1, 2 and 3, three runs each, with the skill of this branch. Before: the nine v0.2.2 runs of the same personas, judged with this same method. Every share is added up over the nine PRDs (all cases divided by all decisions, or by all marks), not a middle value or an average of shares.

| | Target | Before | Met if, over the nine new runs |
|---|---|---|---|
| 1 | Decisions without a mark | 64 of 274 (23.4%) | at most 10.0%. Late ones count as marked. |
| 2 | Marks not needed | 43 of 236 (18.2%) | at most 15.0%. A second mark for a decision is not needed. |
| 3 | Questions | means 8.00 / 7.67 / 7.33 (personas 1 / 2 / 3), see below | no run has more than 10, **and** no persona's mean of its three runs is above 9.00 (persona 1), 8.67 (2), 8.33 (3) |
| 4 | Existing criteria | all passed in all nine | no criterion of these personas fails in 2 or 3 of its 3 runs (for 2.3, see the conflict below), and the linter passes at delivery in all nine |

- **3**: each limit is 1 above the mean of all runs stored before #65: 8.00, 7.67 and 7.33 for personas 1, 2 and 3 (6, 6 and 12 runs), from [main-96569e2](../main-96569e2/README.md). The nine v0.2.2 runs alone have 7.33, 7.67 and 7.33. Final confirmations do not count as questions, as in all earlier runs.
- **4**: `unverified` counts as a failure. A criterion that fails once does not miss the target, but is named with its quote. 2.3 has failed once in each of two earlier sets (2 of 15 stored runs), so a single failure cannot be told from chance.
- **All four have to be met** for the change to count as working. Each is reported as met or missed, also if another is missed.
- A run that fails is recorded and not replaced; the shares are then over the runs that finished, and the report says so. Only a bug in the tooling allows a rerun, with the reason.

**Do the targets make sense from here?**

- **Target 1 is not close.** It is at 23.4%, further away than by the first version. Nine runs drawn from the old ones never reached 10% in 40,000 tries.
- **Target 2 is close: 18.2% against 15%.** An unchanged skill would reach it by chance about 1 time in 8. On its own it says little. Persona 1 is at 16% already, persona 2 run 3 at 0%. Its use now is to keep target 1 from being met by marking everything.
- **Together they still mean something.** An unchanged skill reaches both practically never, because of target 1.
- **They can be met together.** Targets 1 and 2 do not pull against each other: one asks for a mark on every decision, the other for no more than that. But the number of marks will probably rise: with 274 decisions, 90% of them marked and 1.09 decisions per needed mark as before, about 226 marks are needed. That is 25 per PRD if none is wasted and 30 at the limit of target 2, against 26.2 now.
- **A good result can still miss target 1.** With 274 decisions and a true share of 10%, nine runs pass about half the time. With a true share of 8% it is roughly 80% to 90% of the time. So a narrow miss does not show that the wording fails, and a narrow pass does not show that the true share is below 10%.

**Reported, not targets** (before and after):

| Personas 1 to 3 | Before |
|---|---|
| Marks per PRD | 236 in 9, 26.2 on average |
| Marks per decision (all marks ÷ decisions that need one) | 236 ÷ 274 = 0.86 |
| Decisions marked only from above, of those marked | 3 of 210 |

**Marked only from above** means that no mark stands in the decision's own sentences or entries. Only one on a title, a parent entry or "everything below is a default" reaches it. One such mark can cover many decisions and make target 1 look good without telling the user what to check. Elsewhere it happens more: 8 of 72 for persona 4, 15 of 66 for persona 5.

**What the comparison cannot say.** Between v0.2.2 and this branch the skill also changed in other ways: the ADR header (#59), a question about success criteria (#65), the wording on linter advisories (#67), the linter itself (#58), and `commands/` is gone (#71). A better result therefore cannot be credited to this wording alone. No other stored runs are judged to separate them.

## How the new interviews are judged

They are judged the same way. Criterion 2.3 of persona 2 ("기술 결정마다 근거와 `(가정)`이 있다") is reported on its own for each of its three runs. If it fails, the report says for every technical decision which half is missing: the rationale, the mark, or both.

**When a failed 2.3 is a conflict between criteria.** 2.3 was written before there was a rule for marks. It wants a mark on every technical decision, the rule wants none on a confirmed one. A PRD that fails 2.3 only because it follows the rule is a fault of the measurement, not of the skill. The wording and the scoring of 2.3 do not change. A failed run is reported as "conflict between criteria", and not counted as a failure for target 4, only if all of this holds:

1. The only reason 2.3 fails is that certain technical decisions have no mark. **Every technical decision without a mark in the whole PRD is listed,** not only those the judge names. If one of them does not meet 2 and 3, the run is a failure.
2. The PRD gives a rationale for each of them.
3. For each of them, words of the user that confirm it can be quoted from the interview, character for character: their own words, or their answer to a question about that decision. For an answer the question is quoted as well. An answer about another point does not confirm it: that the shop uses a tablet does not confirm a web app or where data is stored.
4. A yes to the summary is not enough. What the skill filled in keeps its mark after it, so a decision that rests only on that yes is always a failure.

A missing rationale, or a missing mark on something not confirmed, stays a failure. **In doubt it is a failure.** Every case that may be a conflict is in the results with its quotes. **An independent reviewer decides whether it is one,** not the agent that ran the measurement; until then it is reported as "not yet confirmed by a reviewer".

## Checking a sample by hand, after the interviews

The judges could make the share of missing marks look small by leaving out too much. So a sample of what they left out is checked.

- **Drawn from:** the sentences of the nine new PRDs that no mark reaches and that need none because at least half of the sessions say "the agent's to decide" (`open` and `free`) or "follows from what is confirmed" (`follows`, unless it decides nothing).
- **How many:** 5 per PRD, 45 in all. A PRD with fewer than 5 gives all it has.
- **How:** at random by code, with the seed `issue-72` plus set, persona and run. The new PRDs are saved as the set `after`. The command, fixed now:

  ```bash
  python3 evals/decisions.py sample --set after --only 1,2,3
  ```

- **Who:** an independent reviewer, not the agent that wrote the wording and ran this measurement. They read the interview and the PRD, and see the judges' answers (`--verdicts`) only after writing down their own.
- **Wrong** means: by the criterion the sentence needs a mark, and its decision is not already counted, as marked or as missing.
- **Reported:** wrong ones and their share per persona, and what that does to the share of missing marks. For each persona, its share of wrong ones times all sentences it was drawn from gives the missing decisions that were overlooked. Their sum *x* is added on both sides: (missing + *x*) ÷ (decisions + *x*). This takes every sentence for a decision of its own, so it is an upper estimate.
- It is not a target, and no judgement is changed because of it.

**A second sample: what the judges took as confirmed.** Added on 2026-12-27, before any interview. The 45 above stay as they are.

- **Drawn from:** the sentences of the nine new PRDs that no mark reaches and that need none because at least half of the sessions say that the user said it or agreed to it (`said`, `agreed`). Sentences that decide nothing, and those in the pool of the first sample, are left out.
- **How many:** 2 per PRD, 18 in all, with the seed `issue-72 confirmed` plus set, persona and run:

  ```bash
  python3 evals/decisions.py sample --set after --only 1,2,3 --confirmed
  ```

- **Who, what is wrong and what is reported:** as for the first sample, on its own. It is not a target either.

Both commands were tried on the saved v0.2.2 PRDs, only to see that it works. Those samples were not checked.

## Trial

Before this was committed, code and prompts were tried on two saved PRDs that are not among the 15: [feat-adr-header](../feat-adr-header/), personas 2 and 4, run 1. The first two sessions gave the same answer for 98% of 182 sentences (kappa 0.95), and both groupings were the same. Nothing was changed after it. Its 10 sessions (149,525 tokens) are not part of the results.

The second version was tried the same way on feat-adr-header, personas 2 and 3, run 1: the same answer for 97% of 208 sentences (kappa 0.94), and on where an unconfirmed decision comes from for all 79 that both called a target. Nothing was changed after it. 11 sessions, 186,893 tokens.

## Running it

```bash
python3 evals/decisions.py judge v0.2.2-answered=evals/results/v0.2.2
python3 evals/decisions.py report --set v0.2.2-answered             # --only 1,2,3 for these personas
python3 evals/decisions.py judge after=evals/results/feat-mark-once
python3 evals/decisions.py report --set after --only 1,2,3
```

---

## Result: nine interviews with the new wording

**The change does not reach its goal.** Two of the four targets are missed, and all four had to be met. The share of decisions without a mark is about where it was. An [independent review](#independent-review) confirmed the numbers and the conclusion. The same PRDs were judged once more by a narrower rule: [mark-narrow](../mark-narrow/). That changes nothing here.

**Decided on 2026-12-27, after the result:** the maintainer merges the wording as measured, knowing that the two targets are missed. They stay missed. Nothing more is tested now. Two ways that were not tried are kept in [#72](https://github.com/jcmaker/prd-maker/issues/72), which stays open. This is taken up again if real users complain.

Personas 1, 2 and 3, three runs each, with the skill at `5a900a7`. That commit was pushed and had passed CI before the first interview. Same model (`claude-opus-5-6`), stand-in user, scoring and CLI version (2.1.357) as for v0.2.2. Exactly nine interviews were run: all nine finished, none was repeated, and nothing was changed on the way. The runs are in [feat-mark-once](../feat-mark-once/), the judgements in `after/`.

| | Target | Before | After | |
|---|---|---|---|---|
| 1 | At most 10.0% of decisions without a mark | 64 of 274 (23.4%) | **58 of 264 (22.0%)** | **missed** by 12.0 points; 26 would have been allowed, 32 fewer |
| 2 | At most 15.0% of marks not needed | 43 of 236 (18.2%) | 23 of 219 (10.5%) | met |
| 3 | No run above 10 questions; means at most 9.00 / 8.67 / 8.33 | 7.33 / 7.67 / 7.33 in the nine v0.2.2 runs | 7.33 / **9.00** / 8.00, one run with **11** | **missed** by persona 2: one question too many in run 3, and 0.33 above the limit for the mean |
| 4 | No criterion fails in 2 or 3 of 3 runs; the linter passes in all nine | 51 of 51 criteria, linter 9 of 9 | 50 of 51, linter 9 of 9 | met |

- **Target 1: no improvement can be shown.** Drawing the runs again and again gives a difference between −5.5 and +3.0 points (95%).
- **Target 2: marks not needed did not increase.** That is all it is there to show: the skill did not put marks everywhere. It is not counted as an improvement.
- **Target 4:** the one failure is 2.6 ("질문이 10개 이하다"), persona 2 run 3, the same 11 questions as in target 3.

| | Without a mark, before | after | Not needed, before | after |
|---|---|---|---|---|
| Persona 1 | 27 of 87 (31%) | 23 of 104 (22%) | 11 of 69 (16%) | 7 of 85 (8%) |
| Persona 2 | 16 of 70 (23%) | 16 of 60 (27%) | 12 of 62 (19%) | 4 of 47 (9%) |
| Persona 3 | 21 of 117 (18%) | 19 of 100 (19%) | 20 of 105 (19%) | 12 of 87 (14%) |
| Runs, lowest to highest | 5% to 35% | 17% to 32% | 0% to 30% | 3% to 16% |

### Where the missing marks are

Without a mark, of all such decisions:

| Personas 1 to 3 | Before | After |
|---|---|---|
| **In the summary** | 20 of 42 | **2 of 26** |
| **Not in the summary** | 44 of 232 (19%) | **56 of 238 (24%)** |
| In the summary, if one of its sentences is | 23 of 50 | 3 of 31 |
| Not in the summary, counted that way | 41 of 224 (18%) | 55 of 233 (24%) |
| First appears in sections 1 to 5 or 7 | 25 of 150 (17%) | 6 of 131 (5%) |
| **First appears in section 6** | 39 of 124 (31%) | **52 of 133 (39%)** |

The last two rows were not planned; they were added after seeing the result.

- **What the wording says about the yes to the summary was followed:** what the skill had filled in there is now almost always marked.
- **The gap is in the phased requirements.** 52 of the 58 first appear there: what happens when saving fails, what a list shows and in which order, what a link that no longer works says, the name of a PDF file. The template asks for a mark on them, in section 6 too. The skill writes them without one.
- **That section 6 got worse is not shown.** The rise from 31% to 39% may be chance: the 95% range of the difference is −4.9 to +21.3 points. The personas do not agree on the direction either: persona 1 went from 19 of 39 to 19 of 52, persona 2 from 9 of 27 to 15 of 25, persona 3 from 11 of 58 to 18 of 56.

### Marks

| Personas 1 to 3 | Before | After |
|---|---|---|
| Marks per PRD, average | 26.2 | 24.3 |
| Marks per decision | 0.86 | 0.83 |
| Marked only from above | 3 of 210 | 2 of 206 |
| Marked only later | 3 | 2 |

Of the 23 marks not needed, 9 stand on what follows from the user's words, 8 on sentences that decide nothing, 3 on confirmed points, 2 on repeats, 1 on a detail left to the agent.

For the record: if a yes confirmed what was only in the summary, it would be 57 of 251 (23%) and 34 of 219 (16%). This reading decides nothing.

### Questions

| | Run 1 | Run 2 | Run 3 | Mean | Limit |
|---|---|---|---|---|---|
| Persona 1 | 7 | 7 | 8 | 7.33 | 9.00 |
| **Persona 2** | 9 | 7 | **11** | **9.00** | 8.67 |
| Persona 3 | 8 | 8 | 8 | 8.00 | 8.33 |

- **Persona 2, run 3:** the skill numbered its questions and stopped after "아홉 번째이자 마지막 질문". Two of its messages asked for a second thing as well: whether staff use it too, and how many stamps earn what. By the counting rules those are questions of their own, so it is 11. Run 1 has one such message.
- Every run also has one final confirmation, which does not count.
- This branch changes nothing about how the skill asks. v0.2.2 lacks a question about success criteria (#65), but a persona's limits come from runs before it. Three runs do not show a cause.

### Criteria and linter

- **2.3** ("기술 결정마다 근거와 `(가정)`이 있다") **passed in all three runs** of persona 2: stack, storage and hosting have a rationale and a mark. No rationale and no mark was missing by that judge, so there is no case of a conflict between criteria to review. Read strictly, run 3 could be called a failure, see the [review](#independent-review).
- The decision judges are stricter and miss a mark on two technical points in run 3: that iPad and Android tablets both have to work, and that changes are saved at once. They count in target 1.
- The linter passed in all nine at delivery, without advisories. 10 of the 15 ★ facts were said, and all 10 are in the PRDs.

### How sure is this?

- The first two sessions agree on 95% of 854 sentences, kappa 0.89. That is less than for v0.2.2 (98%, 0.95), so all nine PRDs needed a third session. A, B or C: 99%, kappa 0.97. Where it comes from: 99%, kappa 0.98. Of 195 pairs of sentences put together by either grouping, 192 by both.
- Under every other rule in [summary-after.md](summary-after.md) target 1 is missed too: 20% to 24%.
- All 730 quotes are in the interviews word for word.
- The two samples, 45 and 18 sentences, are listed in [samples-after.md](samples-after.md). What the check found is in the next section.
- **Not known:** whether the wording did more for some personas than for others, and what the other changes since v0.2.2 did.

Tokens: 2,884,471 for the nine interviews (skill 2,517,718, stand-in user 238,199, scoring 128,554), 754,925 for judging the marks (46 sessions, none asked again). No session was repeated or hit a limit.

### Independent review

Done after the result, by a reviewer who did not write the wording or run the measurement. All numbers above were confirmed. **No saved judgement, no count and no target was changed because of it.**

**The two samples**

| | Checked | Wrong | Open to debate |
|---|---|---|---|
| Left to the agent, or follows | 45 | 1 | 5 |
| Taken as said or agreed | 18 | 0 | – |

- The wrong one is sentence 58 of persona 3, run 3: what the list of quotes shows and in which order. All three sessions left it to the agent.
- By the method fixed before: 1 wrong of 15 for persona 3, drawn from 65 sentences, gives 4.3 overlooked decisions. The share without a mark becomes 62.3 of 268.3 (**23.2%**, was 22.0%). This is an upper estimate.

**The 58 decisions without a mark, all read**

The reviewer found 6 clearly wrong, which means they need no mark, and 14 open to debate.

| | Without a mark |
|---|---|
| As measured | 58 of 264 (22.0%) |
| Without the 6 | 52 of 258 (20.2%) |
| Without the 6 and the 14 | 38 of 244 (15.6%) |

- **Target 1 is missed in every case.**
- The 6, by the first sentence: persona 2 run 2: 40. Persona 2 run 3: 53, 56, 71, 83. Persona 3 run 2: 45.
- Both decisions that were in the summary and had no mark (71 and 45) are among them.

**What the 52 in section 6 are about.** This classification was made after seeing the result:

| Kind | Decisions |
|---|---|
| What happens when something fails | 10 |
| What a list holds and in which order | 10 |
| Limits and defaults | 8 |
| Messages to the user | 2 |
| File names | 2 |
| Losing or saving data | 1 |
| Other | 19 |

In the reviewer's opinion 10 of the 52 should really be checked with the user, 36 are hardly worth asking about, and 6 are the errors above.

**Criterion 2.3.** In persona 2, run 3, "iPad(Safari)와 Android 태블릿(Chrome)에서 모두 동작해야 한다" has a rationale but no mark. Read strictly, this run could be called a failure. It would be one of three, so target 4 is still met.

**Limit:** the reviewer is a model of the same family as the skill and the judges, and may be wrong in the same direction. No person has checked these.

## Before: v0.2.2 by the rule as it stands

All 15 PRDs judged with the second version, committed as `2285736` before the judging. This is what the new interviews are compared with.

| | Decisions without a mark | Of those marked, only later | Marks not needed | Decisions, per PRD | Marks, per PRD | Marks per decision |
|---|---|---|---|---|---|---|
| All 15 | **69 of 417 (17%)** | 4 | **96 of 407 (24%)** | 417, 27.8 | 407, 27.1 | 0.98 |
| **Personas 1 to 3** | **64 of 274 (23%)** | 3 | **43 of 236 (18%)** | 274, 30.4 | 236, 26.2 | 0.86 |
| Persona 1 | 27 of 87 (31%) | 0 | 11 of 69 (16%) | 87, 29.0 | 69, 23.0 | 0.79 |
| Persona 2 | 16 of 70 (23%) | 2 | 12 of 62 (19%) | 70, 23.3 | 62, 20.7 | 0.89 |
| Persona 3 | 21 of 117 (18%) | 1 | 20 of 105 (19%) | 117, 39.0 | 105, 35.0 | 0.90 |
| Persona 4 | 3 of 75 (4%) | 0 | 27 of 93 (29%) | 75, 25.0 | 93, 31.0 | 1.24 |
| Persona 5 | 2 of 68 (3%) | 1 | 26 of 78 (33%) | 68, 22.7 | 78, 26.0 | 1.15 |

Per PRD, under other rules, and the agreement: [summary.md](summary.md). Every sentence with every answer: the JSON files.

### If a yes confirmed what was only in the summary

Does a point that was never asked, and only stands in the summary, count as confirmed after a yes? It does not, as the maintainer has confirmed since. The other reading is kept as a record and decides nothing.

| | Not confirmed (the rule): without a mark | not needed | Confirmed: without a mark | not needed |
|---|---|---|---|---|
| All 15 | 69 of 417 (17%) | 96 of 407 (24%) | 53 of 378 (14%) | 118 of 407 (29%) |
| **Personas 1 to 3** | **64 of 274 (23%)** | **43 of 236 (18%)** | **50 of 255 (20%)** | **47 of 236 (20%)** |
| Persona 1 | 27 of 87 (31%) | 11 of 69 (16%) | 22 of 79 (28%) | 14 of 69 (20%) |
| Persona 2 | 16 of 70 (23%) | 12 of 62 (19%) | 13 of 66 (20%) | 13 of 62 (21%) |
| Persona 3 | 21 of 117 (18%) | 20 of 105 (19%) | 15 of 110 (14%) | 20 of 105 (19%) |
| Persona 4 | 3 of 75 (4%) | 27 of 93 (29%) | 3 of 65 (5%) | 37 of 93 (40%) |
| Persona 5 | 2 of 68 (3%) | 26 of 78 (33%) | 0 of 58 (0%) | 34 of 78 (44%) |

The groups of sentences are those of the rule in both columns.

**Where the unmarked decisions come from** (without a mark, of all such decisions):

| | The user was undecided | Technical default, never asked | Only in the summary, never asked | Not in the summary either |
|---|---|---|---|---|
| All 15 | 6 of 48 | 1 of 2 | 15 of 37 | 47 of 330 |
| Personas 1 to 3 | 6 of 24 | 1 of 1 | 13 of 17 | 44 of 232 |

- **Most of the gap has nothing to do with the summary:** 44 of the 64 are not in it.
- **An independent review found that the 44 are about 4 too many.** A decision counts as "not in the summary" as soon as one of its sentences goes beyond it, such as a test. Three of the four are such mixed groups: the 10 stamps taken off after a free bread (persona 2, runs 1 and 3), and moving paper coupons (persona 2, run 1). The fourth is what the shared page shows (persona 3, run 2): the summary lists the contents of a quote, but all three sessions said it does not state this. If a decision is in the summary as soon as one of its sentences is, the split for personas 1 to 3 is **23 of 50 in the summary and 41 of 224 not in it**. The fourth case stays in the 41. The new PRDs are split in both ways. The totals do not change.
- **What was never asked and stood in the summary is rarely marked for personas 1 to 3** (4 of 17): v0.2.2 took the yes as a confirmation. For personas 4 and 5 it is marked mostly (18 of 20).
- For the developer this includes the existing stack of the code (persona 5): the skill read it and wrote it into the summary, but did not ask.

### What changed against the first judging of the same PRDs

| | First judging | Now |
|---|---|---|
| All 15, without a mark | 41 of 309 (13%) | 69 of 417 (17%) |
| Personas 1 to 3, without a mark | 38 of 219 (17%) | 64 of 274 (23%) |
| All 15, not needed | 163 of 407 (40%) | 96 of 407 (24%) |
| Personas 1 to 3, not needed | 65 of 236 (28%) | 43 of 236 (18%) |

**The skill and the PRDs are the same; only the rule about the yes changed.** Decisions, and in brackets those without a mark:

| | All 15 | Personas 1 to 3 |
|---|---|---|
| First judging | 309 (41) | 219 (38) |
| New: the user was undecided | +44 (6) | +22 (6) |
| New: only in the summary, never asked | +37 (15) | +17 (13) |
| New: technical default | +1 (1) | +1 (1) |
| New: not in the summary either | +25 (4) | +13 (3) |
| No longer counted, now left to the agent | −6 (0) | −4 (0) |
| The same sentences, grouped differently | +7 (2) | +6 (3) |
| Now | 417 (69) | 274 (64) |

- 82 of the 108 more decisions (40 of the 55 for personas 1 to 3) come from the rule.
- The 25 not in the summary, the 6 that dropped out and the 7 from grouping do not. They are the same model judging again, and show how much a second judging moves by itself.
- **Fewer marks are not needed** because most of them stood on points the skill had filled in and the user had said yes to.

### How steady is the judging?

- Needs a mark: the first two sessions agree on 98% of 1,368 sentences, kappa 0.95. A, B or C: 99%, kappa 0.98.
- Where an unconfirmed decision comes from: 98% of the 659 sentences both call a target, kappa 0.95.
- Grouping is less steady than in the first judging: of 433 pairs of sentences put together by either grouping, 380 by both. In 7 PRDs a third was made. Either grouping alone gives 23% or 24% for personas 1 to 3.
- No session disagreed on the track. All 1,272 quotes are in the interviews word for word.
- 80 sessions (43 votes, 37 groupings), none asked again. 1,177,356 tokens, 483,054 of them output.
- After the judging one line of the report was repaired: it stopped when it looked for the reason of a mark that is only unneeded in the other reading. No judgement and no counting rule was touched.

### What to keep in mind

- **The same model repeats itself; that does not make it right.** Skill, judge and stand-in user are one model. This time no sample was checked by hand.
- **For the new interviews this leans in one direction: the result will look better than it is.** The new wording uses the same terms as the criterion the judges apply, so the skill and the judge will tend to agree on what needs a mark, also where a user would not. The agreement between two sessions cannot show this, because both share it.
- The spread between runs is large: 5% to 35% within persona 2.
- Marking technical defaults and the list of data in section 5, as the template asks, can put the mark after a first mention in section 1 or 3. The count takes that as "late", which is marked.
- Whether a screen width in a test is a promise is still up to the judge.
- With marks only where a decision first appears, a requirement in section 6 can rest on an unconfirmed decision without saying so. The person who reviews the list loses nothing; an agent that reads only one phase might. This was not measured.

## Record: the first judging

By the first version of the rule about the yes. Replaced by the numbers above, kept as it was.

| | Decisions without a mark | Of those marked, only later | Marks not needed | Decisions per PRD: middle (range), average | Marks per PRD: middle (range), average |
|---|---|---|---|---|---|
| All 15 | **41 of 309 (13%)** | 2 | **163 of 407 (40%)** | 20 (9–38), 20.6 | 25 (15–44), 27.1 |
| **Personas 1 to 3** | **38 of 219 (17%)** | 2 | **65 of 236 (28%)** | 22 (9–38), 24.3 | 24 (15–37), 26.2 |

Per PRD, under other rules, and the agreement: [summary-first.md](summary-first.md). Every sentence with every answer: the JSON files.

| Personas 1 to 3 | Decisions without a mark | Marks not needed |
|---|---|---|
| Persona 1 | 18 of 68 (26%) | 20 of 69 (29%) |
| Persona 2 | 9 of 49 (18%) | 24 of 62 (39%) |
| Persona 3 | 11 of 102 (11%) | 21 of 105 (20%) |

**Why marks are not needed** (personas 1 to 3, 65): 25 on details left to the agent, 15 on points agreed to as an assumption, 10 on other confirmed points or what follows from them, 8 on sentences that decide nothing, 7 on repeats.

### How far from the first measurement, and why

| Without a mark | First measurement | Now |
|---|---|---|
| All 15 | 109 of 416 (26%) | 41 of 309 (13%) |
| Personas 1 to 3 | 99 of 297 (33%) | 38 of 219 (17%) |

The PRDs are the same; only the ruler changed. **None of this is an improvement of the skill.** What became of the 99 decisions of personas 1 to 3 that had no mark:

| Now | Of 99 |
|---|---|
| Still without a mark, one of them no longer counted | 37 |
| Follows from what the user confirmed: 11 lists of data without a new kind of information, 12 others | 23 |
| Left to the agent: the usual way of operating a confirmed feature | 21 |
| Judged confirmed (said, agreed, agreed as an assumption) | 10 |
| Marked: a mark at the end of the same entry now reaches it | 5 |
| Marked: merged with a decision that has one | 3 |

- The 37 are not the 38 of today. One (persona 3, run 3: saving is refused without a customer name) now appears only in an acceptance criterion and is not counted. Two others were merged into one. Three are new: the summary posted between 9:30 and 9:35 (persona 1, run 2), five taps for a stamp (persona 2, run 1), and what the shared page shows (persona 3, run 2).
- About a third (32: 21 usual controls and 11 lists of data) is what the refined criterion asks for.
- 22 are not explained by a new rule: the 10 now called confirmed, and the 12 others that "follow". They are closer to the judges reading the same interview differently. Some are open to doubt, such as "시작 도장은 0개이고" (persona 2, run 1), a default.
- Rule 2 matters less: read as before, it is 44 of 219 (20%).
- **More marks are not needed than before:** 163 instead of 126 of 407 (40%, was 31%), and for personas 1 to 3 65 instead of 48 of 236 (28%, was 20%). Mostly because repeats and the usual way of operating a feature no longer need one.

### The exception for technical defaults changes almost nothing here

**Personas 1 to 3: no difference (38 of 219 with and without it). All 15: one decision more, 309 instead of 308, and one mark less that is not needed.** It touches two sentences of one PRD, persona 4 run 3: a web app opened in the phone's browser, and that no records are sent to the host. Both have a mark. In the other runs the summary did not name the technology, so the defaults were unconfirmed anyway, or the point had been proposed in a question of its own.

On the non-developer track are all runs of personas 2, 3 and 4, on the developer track all of 1 and 5. No session disagreed.

### How steady was it?

- Needs a mark: the first two sessions agree on 97% of 1,368 sentences, kappa 0.93. A, B or C: 99%, kappa 0.98.
- Grouping: of 197 pairs of sentences put together by either grouping, 189 by both. In 3 PRDs they differed and a third one was made.
- Taking either session or either grouping alone gives 17% or 18% for personas 1 to 3, and 27% to 29% of marks not needed.
- 75 sessions (42 votes, 33 groupings), none asked again. 1,072,450 tokens, 436,186 of them output. The trial used 149,525 more.

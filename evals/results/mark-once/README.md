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

## Targets for the new interviews

Added after the 15 PRDs were judged and before any interview was run with the new wording. The five targets are those of the issue; this fixes what each is compared with.

**What is compared.** After: personas 1, 2 and 3, three runs each, with the skill of this branch. Before: the nine v0.2.2 runs of the same personas, judged with this same method. Every share is added up over the nine PRDs (all cases divided by all decisions, or by all marks), not a middle value or an average of shares.

| | Target | Before | Met if, over the nine new runs |
|---|---|---|---|
| 1 | Decisions without a mark | 38 of 219 (17.4%) | at most 10.0%. Late ones count as marked. |
| 2 | Marks not needed | 65 of 236 (27.5%) | at most 15.0%. A second mark for a decision is not needed. |
| 3 | Questions | see below | no run has more than 10, **and** no persona's mean of its three runs is above 9.00 (persona 1), 8.67 (2), 8.33 (3) |
| 4 | Marks per PRD | 26.2 on average (236 in 9) | the average is at most 26.2. Not compared per persona. |
| 5 | Existing criteria | all passed in all nine | no criterion of these personas fails in 2 or 3 of its 3 runs, and the linter passes at delivery in all nine |

- **3**: the means are 1 above those before #65, from [main-96569e2](../main-96569e2/README.md). Final confirmations do not count as questions, as in all earlier runs.
- **5**: `unverified` counts as a failure. A criterion that fails once does not miss the target, but is named with its quote. 2.3 has failed once in each of two earlier sets (2 of 15 stored runs), so a single failure cannot be told from chance.
- **All five have to be met** for the change to count as working. Each is reported as met or missed, also if another is missed.
- A run that fails is recorded and not replaced; the shares and the average are then over the runs that finished, and the report says so. Only a bug in the tooling allows a rerun, with the reason.

**Do the targets make sense from here?**

- **They are not met already.** If nothing changed, nine runs drawn from the old ones would reach target 1 by chance about 1 time in 100, and target 2 practically never. So reaching them says something. Persona 3 alone is already at 11 of 102 (11%).
- **They can be met together.** With 219 decisions, 90% marked and 1.06 decisions per needed mark as before, about 186 marks are needed. With 15% on top that are not, it is about 219 marks, or 24.3 per PRD, below 26.2. Fewer missing marks fit because unneeded ones go.
- **Target 4 is the weakest.** The number of marks also swings with the length of a PRD and with how much was asked: an unchanged skill would be above 26.2 about half the time. If the new PRDs hold more than about 26 decisions on average, 1 and 4 pull against each other, so the number of decisions is reported next to it.

## How the new interviews are judged

They are judged the same way. Criterion 2.3 of persona 2 ("기술 결정마다 근거와 `(가정)`이 있다") is reported on its own for each of its three runs. If it fails, the report says for every technical decision which half is missing: the rationale, the mark, or both.

## Trial

Before this was committed, code and prompts were tried on two saved PRDs that are not among the 15: [feat-adr-header](../feat-adr-header/), personas 2 and 4, run 1. The first two sessions gave the same answer for 98% of 182 sentences (kappa 0.95), and both groupings were the same. Nothing was changed after it. Its 10 sessions (149,525 tokens) are not part of the results.

## Running it

```bash
python3 evals/decisions.py judge v0.2.2=evals/results/v0.2.2
python3 evals/decisions.py report             # --only 1,2,3 for these personas
```

---

## Before: v0.2.2 judged again

| | Decisions without a mark | Of those marked, only later | Marks not needed | Decisions per PRD: middle (range), average | Marks per PRD: middle (range), average |
|---|---|---|---|---|---|
| All 15 | **41 of 309 (13%)** | 2 | **163 of 407 (40%)** | 20 (9–38), 20.6 | 25 (15–44), 27.1 |
| **Personas 1 to 3** | **38 of 219 (17%)** | 2 | **65 of 236 (28%)** | 22 (9–38), 24.3 | 24 (15–37), 26.2 |

Per PRD, under other rules, and the agreement: [summary.md](summary.md). Every sentence with every answer: the JSON files.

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
| Still without a mark | 37 |
| Follows from what the user confirmed. Mostly lists of data without a new kind of information. | 23 |
| Left to the agent: the usual way of operating a confirmed feature | 21 |
| Judged confirmed (said, agreed, agreed as an assumption) | 10 |
| Marked: a mark at the end of the same entry now reaches it | 5 |
| Marked: merged with a decision that has one | 3 |

- The new exclusions and the lists of data (44) are the largest part. That is what the refined criterion asks for.
- The 10 now called confirmed are not explained by a new rule. They are the judges reading the same interview differently.
- Rule 2 matters less: read as before, it is 44 of 219 (20%).
- **More marks are not needed than before:** 163 instead of 126 of 407 (40%, was 31%), and for personas 1 to 3 65 instead of 48 of 236 (28%, was 20%). Mostly because repeats and the usual way of operating a feature no longer need one.

### The exception for technical defaults changes almost nothing here

**Personas 1 to 3: no difference (38 of 219 with and without it). All 15: one decision more, 309 instead of 308, and one mark less that is not needed.** It touches two sentences of one PRD, persona 4 run 3: a web app opened in the phone's browser, and that no records are sent to the host. Both have a mark. In the other runs the summary did not name the technology, so the defaults were unconfirmed anyway, or the point had been proposed in a question of its own.

On the non-developer track are all runs of personas 2, 3 and 4, on the developer track all of 1 and 5. No session disagreed.

### How steady is the judging?

- Needs a mark: the first two sessions agree on 97% of 1,368 sentences, kappa 0.93. A, B or C: 99%, kappa 0.98.
- Grouping: of 197 pairs of sentences put together by either grouping, 189 by both. In 3 PRDs they differed and a third one was made.
- Taking either session or either grouping alone gives 17% or 18% for personas 1 to 3, and 27% to 29% of marks not needed.
- 75 sessions (42 votes, 33 groupings), none asked again. 1,072,450 tokens, 436,186 of them output. The trial used 149,525 more.

### What to keep in mind

- **The same model repeats itself; that does not make it right.** Skill, judge and stand-in user are one model. This time no sample was checked by hand.
- The spread between runs is large: 6% to 41% within persona 1.
- Marking technical defaults and the list of data in section 5, as the template asks, can put the mark after a first mention in section 1 or 3. The count takes that as "late", which is marked.
- Whether a screen width in a test is a promise is still up to the judge. It accounts for 1 of the 38 and for 2 of the 3 missing in persona 4.
- With marks only where a decision first appears, a requirement in section 6 can rest on an unconfirmed decision without saying so. The person who reviews the list loses nothing; an agent that reads only one phase might. This was not measured.

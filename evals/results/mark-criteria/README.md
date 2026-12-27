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

**Where the user should be asked, 42% of the sentences in v0.2.2 have no mark, and 26% of the decisions have none anywhere in the PRD.** For persona 3 in adr-marks it is 56% and 37% before the ADR wording, 55% and 34% after it. At the same time 31% of the marks in v0.2.2 are not needed.

All tables, with the values under other rules and the agreement per PRD: [summary.md](summary.md). Every sentence with every answer and reason: the JSON files next to it. Whether the skill's own review took place: [self-review.md](self-review.md).

### Per PRD

"8/47" reads: of 47 that need a mark, 8 have none. No percentage means fewer than 10, so read the count. "Decisions" merges the sentences that repeat one.

**v0.2.2**

| Persona | Run | Sentences | A | B | C | Decisions | Marks now | Not needed |
|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 24/47 (51%) | 16/36 (44%) | 6/8 | 2/3 | 13/34 (38%) | 25 | 5 |
| 1 | 2 | 34/50 (68%) | 22/35 (63%) | 8/10 (80%) | 4/5 | 14/29 (48%) | 21 | 8 |
| 1 | 3 | 15/34 (44%) | 10/27 (37%) | 5/6 | 0/1 | 6/23 (26%) | 23 | 5 |
| 2 | 1 | 25/50 (50%) | 22/35 (63%) | 2/10 (20%) | 1/5 | 10/33 (30%) | 24 | 3 |
| 2 | 2 | 10/23 (43%) | 6/13 (46%) | 1/7 | 3/3 | 5/16 (31%) | 23 | 12 |
| 2 | 3 | 27/45 (60%) | 21/30 (70%) | 2/9 | 4/6 | 16/32 (50%) | 15 | 0 |
| 3 | 1 | 29/69 (42%) | 23/51 (45%) | 3/11 (27%) | 3/7 | 10/45 (22%) | 36 | 3 |
| 3 | 2 | 30/60 (50%) | 23/40 (57%) | 5/17 (29%) | 2/3 | 17/42 (40%) | 32 | 7 |
| 3 | 3 | 20/58 (34%) | 13/37 (35%) | 5/18 (28%) | 2/3 | 8/43 (19%) | 37 | 5 |
| 4 | 1 | 13/31 (42%) | 11/21 (52%) | 1/6 | 1/4 | 6/22 (27%) | 26 | 9 |
| 4 | 2 | 12/35 (34%) | 10/30 (33%) | 1/3 | 1/2 | 2/22 (9%) | 23 | 13 |
| 4 | 3 | 1/34 (3%) | 0/25 (0%) | 1/5 | 0/4 | 0/24 (0%) | 44 | 16 |
| 5 | 1 | 0/30 (0%) | 0/26 (0%) | 0/2 | 0/2 | 0/20 (0%) | 19 | 11 |
| 5 | 2 | 6/19 (32%) | 6/18 (33%) | 0/1 | 0/0 | 1/13 (8%) | 29 | 16 |
| 5 | 3 | 8/26 (31%) | 8/25 (32%) | 0/1 | 0/0 | 1/18 (6%) | 30 | 13 |

**adr-marks, before**

| Persona | Run | Sentences | A | B | C | Decisions | Marks now | Not needed |
|---|---|---|---|---|---|---|---|---|
| 3 | 1 | 31/54 (57%) | 25/36 (69%) | 5/15 (33%) | 1/3 | 10/33 (30%) | 22 | 4 |
| 3 | 2 | 19/37 (51%) | 13/23 (57%) | 2/9 | 4/5 | 9/24 (38%) | 25 | 10 |
| 3 | 3 | 35/61 (57%) | 30/45 (67%) | 2/12 (17%) | 3/4 | 17/41 (41%) | 30 | 6 |

**adr-marks, after: the skill with the ADR wording**

| Persona | Run | Sentences | A | B | C | Decisions | Marks now | Not needed |
|---|---|---|---|---|---|---|---|---|
| 3 | 1 | 38/56 (68%) | 28/40 (70%) | 8/13 (62%) | 2/3 | 16/34 (47%) | 18 | 1 |
| 3 | 2 | 23/55 (42%) | 18/38 (47%) | 2/13 (15%) | 3/4 | 10/38 (26%) | 32 | 4 |
| 3 | 3 | 29/54 (54%) | 21/34 (62%) | 6/17 (35%) | 2/3 | 10/34 (29%) | 23 | 4 |

**The middle run per answer sheet** (sentences / decisions without a mark):

| | Run 1 | Run 2 | Run 3 | Middle |
|---|---|---|---|---|
| v0.2.2, persona 1 | 51% / 38% | 68% / 48% | 44% / 26% | **51% / 38%** |
| v0.2.2, persona 2 | 50% / 30% | 43% / 31% | 60% / 50% | **50% / 31%** |
| v0.2.2, persona 3 | 42% / 22% | 50% / 40% | 34% / 19% | **42% / 22%** |
| v0.2.2, persona 4 | 42% / 27% | 34% / 9% | 3% / 0% | **34% / 9%** |
| v0.2.2, persona 5 | 0% / 0% | 32% / 8% | 31% / 6% | **31% / 6%** |
| adr-marks-before, persona 3 | 57% / 30% | 51% / 38% | 57% / 41% | **57% / 38%** |
| adr-marks-after, persona 3 | 68% / 47% | 42% / 26% | 54% / 29% | **54% / 29%** |

Two of the low values come from marks far from the sentence. Persona 5, run 1 has one sentence that calls all remaining details of section 6 defaults, which covers 48 sentences. Persona 4, run 3 has marks on the titles of its acceptance criteria. If only a mark in the sentence itself counted, v0.2.2 as a whole would go from 42% to 58%.

### Can a person review it?

| Middle (range) per PRD | v0.2.2, 15 PRDs | adr-marks before, 3 | adr-marks after, 3 |
|---|---|---|---|
| Sentences that need a mark | 35 (19–69) | 54 (37–61) | 55 (54–56) |
| **Decisions, repeats merged** | **24 (13–45)** | **33 (24–41)** | **34 (34–38)** |
| Marks the PRD has now | 25 (15–44) | 25 (22–30) | 23 (18–32) |
| Of those, not needed | 8 (0–16) | 6 (4–10) | 4 (1–4) |

- **Marked sentence by sentence: no.** Large PRDs need more than 50 marks, more than the 40 that started this.
- **Marked once per decision: for most PRDs about as many as today.** The middle PRD of v0.2.2 needs 24 and has 25, but not the right ones.
- **Persona 3 stays large.** All three v0.2.2 runs need 42 to 45, so the criterion alone does not bring a big product below 40. Most are A: in v0.2.2 the middle PRD has 18 decisions of kind A, 5 of B and 3 of C.
- How many a person really checks was not measured.

### Where marks are missing

| v0.2.2 | Need a mark | Without one |
|---|---|---|
| Acceptance criteria and goal lines | 150 | 132 (88%) |
| Requirements and the rest of section 6 | 265 | 79 (30%) |
| Section 5, constraints and data | 117 | 25 (21%) |
| Section 3, features | 14 | 10 (71%) |
| Section 4, non-goals | 37 | 2 (5%) |
| Section 7, success metrics | 24 | 2 (8%) |
| Section 2, users | 4 | 4 |

- **More than half (132 of 254) are acceptance criteria and goal lines.** In adr-marks it is 94 of 175, and none of these lines has a mark there.
- **100 of the 254 repeat a decision that is marked elsewhere** in the same PRD (67 of 175 in adr-marks). For the user nothing is hidden there.
- What is left are 109 of 416 decisions without any mark: A 70/290 (24%), B 21/84 (25%), C 18/42 (43%).
- Marks that are not needed in v0.2.2, 126 of 407: 60 stand on something the user said yes to in a summary that called it an assumption, 29 on details that are the agent's to decide, 16 on sentences that decide nothing (often the order of building), 21 on something else confirmed.

### Examples without any mark

**A, visible behavior**
- "저장한 견적서는 목록에서 다시 열어 고칠 수 있다." (v0.2.2, persona 3, run 2; the criterion itself has this example)
- "저장에 실패하면 입력한 내용을 화면에 유지하고 오류 메시지를 표시한다." (v0.2.2, persona 3, run 2)
- "If a reviewer has no Slack mapping, log a warning with their GitHub login and continue with the other requests." (v0.2.2, persona 1, run 1)
- "작성일 기본값은 오늘이다." (adr-marks after, run 3)

**B, hard to reverse**
- "Review requests: PR, reviewer, requested time, reviewed time, removed time" (v0.2.2, persona 1, run 1)
- "Do not store source code, diffs or review text." (v0.2.2, persona 1, run 1)
- "손님 정보와 도장 수는 변경 즉시 태블릿에 저장한다." (v0.2.2, persona 2, run 2)
- "발행자: 이름 또는 상호, 연락처, 이메일" (adr-marks after, run 1)

**C, numbers**
- "항목 10개인 견적서의 PDF가 버튼을 누른 뒤 10초 이내에 내려받아진다." (v0.2.2, persona 3, run 2)
- "손님 500명이 저장된 상태에서 네 번째 숫자를 누른 뒤 1초 이내에 찾기 결과가 표시된다." (v0.2.2, persona 2, run 3)
- "공유 화면이 Lighthouse 모바일 설정에서 LCP 3초 이내로 표시된다." (adr-marks before, run 2)

**Corrected afterwards:** four examples that stood here have a mark at the end of the same entry, so "without any mark" was wrong for them. They count as missing because the entry also has confirmed content, and then its last mark covers only its own sentence (rule 2). So many of the missing ones are only a matter of where the mark stands:

| | Sentences | Decisions |
|---|---|---|
| v0.2.2 | 9 of 254 | 8 of 109 |
| adr-marks before | 2 of 85 | 2 of 36 |
| adr-marks after | 4 of 90 | 4 of 36 |

Counted as marked, v0.2.2 would be at 101 of 416 decisions (24%) instead of 26%. The numbers and the judgements above are unchanged.

### How steady is the judging?

| First two sessions | Needs a mark: same answer | kappa | A, B or C: same answer | kappa |
|---|---|---|---|---|
| v0.2.2 (1,368 sentences) | 98% | 0.96 | 99% | 0.99 |
| adr-marks before (318) | 96% | 0.92 | 100% | 1.00 |
| adr-marks after (302) | 97% | 0.93 | 97% | 0.95 |

They disagreed on 48 of 1,988 sentences, and 7 more only on the kind. The number per PRD differed by 1 in the middle and by 6 at most. **This says that the same model repeats itself, not that it is right.**

**Checked by hand:** 84 sentences, 12 per set and persona. The verdict differs from the checker's own answer on **7 of 84 (8%)**: 4 of the 42 judged to need a mark, 3 of the 42 judged not to. Read again, 1 is a wrong verdict, 1 was the checker's mistake, and 5 are cases the criterion does not settle. The kind differs on 2 of the 38 both call a target. Nothing was corrected. The checker is the same model as the judges and had read the trial's verdicts, so this is not an independent check.

### Where the two sessions differed, and why

| Sentence | One session | The other | Not clear in the criterion |
|---|---|---|---|
| "저장한 견적서의 공유 링크를 만들고 버튼 한 번으로 복사한다." (after, run 1) | agreed: the option said the link is copied | open: one button was not confirmed | how much of the way a confirmed feature works is still confirmed |
| "링크를 연 사람은 로그인 없이 견적서 내용을 읽을 수만 있다." (before, run 3) | follows from accounts for freelancers only | open: never mentioned | what "follows directly" includes |
| "이름이 비어 있으면 등록을 막는다." (v0.2.2, persona 2, run 1) | follows from "이름만 받으면 돼요" | open: that it is required was not confirmed | the same |
| "견적 항목: 항목명, 수량, 단가, 금액, 순서" (v0.2.2, persona 3, run 2) | agreed in the summary | open: 금액 and 순서 are new | whether one small new part makes a whole line a target |
| "태블릿이 고장 나거나 브라우저 데이터를 지우면 기록이 사라지는 한계가 있다." (v0.2.2, persona 2, run 3) | decides nothing, explains a limit | open: the user was never told | whether a consequence of a decision is a decision |
| "If Slack returns an error, retry on later polls, up to 3 attempts in total, then log the failure." (v0.2.2, persona 1, run 1) | A: a reviewer may get no reminder | free: easy to change | visible only when something fails |

30 of the 48 are "follows directly" against "not confirmed". That is the weak spot of the criterion.

**To make it clearer** (proposals, not tested):

1. A decision needs one mark, where it first appears. Goals and acceptance criteria that repeat it need none; a new number in them does.
2. If the feature is confirmed, the usual way to use it (a button, a message that it worked, an empty field that is refused) is the agent's to decide. A rule, a limit, a default value or a loss of data is not.
3. A list of stored data is one decision. It needs a mark if it holds a kind of information the user did not mention, not for an ID or an order field.
4. Say whether a yes to a summary that calls something an assumption confirms it. If it does, its mark should go; if not, 45% instead of 42% of the sentences in v0.2.2 lack one.
5. Say what an announcement nobody objected to is ("자동 계산은 기본으로 넣을게요"). It counts as not confirmed here.
6. A limit or risk that follows from an unconfirmed decision belongs to that decision's mark.
7. Say whether a test condition such as a 375px screen is a promise. It counts as C here in most cases.

### Is it worth fixing, and where?

This part is an opinion.

**Yes, but it is smaller than 42% sounds, and it is about which sentences carry marks rather than how many.** About a quarter to a third of the decisions a user should check are not pointed out, among them stored data and hosting. About a third of the marks of v0.2.2 could go, or a sixth (66 of 407) if points agreed to as an assumption keep theirs.

1. **First the template (`references/prd-template.md`).** It says every unconfirmed item carries a mark, but not what an item is or what to do with repeats. Where the template asks for the mark in a section's own rules, few are missing (non-goals 2 of 37, metrics 2 of 24). Its rules for features, for the list of data, and for requirements and acceptance criteria do not mention it, and there marks are missing. This fits, but it is a correlation: those sections also differ in length and content.
2. **Semantic rule 5 (`references/quality-rules.md`) should say the same,** so that both use one criterion. Changing only rule 5 is not supported by this data: no run read the rules again after its draft, and the runs with a trace of a check still miss marks ([self-review.md](self-review.md)).
3. **The delivery message: no evidence for a change.** It lists what is marked, so a missing mark is missing there too. It was not measured here. If decisions are marked once, its list gets shorter by itself.

Not shown by this data: that a new wording would lead to better marks, or that users would check 24 of them. That needs new interviews.

### What to keep in mind

- **The judge applies the criterion strictly.** One unconfirmed part makes a whole sentence a target. A looser reading gives fewer decisions and probably a smaller share.
- Three runs per persona, and shares from 0% to 68% in one version. Before and after in adr-marks cannot be told apart, and the method set no rule for doing so.
- Every PRD has more than 10 sentences and decisions in total, but most B and C cells have fewer. Read those as counts.
- Judge, skill and hand check all use the same model.
- 104 sessions, none of them asked again: 62 votes (one PRD needed no third) and 42 groupings. 1,631,670 tokens, 714,751 of them output. The trial used 117,682 more.

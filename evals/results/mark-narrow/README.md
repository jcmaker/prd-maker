# How many decisions need a mark by a narrower rule?

For [#72](https://github.com/jcmaker/prd-maker/issues/72). This file fixes the method. It was committed before any PRD was judged by it. Results go below the line at the end.

**Status, added on 2026-12-27 after the result:** the maintainer merges [#74](https://github.com/jcmaker/prd-maker/pull/74) with the wording as measured, knowing that two of its four targets are missed. That decision does not rest on the values here. The next measurement this file was meant to prepare is not planned; see [what comes next](#what-comes-next). The method below is left as it was fixed.

## How to read this

- **This does not make [#74](https://github.com/jcmaker/prd-maker/pull/74) pass.** The rule was chosen after its result was known, and with the kinds of missing marks in view that the [review](../mark-once/README.md#independent-review) had listed. The targets of that measurement stay missed.
- **It is there to choose what goes into the next measurement.** To merge a change, a new measurement is needed, with the rule fixed before the runs.
- **It cannot say whether anything got better.** The v0.2.2 PRDs are not judged by this rule.

## What is judged

The nine PRDs of [feat-mark-once](../feat-mark-once/) (personas 1 to 3, three runs each). No new interview. The earlier judgements stay in [mark-once](../mark-once/); the new ones are in `after-narrow/`.

## The rule

The text the judges get is `CRITERION` and `KIND` in [narrow.py](../../narrow.py). A decision needs a mark if the user did not confirm it and the answer to this question is yes:

> If this is wrong, does it cause trouble for how the user works, for their money or for their customers, or does fixing it mean building it again?

| Kind | |
|---|---|
| 1 | Rules of the shop or the work: who may do what, who qualifies, what expires, limits of the business |
| 2 | Money: prices, tax, discounts, rounding |
| 3 | What customers or other people see or get |
| 4 | Failures nobody notices: an alert that is not sent, data that is dropped, and the user does not know |
| 5 | Deleting, keeping, losing data |
| 6 | Hard to reverse: stack, how and what kind of data is stored, login, hosting, outside services, payment, privacy |
| 7 | Numbers in the success metrics that the user did not give |
| 8 | Features and scope the skill added or left out itself, also in section 4 |

**Left to the agent:** contents and order of lists, layout, usual controls; the wording of messages, file names, internal names; numbers for testing in acceptance criteria, such as speed; details nobody sees that are cheap to change; what follows directly from the user's words.

**At the edges:**

- What people see on their own screens and lists while they work with the product is left to the agent. What is in a page, document or message that customers or others get is kind 3. The wording of an automatic message is left to the agent; who gets it and what it tells them is kind 3.
- Telling the user that something failed is left to the agent. What fails without the user knowing is kind 4.
- **Kind 8 counts.** The main value includes it; the value without it is given too.
- **Whether a teammate is one of the "other people" of kind 3 is open.** The judges say for each such sentence whether only teammates get it. The main value includes them; the value without them is given too.

- **Rules on a screen.** That something shows on a screen does not leave it to the agent. Rules of the work, money and losing data count on anyone's screen.

**Four points the rule left open, settled with the maintainer's side before any judging:**

- **A yes to the question that fits none of the kinds** is called `other`. It counts, the value without it is given too, and every such sentence is listed, to see whether a kind is missing.
- **If the person interviewed is not the one who uses the product** (persona 3 has it built for freelancers), the screens of those who use it for their own work are "their own". What their customers get is kind 3. Another reading of this would need a new judging.
- **What only appears in acceptance criteria** counts if it needs a mark. Test numbers are left to the agent already, so what remains are rules and limits. Mark-once did not count such a decision without a number. The scopes differ, so the comparison with it uses the value without them.
- **What fits several kinds** gets the first of 6, 7, 2, 5, 4, 3, 1, 8. So the value without kind 8 still has some of the exclusions of section 4: leaving out login or payment is kind 6. It is not "without section 4".

## What stays the same

Everything else is as in [mark-once](../mark-once/README.md), word for word in the prompt: what counts as confirmed (a yes to the summary confirms only what was asked and answered), two sessions and a third if they differ, how decisions are grouped, what a mark reaches, one mark per decision. The judges are not told about marks, sets, versions or earlier judgements. The examples in the prompt are about a recipe site, which none of the personas has. A third session is also asked for if the first two differ on whether only teammates get something.

## What is reported

- Decisions that need a mark per PRD: middle, range, average, per persona, next to the wide criterion of mark-once
- The share without a mark: in all, in section 6 and elsewhere, by kind; and the share of marks not needed
- The same without kind 8, without what only teammates get, without what fits no kind, and without what only appears in acceptance criteria
- How many marks a PRD would have if it followed this rule exactly: one per decision, and fewer if one mark covers several, as now
- Agreement of the first two sessions, and every sentence on which they differ

## To check by hand

By an independent reviewer, not by the agent that ran this. No judgement is changed because of it.

- **Every decision without a mark** (`narrow.py missing`).
- **18 sentences** without a mark that the judges left to the agent or said to follow from what is confirmed: 2 per PRD, drawn by code with the seed `issue-72 narrow` plus set, persona and run (`narrow.py sample`).

## Trial

One PRD that is not among the nine, [feat-adr-header](../feat-adr-header/) persona 1 run 1, is judged first, to see that it works. Its tokens count towards the limit. If anything has to change after it, that is written here.

Nothing was changed. The first two sessions agreed on 96% of 93 sentences (kappa 0.91). 6 sessions, 80,277 tokens. Its judgement is not kept here.

## Limit on tokens

At most 1,000,000 in all, cache reads and the trial included. A PRD is started only if 130,000 tokens, more than any has cost so far, still fit.

## Running it

```bash
python3 evals/narrow.py judge after-narrow=evals/results/feat-mark-once --only 1,2,3
python3 evals/narrow.py report --set after-narrow
python3 evals/narrow.py missing --set after-narrow
python3 evals/narrow.py sample --set after-narrow
```

---

## Result

**These values do not make #74 pass, and do not show an improvement.** The rule was chosen after the result was known; see [how to read this](#how-to-read-this).

By the narrower rule a PRD has about 24 decisions that need a mark instead of 29. 17% of them have none, instead of 22%. **Nearly all of the gap is in section 6:** 33 of the 37.

| Nine PRDs | Narrow | Narrow, comparable¹ | Wide |
|---|---|---|---|
| Decisions that need a mark, per PRD: middle (range) | **25 (12–39)** | 25 (12–38) | 31 (16–41) |
| average | 23.7 | 23.4 | 29.3 |
| Persona 1 | 28 (25–39) | 28 (25–38) | 32 (31–41) |
| Persona 2 | 13 (12–14) | 13 (12–14) | 22 (16–22) |
| Persona 3 | 29 (22–31) | 29 (21–31) | 36 (28–36) |
| Without a mark | **37 of 213 (17%)** | 36 of 211 (17%) | 58 of 264 (22%) |
| Marks not needed | **50 of 219 (23%)** | 51 of 219 (23%) | 23 of 219 (11%) |

¹ The two rules do not count the same: the narrow one also counts decisions that only appear in acceptance criteria, the wide one only if they bring a number. This column leaves out all that only appear there.

| Without a mark | Narrow | Wide |
|---|---|---|
| Persona 1 | 20 of 92 (22%) | 23 of 104 (22%) |
| Persona 2 | 5 of 39 (13%) | 16 of 60 (27%) |
| Persona 3 | 12 of 82 (15%) | 19 of 100 (19%) |
| **First appears in section 6** | **33 of 91 (36%)** | 52 of 133 (39%) |
| First appears elsewhere | 4 of 122 (3%) | 6 of 131 (5%) |

More marks are "not needed" because they were set by the wide rule, which the template still has. 23 of the 50 stand on what is now left to the agent, 16 on what follows or decides nothing (8 each), 7 on repeats, 2 on confirmed points, 2 on sentences that are not decisions.

### By kind

| Kind | Decisions | Without a mark | First appears in section 6 | Without a mark |
|---|---|---|---|---|
| 1 rules of the work | 54 | 4 (7%) | 22 | 4 |
| 2 money | 10 | 2 | 4 | 2 |
| **3 what others see or get** | 40 | **16 (40%)** | 33 | 15 |
| **4 silent failures** | 11 | **5 (45%)** | 11 | 5 |
| 5 deleting, keeping, losing data | 8 | 0 | 4 | 0 |
| 6 hard to reverse | 54 | 6 (11%) | 8 | 5 |
| 7 numbers in success metrics | 12 | 2 | 3 | 0 |
| 8 features and scope added or left out | 23 | 2 (9%) | 6 | 2 |
| other | 1 | 0 | 0 | 0 |

Kinds 3 and 4 make up 21 of the 37.

**Examples without a mark** (all 37: [missing.md](missing.md)):

| Kind | |
|---|---|
| 1 | "Start the wait at the later of the review request time and the time the PR was last marked ready for review." (persona 1, run 1) |
| 2 | "원 단위로 반올림한 항목 금액을 모두 더해 항목 합계를 구한다." (persona 3, run 2) |
| 3 | "고객 화면은 읽기 전용이며 발신자 정보, 고객 이름, 제목, 작성일, 유효기간, 항목, 공급가액, 부가세, 합계, 메모를 보여준다." (persona 3, run 3) |
| 4 | "If a reviewer has no Slack mapping, log a warning with the GitHub username and continue with the others." (persona 1, run 1) |
| 6 | "로그인한 사용자는 자기 견적서만 조회, 수정, 삭제할 수 있다." (persona 3, run 2) |
| 7 | "Requests to GitHub teams and requests that end without a review are left out of the median." (persona 1, run 3) |
| 8 | "Provide a dry-run command that prints each waiting request, its reviewer, and its working hours waited" (persona 1, run 2) |

**A yes that fits none of the kinds** was found once, and it has a mark: "**기기:** 작성 화면은 컴퓨터 위주, 고객 화면은 휴대폰과 컴퓨터 모두 지원 — 여러 줄 입력은 컴퓨터가 편하고 고객은 카톡에서 링크를 열기 때문이다." (persona 3, run 1, sentence 31). If a kind is missing, it is which devices are supported.

### Read in other ways

| | Decisions, per PRD | Without a mark | In section 6 | Marks not needed |
|---|---|---|---|---|
| **As measured** | 213, 23.7 | 37 (17%) | 33 of 91 | 50 of 219 (23%) |
| Without kind 8 | 192, 21.3 | 36 (19%); corrected²: 35 of 190 (18%) | 31 of 85 | 67 of 219 (31%) |
| Without what only teammates get | 194, 21.6 | 29 (15%) | 26 of 75 | 61 of 219 (28%) |
| Without both | 173, 19.2 | 28 (16%); corrected²: 27 of 171 (16%) | | 78 of 219 (36%) |

² Kind 8 was left out sentence by sentence. That turned one decision that has a mark into a missing one (persona 1, run 2, [84] and [97]: the mark is on 84, and only 97 stayed in). The corrected values leave out whole decisions. The review found this.

- **Without kind 8 is not without the exclusions of section 4.** Those about login, payment and the like are kind 6 and stay in.
- **Teammates** matter only for persona 1: 19 decisions, 8 of them without a mark. That is half of the 16 missing ones of kind 3. The other 8 go to customers (persona 3).

### Marks per PRD by this rule

One mark per decision would be **23.7 per PRD** (persona 1: 30.7, persona 2: 13.0, persona 3: 27.3), against 24.3 now. If one mark covered as many decisions as today, it would be 22.3. So the narrower rule hardly makes the list shorter. It moves marks: about 5.6 per PRD go, about 4.1 decisions per PRD get one.

### Agreement

- Needs a mark: the first two sessions agree on 97% of 854 sentences, kappa 0.94 (wide: 95%, 0.89). Which kind: 95%, kappa 0.94. Where it comes from: 98%, kappa 0.93. Of 153 pairs of sentences put together by either grouping, 143 by both. No session disagreed on the track.
- They differ on 23 sentences, all in [summary.md](summary.md). Typical:

| Sentence | Sessions 1 / 2 / 3 |
|---|---|
| "When no PRs are waiting, post a one-line message saying so." (persona 1, run 2) | left to the agent / what others get / left to the agent |
| "손님 정보와 도장 개수는 바뀌는 즉시 기기에 저장한다." (persona 2, run 3) | left to the agent / hard to reverse / hard to reverse |
| "고객 이름과 항목 1개 이상이 있어야 저장할 수 있다." (persona 3, run 2) | left to the agent / rule / left to the agent |
| "링크 화면이 검색 엔진에 노출되지 않도록 `noindex`를 설정한다." (persona 3, run 2) | left to the agent / what others see / left to the agent |

- The last one shows a limit: the same decision was left to the agent in run 2, and counted as kind 3 in runs 1 and 3.
- All 692 quotes are in the interviews word for word.

### Opinion: is a change of structure needed?

**Matching the wording of the template is needed, but probably not enough. I would test it together with one line per phase that lists what is not confirmed.**

- **The gap is small in number:** 4.1 decisions per PRD, 3.7 of them in section 6. Two kinds make up more than half, and the template names neither. That speaks for better wording.
- **But the template already asks for these marks in section 6,** and a third of them is missing there, against 3% elsewhere. The wording tried in #74 did not lower that share by the wide rule (31% before, 39% after). In section 6 a rule is written as one of many requirements, and nothing makes the skill stop at it. A line per phase would.
- **How far it has to go:** for 10% of 213, at most 21 may be missing. If the other sections stay at 4, section 6 has to come down from 33 to 17, about half.
- **What would change with narrower wording alone:** fewer marks nobody needs. Nothing here shows that it also brings the missing ones.

**What nine PRDs can say:** the gap is in section 6 (36%; 95% range 28% to 50% when the runs are drawn again), and the total is above 10% (14% to 21%). They cannot say which of the two changes would close it, or anything firm about single kinds or about persona 2, which has only 6 decisions in section 6. The ranges do not cover errors that all judges share.

### Independent review

Done after the result, by a reviewer who did not run this measurement. **No judgement, no saved result and no rule was changed because of it.** The reviewer is a separate session of Opus 5.6, a model of the same family as the judges, and may be wrong in the same direction.

**The 37 decisions without a mark, all read:** 20 right, 6 wrong, 11 open to debate. The 6 wrong ones need no mark:

| Persona, run | Sentence | |
|---|---|---|
| 1, run 2 | [44] | polling every 5 minutes |
| 2, run 2 | [45] | saving at once |
| 2, run 3 | [53] | saving at once: left to the agent |
| 2, run 3 | [56] | installing and working offline |
| 3, run 2 | [45] | only one's own quotes: already marked in section 5 |
| 3, run 2 | [63] | amounts in an example, not a decision |

| Without a mark | In all | First appears in section 6 | Elsewhere |
|---|---|---|---|
| As measured | 37 of 213 (17.4%) | 33 of 91 (36.3%) | 4 of 122 |
| Without the 6 | 31 of 207 (15.0%) | 27 of 85 (31.8%) | 4 of 122 |
| Without the 6 and the 11 | 20 of 196 (10.2%) | | |

**This does not mean that the target of 10% is reached.** Only decisions counted as missing were taken out. Errors in the other direction were not, so these values come out too low.

**The 18 sentences without a mark:** 0 wrong, 1 open to debate (persona 1, run 1, [69]). They are 18 of 266, so up to about 15% of the 266 could still be wrong (95%, one-sided).

**Marks not needed:** 12 of the 50, drawn at random: 8 right, 1 wrong, 3 open to debate. The method had not asked for this check.

**Another opinion on the wording.** The reviewer does not fully share "probably not enough" [above](#opinion-is-a-change-of-structure-needed):

- The 31% and 39% are values of the wide rule, and the difference cannot be told from chance.
- The wording of #74 never named kinds 3 and 4. Without the 6 wrong ones, these two kinds miss 20 of 44 marks in section 6, all others 7 of 41. This can be read as room to improve by wording.
- But this comparison was made after seeing the result, and the numbers are small.

### What comes next

**Nothing more is tested now.** Two ways that were not tried are kept in [#72](https://github.com/jcmaker/prd-maker/issues/72): wording that names kinds 3 and 4, and one line per phase that lists what is not confirmed. This is taken up again if real users complain. Showing that either one works would need a new measurement, with its targets fixed before the runs.

**Decided by the maintainer on 2026-12-27: what only teammates see is left to the agent.** A teammate who gets no alert at all is still a silent failure (kind 4). This applies from the next time this rule is used. The saved judgements and all values here stay as they are. The skill's wording does not follow it.

**Still to make clear before this rule is used again:**

- trying again after an error: which kind is it, or is it left to the agent?
- keeping a page out of search engines
- how a success metric is measured
- how to group a sentence in section 6 that spells out a decision marked in section 5

### Run and tokens

- The judging stopped once at a usage limit, after three PRDs, and went on less than two hours later, when the limit was lifted. All finished sessions were kept. Three sessions were cut off and asked again.
- 47 sessions for the nine PRDs: 772,047 tokens. With the trial 852,324. What the three cut-off sessions used was not recorded; counted at 35,000 each it is at most 957,324, below the limit of 1,000,000.
- After the judging only one label in the report was changed ("Which kind?" instead of "A, B or C?").

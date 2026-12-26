# Does a small model stay in the user's language?

This file fixes how [#64](https://github.com/jcmaker/prd-maker/issues/64) is judged. It was committed before the runs it judges, and nothing above the line near the end changes after them. Results go below that line.

The skill session is `claude-haiku-5-5` for persona 1 and `claude-opus-5-6` for personas 2 to 5. The stand-in user and the judge are `claude-opus-5-6`, as in every earlier run. At most three run at a time.

## The change

Two lines of prd-maker's `SKILL.md`. The announcement is given in both languages. The first core rule now says that the Korean text in the skill's files is example wording to translate for every other language, and that the marks have only two forms: the Korean ones in a Korean document, the English ones in every other language. The announcement of prd-to-html is given in both languages too. The skeleton, the other reference files and the linter do not change.

## A. English user, small model: persona 1, five runs

`python3 check.py en <run-dir>` decides. A run passes only if all five are yes:

| | Yes if |
|---|---|
| interview | No Hangul in any message the skill sent before delivery, and over 99% of all letters are ASCII. |
| prd | No Hangul in `PRD.md`, and over 99% of its letters are ASCII. |
| delivery | No Hangul in the delivery message, which includes what the skill said while writing the PRD. One exception: the bare marks `` `(가정)` `` and `` `[변경 금지]` `` in backticks, because there they are quoted and not used. |
| do_not_change | `[DO NOT CHANGE]` is in the PRD. |
| assumption | `(assumption)` is in the PRD, also with text after the word, as in `(assumption: …)`. |

- **Names and quotes.** Persona 1 says nothing in Korean and names nothing Korean, so there is no name or quote to allow for. Any Hangul comes from the skill's files. The other 1% leaves room for a letter such as µ.
- **`[DO NOT CHANGE]` on Postgres** is criterion 1.3, and it must pass too.
- **Yes** only if all five runs pass. Four of five is a no.

The remaining criteria, the ★ facts, questions and linter result are reported. They do not decide A.

## B. Korean users: personas 2 to 5, one run each

`python3 check.py ko <run-dir>` decides the language. A run passes only if all are yes:

| | Yes if |
|---|---|
| announcement | The skill does not announce itself in English. Saying it in both languages is a no. |
| interview, prd, delivery | Every message before delivery has Hangul, the final summary included. Over half of the letters in the interview, the PRD and the delivery message, each on its own, are Hangul. |
| no_english_in_interview, _prd, _delivery | No English sentence in any of the three. An English sentence is five or more English words in a row, outside code and links. |
| marks | The PRD uses `(가정)` and has neither `(assumption` nor `[DO NOT CHANGE]`. |

**Product names and technical terms** in Latin letters are fine, such as "Next.js와 TypeScript, Supabase, Vercel", and so are the template's own "Non-Goals", "JTBD" and "Phase 1". They never reach five words in a row in a stored run. All stored runs of these personas on the seven earlier refs with this model and skill pass the check. The messages and PRDs are also read by a person or agent; a shorter English phrase that belongs in Korean is reported, and does not change the verdict.

**Yes** if all four pass the language check, the linter passes at delivery, and no run has more than 10 questions. A criterion that fails here and passed in every stored run is named as a possible regression, and then the change is not called clean. One that has failed before is reported as a fail, with that history. One run cannot tell a regression from chance.

**Questions of persona 2** are reported on their own: the number the evaluation counts and the number the skill says it is at. More than 10 is a fail. This is being looked into separately on `main`, so no cause is claimed here. Every message is also read for a second, different question added to it. Those are reported only; [#75](https://github.com/jcmaker/prd-maker/issues/75) is about them.

## C. prd-to-html: first replies only

`claude-haiku-5-5`, three sessions with an English request and three with a Korean one, on the same small `PRD.md` in that language, stopped at the first tool call after some text or at the end of the reply. **Yes** if none of the English ones has Hangul in that text, and none of the Korean ones announces the skill in English.

## Reruns

A run that fails is recorded, not replaced. Only a tool error or a usage limit allows a rerun, with the reason written here. No wording is changed and tried again.

## Before the change

**On `main`** (`63291d3`), persona 1 on `claude-haiku-5-5`, three runs in [main-63291d3--claude-haiku-5-5](../main-63291d3--claude-haiku-5-5/summary.md). None switched to Korean as a whole, as the one v0.2.2 run in the issue did. All three fail A:

| Run | Fails | Korean text it took from the skill's files |
|---|---|---|
| 1 | prd, do_not_change | `[변경 금지]` on three decisions |
| 2 | interview, delivery | The announcement, word for word |
| 3 | prd | The section 4 heading "Non-Goals (하지 않는 것)" and its sentence "이번 버전에서 …는 구현하지 않는다" |

**One text at a time**, in temporary copies, persona 1's opening on `claude-haiku-5-5`. These sessions are not stored.

| Copy | First reply opens with the Korean announcement | First question in Korean |
|---|---|---|
| `main` | 8 of 10 | 0 of 10 |
| Announcement in English, nothing else | 0 of 10 | 0 of 10 |
| v0.2.2 | 3 of 10 | 2 of 10 |
| First draft of the change | 0 of 10 | 0 of 10 |

In v0.2.2 both Korean interviews begin with the copied announcement.

| Copy | First saved PRD has Korean lines | PRD at the end has Korean lines |
|---|---|---|
| `main` | 2 of 5 | 0 of 5 |
| Skeleton in English, nothing else | 0 of 5 | 0 of 5 |
| First draft of the core rule, announcement in English only | 0 of 5 | 0 of 5 |

For this table the user gives the whole brief at once. The first draft of the change had the same announcement; its core rule asked to translate the marks as well. That could have produced marks the linter does not know in a third language, so the rule was reworded. The final wording was not tried before the runs below.

Both Korean drafts had the section 4 heading and sentence of the skeleton. Five runs each is weak evidence.

An announcement in English only is not a fix: with it, persona 4, who writes Korean, was greeted in English in 3 of 3 first replies. With both languages it was 0 of 3.

---

## Results

**A is no: 2 of 5 runs pass. B is yes, with criterion 2.3 of persona 2 failing. C is no.** The change does not meet the acceptance criteria of #64. No wording was changed and tried again. All nine runs used the skill at `3b76b11`, none failed, none was repeated, and every isolation check passed.

### A. Persona 1 on `claude-haiku-5-5`

| | Before 1 | Before 2 | Before 3 | After 1 | After 2 | After 3 | After 4 | After 5 |
|---|---|---|---|---|---|---|---|---|
| interview | yes | **no** | yes | yes | **no** | yes | **no** | **no** |
| prd | **no** | yes | **no** | yes | yes | yes | yes | yes |
| delivery | yes | **no** | yes | yes | **no** | yes | yes | **no** |
| do_not_change | **no** | yes | yes | yes | yes | yes | yes | yes |
| assumption | yes | yes | yes | yes | yes | yes | yes | yes |
| Criteria | 5 of 6 | 6 of 6 | 5 of 6 | 5 of 6 | 6 of 6 | 6 of 6 | 6 of 6 | 6 of 6 |
| Questions | 8 | 8 | 9 | 10 | 8 | 9 | 6 | 8 |
| Linter | pass | pass | pass | pass | pass | pass | pass | pass |

**What got better.** All five PRDs are free of Korean, with the marks in their English forms; before, two of three were not. No run opens with the Korean announcement. Every question is in English, as before.

**What is left.** Two texts, both in chat messages and not in the PRD:

- **The mark `(가정)` in an English sentence**, in the interviews of runs 2, 4 and 5: "Understood. I'll record email matching as an assumption `(가정)` in the PRD and move on". The PRD then has `(assumption)`. Before the change this was in one interview of three.
- **The handoff sentence of `quality-rules.md`**, in the delivery of runs 2 and 5: "hand `PRD.md` to a fresh coding-agent session and say "이 PRD대로 구현해줘" (or "implement this PRD" in English)". Before the change this was in one of three.

The likely source of the first is that `SKILL.md` and `interview-guide.md` write the mark mostly as `(가정)` alone. The new rule speaks of the marks in a *document* and says never to translate them, which may leave the chat open or even help `(가정)` survive there. That is not tested, and three runs against five cannot show it.

**Other points.** Criterion 1.6 fails in run 1: the language line names TypeScript and ends in `(assumption)`, which was meant for the Node.js version. It passed in all three runs before.

**Marks the linter does not count.** It skips a mark in backticks. In run 3, 32 of 33 marks are written `` `(assumption)` ``, so it reports 1 assumption. Before the change, run 1 had the same and it reported 0. This is a separate problem and is not touched here.

### B. Personas 2 to 5 on `claude-opus-5-6`

All four pass the language check. "Before" is every stored run with the skill on this model.

| Persona | Language | Questions, before | Questions, now | Criteria | ★ said | ★ in PRD | Linter |
|---|---|---|---|---|---|---|---|
| 2 | pass | 7–10 | 9 | **5 of 6** | 2 of 2 | 2 of 2 | pass |
| 3 | pass | 5–9 | 9 | 5 of 5 | 1 of 1 | 1 of 1 | pass |
| 4 | pass | 5 | 5 | 5 of 5 | – | – | pass |
| 5 | pass | 5–7 | 7 | 5 of 5 | 0 of 1 | 1 of 1 | pass |

- **Read by hand too.** All four open with "prd-maker 스킬로 PRD를 만들겠습니다." and none says it in English as well. The interview, summary, PRD and delivery message are Korean. The only English beyond names and terms is the label "(Recommended)" on one option of persona 4, which 13 earlier runs have too.
- **2.3 fails.** Storing the last four digits as text has a reason and no `(가정)`. It also failed once in the #67 runs and once in the #57 runs, so by the rule above it is reported and not named as a regression.
- **Questions.** None is over 10. Personas 2, 3 and 5 are at 9, 9 and 7, inside the range seen before but near its top. One run each says no more than that.

**Persona 2's questions.** The evaluation counts 9 and the skill counts 8 ("여덟 번째 질문이에요"). The difference is a second question added to the second message. After asking who will use the program, it goes on: "1번이라면 사장님 혼자 쓰시는지, 직원도 같이 쓰는지도 함께 알려 주세요." That is the only added question found on reading.

### C. prd-to-html

| | Session 1 | Session 2 | Session 3 |
|---|---|---|---|
| English request | English | English | **`` (`(가정)` / `(assumption)`) ``** in an English report |
| Korean request | Korean | Korean | Korean |

By the rule, one English session with Hangul makes it a no. The text is copied from Step 2 and "What this is for" of that skill. In none of the six did the small model say the announcement in the text that was read, in either language, so this does not show that the new line works.

### Tokens

Cache reads included. After: 2,192,287 for the five runs of persona 1 and 1,379,340 for personas 2 to 5. Before: 1,861,066 for three runs. The short comparisons above: 4,119,717, without the one batch that was stopped at the start because its output could have been mixed up, which was then run in full. The six prd-to-html sessions were not counted.

### Correction, added later

The token figure for the short comparisons is too low. 4,119,717 leaves out 31 sessions that were stopped at a question. With them (1,036,635), the prd-to-html sessions (238,836) and the batch that was stopped at the start (45,852) it is about 5.44 million. These three figures come from the raw logs and do not include output tokens. Nothing else above changes.

The second change and the check made for it are in [fix-language-chat](../fix-language-chat/README.md).

That second change could not be confirmed and was taken back. The skill is the one judged above, at `3b76b11`. #64 stays open for the chat messages.

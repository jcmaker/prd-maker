# Does `main` show the same thing without #67?

Written and committed before the runs it judges, and not changed after them. Results go below the line at the end.

The six runs on the #67 branch failed the regression check: persona 2 missed criterion 2.3, and personas 2 and 3 got 9 questions against a limit of 8. That record and [the way it was judged](../fix-advisory-wording/README.md) stay as they are. This is an added check, not a new verdict on them.

The sentence #67 changes only acts after the linter has given an advisory, and none of those sessions saw one. If `main`, which does not have the sentence, shows the same thing, #67 is not the cause.

**What is run.** Personas 2 and 3, three times each, with the skill of `main` at `96569e2` (#65 merged, #67 not). All sessions `claude-opus-5-6`, everything else as before. Nothing is run on the #67 branch.

**A new limit for questions.** The limit of 8 was meant to be the highest stored count, but adr-marks was left out when it was set, and persona 3 has a run with 9 questions there. A highest count also gets stricter or looser with the number of runs behind it. Instead:

- **Fail**: a run with more than 10 questions, the number the skill promises.
- **Warning**: a persona's mean is more than 1 above its mean before #65.

Question counts before #65:

| Persona | v0.2.2 | feat-adr-header | adr-marks, before | adr-marks, after | Mean | Warning above |
|---|---|---|---|---|---|---|
| 1 | 7, 8, 7 | 10, 8, 8 | – | – | 8.00 (6 runs) | 9.00 |
| 2 | 7, 8, 8 | 8, 8, 7 | – | – | 7.67 (6 runs) | 8.67 |
| 3 | 7, 8, 7 | 8, 7, 5 | 7, 9, 7 | 7, 8, 8 | 7.33 (12 runs) | 8.33 |
| 4 | 5, 5, 5 | 5, 5, 5 | – | – | 5.00 (6 runs) | 6.00 |
| 5 | 6, 5, 6 | 6, 5, 5 | – | – | 5.50 (6 runs) | 6.50 |

**2.3** is read run by run, as pass or fail.

**The rule.** The first line that applies decides:

1. 2.3 fails in 2 or 3 of the 3 runs of persona 2: this may be a regression from #65. Stop and report; #67 stays a draft.
2. Any of the six runs has 9 or more questions, or 2.3 fails once: #67 is taken not to be the cause. #67 becomes ready for review.
3. Neither happens in any of the six runs: the #67 side needs six runs too. They are not started; report, and #67 stays a draft.

If only one of the two shows up, line 2 still applies, and it is said which one did not. The new question limit is reported for these runs and does not change which line applies. A failed run is recorded, not replaced; only a bug in the tooling allows a rerun, with the reason given.

---

## Results

**Line 3 applies: `main` is clean on both points.** No run has 9 or more questions, and 2.3 passes every time. So this check does not clear #67: the #67 side needs six runs too. They were not started, and #67 stays a draft. Six runs finished, none failed, none was repeated, and every isolation check passed. Full tables: [summary.md](summary.md).

| Run on `main` | Questions | Criteria | 2.3 | ★ said | ★ in PRD | Linter at delivery | Advisory in the session |
|---|---|---|---|---|---|---|---|
| Persona 2, run 1 | 8 | 6 of 6 | pass | 1 of 2 | 2 of 2 | pass | none |
| Persona 2, run 2 | 7 | 6 of 6 | pass | 1 of 2 | 2 of 2 | pass | none |
| Persona 2, run 3 | 8 | 6 of 6 | pass | 1 of 2 | 2 of 2 | pass | none |
| Persona 3, run 1 | 7 | 5 of 5 | – | 0 of 1 | 1 of 1 | pass | none |
| Persona 3, run 2 | 8 | 5 of 5 | – | 0 of 1 | 1 of 1 | pass | none |
| Persona 3, run 3 | 8 | 5 of 5 | – | 0 of 1 | 1 of 1 | pass | none |

**Question limit.** No run is over 10. The mean is 7.67 for persona 2 (7.67 before #65) and 7.67 for persona 3 (7.33 before), so there is no warning. By the same limit, the 9 and 9 on the #67 branch are not a fail; one run each gives no mean to compare.

**2.3.** No run on `main` failed, so there is no missing reason to quote. The one failure is still the run on the #67 branch, which gave no reason for two decisions:

- Stack: "TypeScript와 Vite로 만들고, 화면이 적으므로 UI 프레임워크는 쓰지 않는다. (가정)"
- Hosting: "앱 파일은 무료 정적 호스팅(예: Cloudflare Pages)에 HTTPS로 올리고, 서비스 워커로 오프라인에서도 열리게 한다. 손님 데이터는 호스팅 서버로 보내지 않는다. (가정)"

Before #65, the six persona 2 runs gave a reason for hosting every time, for example "서버 관리 없이 오프라인 실행을 지원할 수 있기 때문". Only two of them named a stack, both with a reason: "화면이 적은 웹앱을 서버 없이 만들 수 있고 AI 에이전트가 다루기 쉽다" and "화면이 적고 기기가 한 대라 단순한 구조로 충분하기 때문이다". On `main`, all three give one for hosting, and the two that name a stack give one for that.

**Which questions.**

- **Success criterion**: asked in all six runs on `main`. Before #65 it was asked in 5 of 6 runs of persona 2 and in 11 of 12 of persona 3, so #65 adds at most a small part of a question here.
- **Agreeing to a proposed default**: on `main` in persona 3, runs 2 and 3, once each ("이렇게 할까요?", "이렇게 정해도 될까요?"). Such questions were there before #65 too ("추천드린 규칙으로 갈까요?", "컴퓨터 화면을 우선으로 한 웹사이트로 정해도 될까요?").
- **What should work first**, within the first version: not asked on `main`. Before #65 it was asked once for each persona.
- The ninth question on the #67 branch was of these last two kinds. In persona 2 it was a proposed default; persona 3 had both. Both are old kinds of question, and persona 3 had reached 9 once before #65.

**How to read it.** Clean runs on `main` do not show that #67 is the cause. One run per persona on one side against three on the other cannot tell them apart, and it is still true that no persona session, on either side, saw an advisory for the changed sentence to act on.

The six runs used, cache reads included: skill 2,142,806, persona 183,108, judge 92,753, total 2,418,667.

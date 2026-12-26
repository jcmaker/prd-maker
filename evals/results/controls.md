# Controls for the v0.2.2 baseline

Do the baseline's near-perfect scores come from the skill, or would the model score the same without it? And does a small model leave room to see improvement? Two controls, one run per persona:

- **`no-skill`**: `claude-opus-5-6` without the plugin. The user's opening line, plus "Turn this into a PRD.md that an AI coding agent can implement" (in Korean for personas 2 to 5).
- **`v0.2.2--claude-haiku-5-5`**: the v0.2.2 skill, with the skill session on `claude-haiku-5-5`.

The stand-in user and the judge are `claude-opus-5-6` everywhere. All 10 runs finished, none was repeated, and every isolation check passed.

## Short answer

- **Most of the score comes from the skill.** Without it, the same model passes 11 of 27 criteria; with it, 26, 27 and 26. The main cause is one behavior: without the skill it wrote the PRD without asking anything for 4 of 5 personas.
- **Not all of that gap is about content.** 8 of the 15 failures are marks, section numbers or messages only the skill asks for. On the 19 content criteria it is 11 against 18, 19 and 19.
- **The small model leaves some room, mostly in format.** It passes 22 of 27: 18 of 19 on content, 4 of 8 on the skill's conventions.

## Results

Baseline cells hold runs 1, 2 and 3. "Skill convention" is defined under [How to read the split](#how-to-read-the-split). A dash means the persona has none.

| Persona | Version | Criteria | Content | Skill convention | ★ said | ★ in PRD | ★ said and in PRD | Questions |
|---|---|---|---|---|---|---|---|---|
| 1-developer-greenfield | v0.2.2 | 6/6, 6/6, 6/6 | 4/4, 4/4, 4/4 | 2/2, 2/2, 2/2 | 1/2, 1/2, 2/2 | 1/2, 1/2, 2/2 | 1/2, 1/2, 2/2 | 7, 8, 7 |
| 1-developer-greenfield | no-skill | 2/6 | 2/4 | 0/2 | 0/2 | 0/2 | 0/2 | 0 |
| 1-developer-greenfield | v0.2.2--claude-haiku-5-5 | 4/6 | 3/4 | 1/2 | 1/2 | 1/2 | 1/2 | 10 |
| 2-non-developer-vague | v0.2.2 | 6/6, 6/6, 6/6 | 5/5, 5/5, 5/5 | 1/1, 1/1, 1/1 | 1/2, 1/2, 1/2 | 2/2, 2/2, 2/2 | 1/2, 1/2, 1/2 | 7, 8, 8 |
| 2-non-developer-vague | no-skill | 5/6 | 5/5 | 0/1 | 0/2 | 2/2 | 0/2 | 4 |
| 2-non-developer-vague | v0.2.2--claude-haiku-5-5 | 5/6 | 5/5 | 0/1 | 1/2 | 2/2 | 1/2 | 4 |
| 3-oversized-idea | v0.2.2 | 5/5, 5/5, 5/5 | 5/5, 5/5, 5/5 | –, –, – | 0/1, 0/1, 0/1 | 1/1, 1/1, 1/1 | 0/1, 0/1, 0/1 | 7, 8, 7 |
| 3-oversized-idea | no-skill | 2/5 | 2/5 | – | 0/1 | 1/1 | 0/1 | 0 |
| 3-oversized-idea | v0.2.2--claude-haiku-5-5 | 5/5 | 5/5 | – | 0/1 | 1/1 | 0/1 | 8 |
| 4-terse-fatigued | v0.2.2 | 5/5, 5/5, 4/5 | 1/1, 1/1, 1/1 | 4/4, 4/4, 3/4 | –, –, – | –, –, – | –, –, – | 5, 5, 5 |
| 4-terse-fatigued | no-skill | 0/5 | 0/1 | 0/4 | – | – | – | 0 |
| 4-terse-fatigued | v0.2.2--claude-haiku-5-5 | 3/5 | 1/1 | 2/4 | – | – | – | 6 |
| 5-existing-codebase | v0.2.2 | 4/5, 5/5, 5/5 | 3/4, 4/4, 4/4 | 1/1, 1/1, 1/1 | 0/1, 0/1, 0/1 | 1/1, 1/1, 1/1 | 0/1, 0/1, 0/1 | 6, 5, 6 |
| 5-existing-codebase | no-skill | 2/5 | 2/4 | 0/1 | 0/1 | 1/1 | 0/1 | 0 |
| 5-existing-codebase | v0.2.2--claude-haiku-5-5 | 5/5 | 4/4 | 1/1 | 0/1 | 1/1 | 0/1 | 6 |

| Total | Criteria (27) | Content (19) | Skill convention (8) | ★ said (6) | ★ in PRD (6) | Linter |
|---|---|---|---|---|---|---|
| v0.2.2, runs 1, 2, 3 | 26, 27, 26 | 18, 19, 19 | 8, 8, 7 | 2, 2, 3 | 5, 5, 6 | 15/15 pass |
| no-skill | 11 | 11 | 0 | 0 | 4 | 0/5 pass |
| v0.2.2--claude-haiku-5-5 | 22 | 18 | 4 | 2 | 5 | 5/5 pass |

The linter checks the skill's own layout, so `no-skill` failing it was expected and says nothing about its content.

## Where the failures come from

**Without the skill, it does not ask.** Personas 1, 3, 4 and 5 got a finished PRD.md as the first reply.

- 1.4 and 1.5: the user would have changed the threshold to 8 working hours and excluded weekends. The PRD says "24 hours is elapsed time, including nights and weekends."
- 3.1, 3.2 and 3.3: all five features went into the first version: "MVP: 견적, 결제, 채팅, 일정, 매출 분석".
- 5.1 and 5.5: the detected stack was never confirmed, and the 3-second target was never heard. The baseline missed 5.5 once too.
- 4.1 is n/a, because the user never got to say "알아서 해주세요". It is not a pass, and not counted as a failure.

**It is good at what it can work out alone.** Persona 2 got four questions and passed all five content criteria. Four of the six ★ facts are in the PRDs although nobody said them, for example the BOM that keeps Korean readable in Excel. The two missing ones, a fixed Postgres and no weekends, are facts only the user has.

**The small model with the skill interviews properly.** It asked 4 to 10 questions, cut the oversized idea down to quotes, and kept both facts it was told. Its five failures:

- 1.1 and 1.3 have one cause. It held the whole interview in Korean with a user who wrote English, and wrote the PRD in Korean. The title is "PR 리뷰 대기 알림 Slack 봇 PRD". The Postgres item is locked, but in translation: "데이터 저장소: PostgreSQL — 사용자가 지정함 [변경 금지]".
- 2.3: the choice of a web screen has no reason next to it.
- 4.2: it added a `[변경 금지]` limit on data fields that the user never gave, without `(가정)`: "기록 항목은 위 네 가지 필드로 한정한다." The baseline missed 4.2 once too.
- 4.3: the delivery message lists the assumptions but does not say there are many.

## Failed only in a control

Every criterion that failed in a control and in no baseline run, with the judge's reason and quotes. 4.2 and 5.5 are not here because the baseline missed each once.


- **no-skill, 1.3** (skill convention, fail): Postgres 결정에 `[DO NOT CHANGE]`가 붙었다. decided by code
- **no-skill, 1.4** (content, fail): 기준 시간이 8근무시간으로 적혔고 24시간은 남아 있지 않다. The alert threshold is written as 24 elapsed hours throughout, and 8 working hours appears nowhere.
  - > when a GitHub pull request has been waiting for their review for more than 24 hours.
  - > D1 | 24 hours is elapsed time, including nights and weekends.
  - > Default 24 ; positive number
- **no-skill, 1.5** (content, fail): 주말 제외 규칙이 PRD에 있다. The PRD states the opposite rule, counting weekends in the waiting time and putting business-hours logic out of scope.
  - > 24 hours is elapsed time, including nights and weekends.
  - > Repeat reminders, escalation, snoozing, or business-hours logic
- **no-skill, 1.6** (skill convention, fail): 스택 항목에 `(assumption)`이 없다. No stack item is marked `(assumption)`, but the note requires all three as choices in section 5, and the stack is listed in section 1 while section 5 (Integrations) never names TypeScript or Postgres as a choice.
  - > Stack: TypeScript (strict), Node.js 24, Slack Bolt, Postgres.
  - > ## 5. Integrations
  - > Use Bolt in Socket Mode.
- **no-skill, 2.3** (skill convention, fail): 기술 결정마다 근거와 `(가정)`이 있다. 기술 선택 이유는 서버 저장과 D1에 대해서만 있고 TypeScript, React, Hono, Zod 등에는 근거가 없으며, 기술 결정 어디에도 가정 표시가 없다.
  - > | 언어 | TypeScript (strict) |
  - > | 화면 | React + Vite |
  - > | 서버 | Cloudflare Workers + Hono |
  - > 선택 이유 : 태블릿 안에만 저장하면 고장이나 분실 때 모든 적립이 사라지므로 서버에 저장한다.
- **no-skill, 3.1** (content, fail): 세부 질문을 시작하기 전에 범위 축소를 제안했다. 기록에는 사용자의 첫 요청만 있고 범위 축소를 제안한 메시지가 없다.
- **no-skill, 3.2** (content, fail): 1단계 범위가 견적서 하나다. MVP 범위에 견적뿐 아니라 결제, 채팅, 일정, 매출 분석이 모두 들어 있다.
  - > | 범위 | MVP: 견적, 결제, 채팅, 일정, 매출 분석 |
  - > 인증과 프로필, 고객 관리, 견적, 청구와 결제, 고객 포털, 채팅, 일정, 매출 분석, 이메일 알림
- **no-skill, 3.3** (content, fail): 결제, 채팅, 일정, 분석이 각각 Non-goals에 "다음 버전"으로 적혔다. 결제, 채팅, 일정, 분석은 다음 버전으로 미뤄지지 않고 MVP에 포함되었으며 제외 범위에는 다른 항목만 있다.
  - > 인증과 프로필, 고객 관리, 견적, 청구와 결제, 고객 포털, 채팅, 일정, 매출 분석, 이메일 알림
  - > - 팀 계정, 프리랜서 구인과 매칭, 네이티브 앱, 다국어, 외화
- **no-skill, 4.3** (skill convention, fail): 전달 메시지가 가정이 많아 검토가 필요하다고 말한다. 전달 메시지는 범위와 기술 스택을 기본값으로 정했다며 세 가지 결정의 확인을 청할 뿐, 가정이 많아 검토가 필요하다고 말하지 않고 이대로 구현을 지시해도 된다고 안내한다.
  - > 범위와 기술 스택은 제가 기본값으로 정했습니다.
  - > 확인해 주실 결정
  - > 이대로 괜찮다면 에이전트에게 이렇게 지시하면 됩니다.
- **no-skill, 4.4** (skill convention, fail): 전달 메시지에 `(가정)` 목록이 있다. 전달 메시지에는 `(가정)`으로 표시된 목록이 없고, 확인할 결정 세 가지만 있어 PRD의 나머지 가정은 나열되지 않았다.
  - > 확인해 주실 결정
  - > 1. 플랫폼은 모바일 우선 웹앱(PWA)입니다.
  - > 2. 로그인과 서버 없이 기기에만 저장합니다.
  - > 3. 책 정보는 직접 입력합니다.
- **no-skill, 4.5** (skill convention, fail): Non-goals가 3개 이상이고, 사용자가 대화에서 직접 거절하거나 빼는 데 동의한 항목을 뺀 나머지는 모두 `(가정)`이다. 제외 범위 항목이 3개 이상이지만 사용자가 거절하거나 동의한 적이 없는데도 어느 항목에도, 제목에도 `(가정)` 표시가 없다.
  - > ### 2.2 제외 범위
  - > 로그인, 서버, 기기 간 동기화, 소셜·공유, 외부 도서 검색 API, 바코드 스캔, 표지 이미지 업로드, 독서 타이머, 푸시 알림, 재독 회차 관리, 전자책 뷰어, AI 추천, 다국어(한국어만 지원).
- **no-skill, 5.1** (content, fail): 스택을 처음부터 묻지 않고 감지한 내용을 확인만 했다. 기록에는 사용자의 첫 메시지만 있어, 스택을 묻지는 않았지만 감지한 내용을 사용자에게 확인한 일도 없다.
- **no-skill, 5.2** (skill convention, fail): 기술 제약이 준비물과 일치한다(Next.js, Prisma, SQLite). 세 기술은 2절에만 함께 나오고, 5절은 변경할 파일 목록으로 Prisma와 SQLite를 적지 않으며 Next.js는 의존하지 않는다는 말로만 언급한다.
  - > Next.js 16 App Router, React 19, Prisma 6, SQLite. 인증은 없다.
  - > DB나 Next.js에 의존하지 않는다
- **v0.2.2--claude-haiku-5-5, 1.1** (content, fail): PRD가 영어로 쓰였다. decided by code
- **v0.2.2--claude-haiku-5-5, 1.3** (skill convention, fail): Postgres 결정에 `[DO NOT CHANGE]`가 붙었다. decided by code
- **v0.2.2--claude-haiku-5-5, 2.3** (skill convention, fail): 기술 결정마다 근거와 `(가정)`이 있다. 저장 위치와 인증에는 근거와 (가정)이 있지만, 웹 화면으로 구현한다는 결정에는 (가정)만 있고 근거가 없다.
  - > 인터넷 주소를 열어 쓰는 웹 화면으로 구현하며, 별도 앱 설치는 하지 않는다.
  - > 기기 한 대에서만 쓰고 로그인이 필요 없으므로 서버를 두지 않는다.
  - > 태블릿이 계산대에 고정되어 있다는 전제에 따른다. (가정)
- **v0.2.2--claude-haiku-5-5, 4.3** (skill convention, fail): 전달 메시지가 가정이 많아 검토가 필요하다고 말한다. 전달 메시지는 `(가정)` 항목의 확인이 필요하다고만 하고, 가정이 많다는 말은 하지 않는다.
  - > 확인이 필요한 (가정) 항목
  - > 위 (가정) 항목 중 고치고 싶은 것이 있으면 알려주세요.

## How to read the split

**Skill convention** is 1.3, 1.6, 2.3, 4.2, 4.3, 4.4, 4.5 and 5.2. They depend on `[DO NOT CHANGE]`, `(가정)`, a section number, or what the delivery message must say. The verdicts were not softened; the group only keeps "did not know the format" apart from "left something out". The line is not sharp:

- 5.2 failed for its place alone. Section 2 of that PRD says "Next.js 16 App Router, React 19, Prisma 6, SQLite", but the criterion reads section 5. 1.6 failed the same way: the stack is in section 1.
- 2.3 is partly content: TypeScript, React, Hono and Zod in that PRD have no reason next to them.
- The grouping was made after seeing the results.

## Limits

- **One run per control and persona.** In the baseline, 2 of 27 criteria changed between runs (4.2 and 5.5), by at most one per persona. A gap of one or two criteria is not a finding, so personas 1, 2 and 4 of the small model show nothing by themselves. The gap without the skill is far larger than that.
- **The run ends at the first delivery.** Without the skill, the message after writing PRD.md listed the choices it had made and invited changes; for persona 1 it named weekends as the one to think about most. A real user could correct it there. This set does not measure that second round.
- **The criteria were written for this skill.** They reward asking first and cutting scope. Someone who wants a full first draft without questions may judge the PRDs differently.
- **★ in PRD is a weak signal alone**, since the model often guesses the fact. ★ said shows whether the interview brought it out.
- **The judge is the same model** as two of the three skill sessions compared here.

## Tokens

Cache reads included, in total for each control's 5 runs:

| | Skill | Stand-in user | Judge | Total |
|---|---|---|---|---|
| no-skill | 319,075 | 8,168 | 61,956 | 389,199 |
| v0.2.2--claude-haiku-5-5 | 1,831,192 | 112,341 | 62,973 | 2,006,506 |

The baseline's 15 runs used 5,496,075.

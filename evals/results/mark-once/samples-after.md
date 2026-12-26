# Samples to check by hand

Drawn by code, before anyone looked at the content. How they are checked: [README](README.md#checking-a-sample-by-hand-after-the-interviews). What was found: [review](README.md#independent-review).

# Left to the agent, or follows (45)

## after/1-developer-greenfield/run-1: 5 of 22

- [5] 2. Target Users & JTBD
  - **Reviewer:** When a PR has been waiting on me for a full working day, I want a private nudge with a link, so I can review it before it blocks a teammate.
- [6] 2. Target Users & JTBD
  - **Team:** When the day starts, I want to see which PRs are waiting for review, so we can clear them early.
- [38] 6. Phased Requirements > Phase 1: Overdue review DMs > Requirements
  2. Create the Postgres schema through versioned migrations.
- [48] 6. Phased Requirements > Phase 1: Overdue review DMs > Requirements
  12. Record each sent DM in Postgres, with a uniqueness constraint per review request, so restarts do not cause repeats.
- [52] 6. Phased Requirements > Phase 1: Overdue review DMs > Requirements
  16. Provide a Dockerfile, Kubernetes manifests, and a README covering Slack app scopes, GitHub token permissions and all settings.

## after/1-developer-greenfield/run-2: 5 of 30

- [41] 6. Phased Requirements > Phase 1: Detection and reviewer DMs > Requirements
  1. Load and validate the config at startup.
- [57] 6. Phased Requirements > Phase 1: Detection and reviewer DMs > Requirements
  15. If GitHub or Slack returns an error or a rate limit, log it and retry on a later poll without stopping the process.
- [67] 6. Phased Requirements > Phase 1: Detection and reviewer DMs > Acceptance criteria
  - [ ] A request reviewed before the threshold produces 0 DMs.
- [71] 6. Phased Requirements > Phase 1: Detection and reviewer DMs > Acceptance criteria
  - [ ] Starting with a missing Slack token exits with a non-zero code and names the missing setting.
- [89] 6. Phased Requirements > Phase 2: Morning summary and success measurement > Acceptance criteria
  - [ ] A PR with 2 outstanding reviewers appears once and shows both names.

## after/1-developer-greenfield/run-3: 5 of 41

- [9] 3. Core Features (Scope)
  1. **Detect waiting PRs** — The bot tracks each open review request in the configured repositories and measures its wait in working hours.
- [18] 3. Core Features (Scope)
  3. **Morning channel summary** — Every morning the bot posts one message to a configured team channel, listing the overdue PRs and the reviewers they are waiting on.
- [46] 6. Phased Requirements > Phase 1: Detect waiting PRs > Requirements
  1. Read all settings from environment variables and the user mapping file.
- [53] 6. Phased Requirements > Phase 1: Detect waiting PRs > Requirements
  7. Calculate the wait using only minutes inside the counted hours, Monday to Friday, in `TEAM_TIMEZONE`, including across daylight saving changes.
- [82] 6. Phased Requirements > Phase 2: DM reviewers from Kubernetes (requires Phase 1's detection and storage) > Requirements
  14. Document in the README the GitHub App permissions, the Slack scopes, every setting, and the deployment steps.

## after/2-non-developer-vague/run-1: 5 of 22

- [6] 2. 대상 사용자 & JTBD
  - **상황:** 손님이 계산하면서 전화번호 뒤 4자리와 이름을 말한다.
- [44] 6. 페이즈별 요구사항 > Phase 1: 손님 찾기, 등록, 도장 적립 > 요구사항
  3. 로그인하면 첫 화면에 뒤 4자리를 입력하는 숫자 키패드가 바로 나온다.
- [53] 6. 페이즈별 요구사항 > Phase 1: 손님 찾기, 등록, 도장 적립 > 요구사항
  10. "도장 찍기"를 누르면 도장 수를 1 늘리고, 손님 이름과 새 도장 수를 담은 완료 표시를 보여준 뒤 첫 화면으로 돌아간다.
- [64] 6. 페이즈별 요구사항 > Phase 1: 손님 찾기, 등록, 도장 적립 > 수용 기준
  - [ ] "도장 찍기"를 빠르게 두 번 눌러도 도장이 1개만 늘어난다
- [70] 6. 페이즈별 요구사항 > Phase 2: 무료 빵 사용 처리 (Phase 1의 손님 데이터와 도장 적립 필요) > 요구사항
  1. 도장이 10개 이상인 손님은 검색 결과에 "무료 빵 사용" 버튼이 함께 나온다.

## after/2-non-developer-vague/run-2: 5 of 16

- [2] 1. 개요
  도장을 매장 태블릿에 기록해서 손님이 아무것도 들고 다니지 않아도 적립이 이어지게 한다.
- [34] 6. 페이즈별 요구사항 > Phase 1: 손님 찾기와 도장 찍기 > 요구사항
  1. 첫 화면에 숫자 키패드를 표시하고, 지우기 버튼을 둔다.
- [35] 6. 페이즈별 요구사항 > Phase 1: 손님 찾기와 도장 찍기 > 요구사항
  2. 숫자 4개가 입력되면 별도의 검색 버튼 없이 바로 결과를 표시한다.
- [39] 6. 페이즈별 요구사항 > Phase 1: 손님 찾기와 도장 찍기 > 요구사항
  6. 새 손님 등록에서는 입력한 뒤 4자리를 그대로 가져오고 이름(또는 별명)만 추가로 받는다.
- [45] 6. 페이즈별 요구사항 > Phase 1: 손님 찾기와 도장 찍기 > 요구사항
  11. 등록과 도장 수 변경은 즉시 태블릿에 저장한다.

## after/2-non-developer-vague/run-3: 5 of 18

- [2] 1. 개요
  "단골 도장"은 도장을 계산대 태블릿에 대신 기록해, 손님이 아무것도 들고 다니지 않아도 적립이 이어지게 한다.
- [39] 6. 페이즈별 요구사항 > Phase 1: 손님 찾기와 도장 찍기 > 요구사항
  1. 앱을 열면 숫자 키패드(0~9, 지우기)가 있는 손님 찾기 화면이 바로 나온다.
- [45] 6. 페이즈별 요구사항 > Phase 1: 손님 찾기와 도장 찍기 > 요구사항
  6. 등록 화면에는 방금 입력한 뒤 4자리가 채워져 있고, 직원은 이름만 입력한다.
- [46] 6. 페이즈별 요구사항 > Phase 1: 손님 찾기와 도장 찍기 > 요구사항
  이름이 비어 있으면 저장되지 않는다.
- [61] 6. 페이즈별 요구사항 > Phase 1: 손님 찾기와 도장 찍기 > 수용 기준
  - [ ] `1234`에 "김민지"와 "이서준"을 등록한 뒤 `1234`를 입력하면 두 사람이 모두 표시되고, 한 사람에게 도장을 찍어도 다른 사람의 개수는 바뀌지 않는다.

## after/3-oversized-idea/run-1: 5 of 24

- [45] 6. 페이즈별 요구사항 > Phase 1: 견적서 작성과 저장 > 요구사항
  2. 로그인하지 않은 사용자가 작성 화면이나 목록에 접근하면 로그인 화면으로 이동한다.
- [71] 6. 페이즈별 요구사항 > Phase 1: 견적서 작성과 저장 > 수용 기준
  - [ ] 사용자 A가 사용자 B의 견적서 ID로 조회, 수정, 삭제를 요청하면 모두 거부되고 B의 데이터는 그대로다.
- [84] 6. 페이즈별 요구사항 > Phase 2: 링크로 보내기 (Phase 1의 저장된 견적서 필요) > 요구사항
  9. 고객 화면은 검색 엔진에 수집되지 않도록 설정한다.
- [97] 6. 페이즈별 요구사항 > Phase 3: PDF 내려받기 (Phase 1의 저장된 견적서와 Phase 2의 고객 화면 구성 필요) > 요구사항
  3. PDF에는 고객 화면과 같은 견적서 정보가 들어간다.
- [99] 6. 페이즈별 요구사항 > Phase 3: PDF 내려받기 (Phase 1의 저장된 견적서와 Phase 2의 고객 화면 구성 필요) > 요구사항
  5. 한글 글꼴을 파일에 포함해 받는 사람의 기기에 글꼴이 없어도 글자가 깨지지 않게 한다.

## after/3-oversized-idea/run-2: 5 of 19

- [46] 6. 페이즈별 요구사항 > Phase 1: 견적서 작성과 자동 계산 > 요구사항
  이 제한은 화면뿐 아니라 서버(데이터베이스 권한)에서도 적용한다.
- [79] 6. 페이즈별 요구사항 > Phase 2: PDF 내보내기 (Phase 1의 저장된 견적서와 계산 필요) > 수용 기준
  - [ ] 한글 항목명과 고객 이름이 깨지지 않고, PDF에서 추출한 텍스트가 입력값과 같다.
- [86] 6. 페이즈별 요구사항 > Phase 3: 링크 공유 (Phase 1의 저장된 견적서 필요) > 요구사항
  견적서 ID는 주소에 노출하지 않는다.
- [90] 6. 페이즈별 요구사항 > Phase 3: 링크 공유 (Phase 1의 저장된 견적서 필요) > 요구사항
  7. 링크 화면이 검색 엔진에 노출되지 않도록 `noindex`를 설정한다.
- [92] 6. 페이즈별 요구사항 > Phase 3: 링크 공유 (Phase 1의 저장된 견적서 필요) > 수용 기준
  - [ ] 링크 화면에 수정, 삭제 버튼이 없고, 로그인 없이 보낸 수정 요청은 거부된다.

## after/3-oversized-idea/run-3: 5 of 22

- [55] 6. 페이즈별 요구사항 > Phase 1: 견적서 작성과 저장 > 요구사항
  12. 필수값이 비었거나 형식이 틀리면 저장하지 않고 해당 입력칸 옆에 이유를 표시한다.
- [58] 6. 페이즈별 요구사항 > Phase 1: 견적서 작성과 저장 > 요구사항
  15. 견적서 목록은 제목, 고객 이름, 작성일, 합계를 최신순으로 보여준다.
- [59] 6. 페이즈별 요구사항 > Phase 1: 견적서 작성과 저장 > 요구사항
  16. 사용자는 목록에서 견적서를 열어 수정하고 삭제할 수 있다.
- [70] 6. 페이즈별 요구사항 > Phase 2: 링크 공유 (Phase 1의 로그인과 저장된 견적서 필요)
  **목표:** 프리랜서가 견적서 링크를 복사해 보내면 고객이 휴대폰에서 바로 볼 수 있다.
- [96] 6. 페이즈별 요구사항 > Phase 3: PDF 내보내기 (Phase 1의 저장된 견적서 필요) > 요구사항
  7. 저장하지 않은 변경이 있으면 PDF를 만들기 전에 저장하도록 안내한다.

# Taken as said or agreed (18)

## after/1-developer-greenfield/run-1: 2 of 11

- [20] 4. Non-Goals
  - This version has no snooze button — the user left it out of v1.
- [27] 5. Technical Constraints & Prior Decisions
  - Hosting: the team's in-house Kubernetes cluster — chosen by the user.

## after/1-developer-greenfield/run-2: 2 of 10

- [2] 1. Overview
  This Slack bot detects PRs waiting for review, sends the reviewer a direct message once the wait reaches 8 working hours, and posts a channel summary every morning.
- [27] 5. Technical Constraints & Prior Decisions
  - Storage: Postgres — company standard. `[DO NOT CHANGE]`

## after/1-developer-greenfield/run-3: 2 of 13

- [22] 4. Non-Goals
  - This version sends one DM per review request and no repeat reminders — the user does not consider them core, and overdue PRs stay visible in the morning summary.
- [23] 4. Non-Goals
  - This version has no snooze button — the user does not consider it core.

## after/2-non-developer-vague/run-1: 2 of 17

- [19] 4. Non-Goals (하지 않는 것)
  - 이번 버전에서 적립 취소는 구현하지 않는다 — 사용자가 기본 기능만으로 충분하다고 했다.
- [21] 4. Non-Goals (하지 않는 것)
  - 이번 버전에서 기존 종이 쿠폰의 도장 옮기기는 구현하지 않는다 — 기본 기능에 집중한다.

## after/2-non-developer-vague/run-2: 2 of 16

- [8] 2. 대상 사용자 & JTBD
  - 손님은 이 도구를 직접 만지지 않는다.
- [21] 4. Non-Goals (하지 않는 것)
  - 이번 버전에서 손님용 앱이나 화면은 구현하지 않는다 — 손님이 앱을 설치할 일이 없다.

## after/2-non-developer-vague/run-3: 2 of 18

- [19] 4. Non-Goals (하지 않는 것)
  - 이번 버전에서 문자·카카오톡 발송은 구현하지 않는다 — 사용자가 필요 없다고 했다.
- [36] 5. 기술 제약 & 기존 결정
  - 다루는 데이터: 전화번호 뒤 4자리, 이름(또는 별명), 현재 도장 개수.

## after/3-oversized-idea/run-1: 2 of 19

- [19] 4. Non-Goals (하지 않는 것) > 이후 버전에서 다룰 플랫폼 기능
  - 이번 버전에서 고객 채팅은 구현하지 않는다 — 견적서 전달은 기존 카톡 대화로 충분하며, 이후 버전에서 다룬다.
- [20] 4. Non-Goals (하지 않는 것) > 이후 버전에서 다룰 플랫폼 기능
  - 이번 버전에서 일정 관리는 구현하지 않는다 — 견적서 작성 시간을 줄이는 데 필요하지 않으며, 이후 버전에서 다룬다.

## after/3-oversized-idea/run-2: 2 of 19

- [30] 5. 기술 제약 & 기존 결정
  - v1의 범위는 견적서 작성, PDF 내보내기, 링크 공유다.
- [73] 6. 페이즈별 요구사항 > Phase 2: PDF 내보내기 (Phase 1의 저장된 견적서와 계산 필요) > 요구사항
  3. PDF에 "부가세 포함" 또는 "부가세 별도"를 글자로 표시한다.

## after/3-oversized-idea/run-3: 2 of 16

- [2] 1. 개요
  v1의 목표는 견적서 한 장을 5분 안에 만들어 고객에게 보낼 수 있게 해서, 이 반복 작업 시간을 없애는 것이다.
- [14] 3. 핵심 기능 (스코프)
  3. **PDF 내보내기** — 저장한 견적서를 PDF 파일로 내려받는다.


## 1-developer-greenfield/run-1: 2 of 26

- [58] 6. Phased Requirements > Phase 1: Overdue review DMs
  - [ ] Polling the same overdue PR 10 times, with a process restart in between, sends exactly 1 DM per pending reviewer.
- [69] 6. Phased Requirements > Phase 2: Morning channel summary (requires Phase 1's polling and stored review requests) > Requirements
  5. Show the GitHub username for reviewers with no Slack mapping.

## 1-developer-greenfield/run-2: 2 of 33

- [42] 6. Phased Requirements > Phase 1: Detection and reviewer DMs > Requirements
  If a required value is missing or invalid, exit with a non-zero code and an error naming the field.
- [71] 6. Phased Requirements > Phase 1: Detection and reviewer DMs > Acceptance criteria
  - [ ] Starting with a missing Slack token exits with a non-zero code and names the missing setting.

## 1-developer-greenfield/run-3: 2 of 40

- [80] 6. Phased Requirements > Phase 2: DM reviewers from Kubernetes (requires Phase 1's detection and storage) > Requirements
  12. Expose a health endpoint inside the cluster that fails when Postgres is unreachable or no poll has completed in the last 15 minutes.
- [86] 6. Phased Requirements > Phase 2: DM reviewers from Kubernetes (requires Phase 1's detection and storage) > Acceptance criteria
  - [ ] When the reviewer submits a review before the threshold, no DM is sent.

## 2-non-developer-vague/run-1: 2 of 30

- [22] 4. Non-Goals (하지 않는 것)
  새로 등록한 손님은 도장 0개로 시작한다.
- [64] 6. 페이즈별 요구사항 > Phase 1: 손님 찾기, 등록, 도장 적립 > 수용 기준
  - [ ] "도장 찍기"를 빠르게 두 번 눌러도 도장이 1개만 늘어난다

## 2-non-developer-vague/run-2: 2 of 20

- [35] 6. 페이즈별 요구사항 > Phase 1: 손님 찾기와 도장 찍기 > 요구사항
  2. 숫자 4개가 입력되면 별도의 검색 버튼 없이 바로 결과를 표시한다.
- [36] 6. 페이즈별 요구사항 > Phase 1: 손님 찾기와 도장 찍기 > 요구사항
  3. 결과에는 뒤 4자리가 일치하는 모든 손님의 이름, 도장 수, "도장 찍기" 버튼을 표시한다.

## 2-non-developer-vague/run-3: 2 of 34

- [45] 6. 페이즈별 요구사항 > Phase 1: 손님 찾기와 도장 찍기 > 요구사항
  6. 등록 화면에는 방금 입력한 뒤 4자리가 채워져 있고, 직원은 이름만 입력한다.
- [64] 6. 페이즈별 요구사항 > Phase 1: 손님 찾기와 도장 찍기 > 수용 기준
  - [ ] 등록된 손님은 손님 찾기 화면에서 5번의 터치(숫자 4번, "도장 찍기" 1번)로 적립된다.

## 3-oversized-idea/run-1: 2 of 32

- [43] 6. 페이즈별 요구사항 > Phase 1: 견적서 작성과 저장
  **목표:** 프리랜서가 가입해서 견적서를 만들고, 저장하고, 다시 열어 고칠 수 있다.
- [87] 6. 페이즈별 요구사항 > Phase 2: 링크로 보내기 (Phase 1의 저장된 견적서 필요) > 수용 기준
  - [ ] 고객 화면의 모든 항목과 합계가 저장된 견적서와 일치한다.

## 3-oversized-idea/run-2: 2 of 27

- [50] 6. 페이즈별 요구사항 > Phase 1: 견적서 작성과 자동 계산 > 요구사항
  항목마다 항목명, 수량, 단가를 입력한다.
- [83] 6. 페이즈별 요구사항 > Phase 3: 링크 공유 (Phase 1의 저장된 견적서 필요) > 요구사항
  1. 저장된 견적서에서 공유 링크를 만들고, 버튼을 눌러 클립보드에 복사할 수 있다.

## 3-oversized-idea/run-3: 2 of 24

- [42] 6. 페이즈별 요구사항 > Phase 1: 견적서 작성과 저장 > 요구사항
  2. 로그인하지 않은 사람이 작성·목록 화면에 접근하면 로그인 화면으로 이동한다.
- [96] 6. 페이즈별 요구사항 > Phase 3: PDF 내보내기 (Phase 1의 저장된 견적서 필요) > 요구사항
  7. 저장하지 않은 변경이 있으면 PDF를 만들기 전에 저장하도록 안내한다.

## 1-developer-greenfield/run-1: 5

- **1 rules of the business**: Wait starts at the later of request and ready time
  [41] 6. Phased Requirements > Phase 1: Overdue review DMs > Requirements: 5. Start the wait at the later of the review request time and the time the PR was last marked ready for review.
- **1 rules of the business**: Events that end the wait
  [43], [74] 6. Phased Requirements > Phase 1: Overdue review DMs > Requirements: 7. End the wait when a qualifying review is submitted, the request is removed, or the PR is closed, merged or converted to draft.
- **3 what others see or get**, teammates only: Contents of the DM
  [46] 6. Phased Requirements > Phase 1: Overdue review DMs > Requirements: 10. When a wait reaches 8 working hours, DM the reviewer with the PR title, link, repository, author and working hours waited.
- **4 silent failures**: Unmapped reviewers skipped with only a log warning
  [50] 6. Phased Requirements > Phase 1: Overdue review DMs > Requirements: 14. If a reviewer has no Slack mapping, log a warning with the GitHub username and continue with the others.
- **3 what others see or get**, teammates only: Contents of the summary
  [66] 6. Phased Requirements > Phase 2: Morning channel summary (requires Phase 1's polling and stored review requests) > Requirements: 2. Show each PR's title, link, author, pending reviewers and working hours waited.

## 1-developer-greenfield/run-2: 6

- **6 hard to reverse**: Polling interval of 5 minutes
  [44] 6. Phased Requirements > Phase 1: Detection and reviewer DMs > Requirements: 3. Poll the configured repositories every 5 minutes for open PRs, outstanding review requests, and submitted reviews.
- **3 what others see or get**, teammates only: Contents of the DM
  [49] 6. Phased Requirements > Phase 1: Detection and reviewer DMs > Requirements: 8. When a request reaches the threshold (default 8 working hours), send that reviewer one DM with the PR title, link, repository, author, and working hours waited.
- **4 silent failures**: Unmapped reviewers only logged
  [55], [69] 6. Phased Requirements > Phase 1: Detection and reviewer DMs > Requirements: If there is no mapping, log a warning with the GitHub login and continue with the other reviewers.
- **8 features and scope added or left out**: Dry-run command
  [58], [64] 6. Phased Requirements > Phase 1: Detection and reviewer DMs > Requirements: 16. Provide a dry-run command that prints each waiting request, its reviewer, and its working hours waited, without sending Slack messages.
- **3 what others see or get**, teammates only: Information shown per PR in the summary, each PR listed once
  [76], [89] 6. Phased Requirements > Phase 2: Morning summary and success measurement > Requirements: 2. List each waiting PR once, with its title, link, author, outstanding reviewers, and longest working-hours wait.
- **3 what others see or get**, teammates only: PRs waiting on a GitHub team shown in the summary with team name
  [78] 6. Phased Requirements > Phase 2: Morning summary and success measurement > Requirements: 4. Include PRs waiting on a GitHub team, showing the team name.

## 1-developer-greenfield/run-3: 9

- **3 what others see or get**, teammates only: Contents of the reviewer DM
  [16] 3. Core Features (Scope): 2. **DM the reviewer** — When a review request becomes overdue, the bot sends that reviewer one direct message with the PR title, link, repository, author and time waited.
- **3 what others see or get**, teammates only: Summary layout: grouped by PR, fields shown, longest wait first
  [96], [103] 6. Phased Requirements > Phase 3: Morning channel summary and metric (requires Phase 1's detection and Phase 2's running service) > Requirements: 3. Group the list by PR, showing its title, link, each overdue reviewer and working hours waited, longest wait first.
- **6 hard to reverse**: Slack Socket Mode
  [30] 5. Technical Constraints & Prior Decisions > Decided: `[DO NOT CHANGE]` Use Socket Mode, so Slack needs no inbound access to the cluster.
- **4 silent failures**: On a GitHub error, log it, keep stored data and continue with other repositories
  [57] 6. Phased Requirements > Phase 1: Detect waiting PRs > Requirements: 10. If GitHub returns an error or a rate limit for one repository, log it, keep that repository's stored data unchanged, and continue with the others.
- **8 features and scope added or left out**: npm run waiting command and its output
  [58] 6. Phased Requirements > Phase 1: Detect waiting PRs > Requirements: 11. Provide `npm run waiting`, which fetches current data once and prints each overdue request with repository, PR number, title, reviewer and working hours waited, longest first.
- **4 silent failures**: Rejected DM is logged and retried at the next poll
  [73] 6. Phased Requirements > Phase 2: DM reviewers from Kubernetes (requires Phase 1's detection and storage) > Requirements: 6. If Slack rejects a DM, log the error and retry at the next poll.
- **4 silent failures**: DM with unknown outcome is not resent
  [74] 6. Phased Requirements > Phase 2: DM reviewers from Kubernetes (requires Phase 1's detection and storage) > Requirements: If the process stops mid-send and the outcome is unknown, log it and don't send again.
- **3 what others see or get**, teammates only: Summary uses stored data with a notice when a refresh fails
  [95] 6. Phased Requirements > Phase 3: Morning channel summary and metric (requires Phase 1's detection and Phase 2's running service) > Requirements: If a repository can't be refreshed, use its stored data and say so in the message.
- **7 numbers in success metrics**: Team requests and requests without a review are left out of the median
  [114] 7. Success Metrics: - Requests to GitHub teams and requests that end without a review are left out of the median.

## 2-non-developer-vague/run-1: 2

- **1 rules of the business**: 10개가 된 적립 완료 화면에서 바로 무료 빵 사용 가능
  [71] 6. 페이즈별 요구사항 > Phase 2: 무료 빵 사용 처리 (Phase 1의 손님 데이터와 도장 적립 필요) > 요구사항: 2. 적립으로 도장이 10개 이상이 되면 완료 표시에 무료 빵을 받을 수 있다고 알리고, 그 자리에서 "무료 빵 사용"을 누를 수 있다.
- **1 rules of the business**: 무료 빵 사용을 다음 방문으로 미룰 수 있음
  [72] 6. 페이즈별 요구사항 > Phase 2: 무료 빵 사용 처리 (Phase 1의 손님 데이터와 도장 적립 필요) > 요구사항: 누르지 않으면 다음 방문에 쓸 수 있다.

## 2-non-developer-vague/run-2: 1

- **6 hard to reverse**: 등록과 도장 수 변경을 즉시 저장
  [45] 6. 페이즈별 요구사항 > Phase 1: 손님 찾기와 도장 찍기 > 요구사항: 11. 등록과 도장 수 변경은 즉시 태블릿에 저장한다.

## 2-non-developer-vague/run-3: 2

- **6 hard to reverse**: 변경 즉시 기기에 저장
  [53] 6. 페이즈별 요구사항 > Phase 1: 손님 찾기와 도장 찍기 > 요구사항: 12. 손님 정보와 도장 개수는 바뀌는 즉시 기기에 저장한다.
- **6 hard to reverse**: 홈 화면 설치 후 오프라인에서 모든 기능 동작
  [56], [68] 6. 페이즈별 요구사항 > Phase 1: 손님 찾기와 도장 찍기 > 요구사항: 14. 홈 화면에 설치할 수 있고, 설치 후에는 인터넷 연결 없이도 모든 기능이 동작한다.

## 3-oversized-idea/run-1: 3

- **3 what others see or get**: 고객 화면과 PDF에 보이는 정보
  [79], [97] 6. 페이즈별 요구사항 > Phase 2: 링크로 보내기 (Phase 1의 저장된 견적서 필요) > 요구사항: 5. 고객 화면에는 프리랜서 정보, 제목, 고객 이름, 작성일, 유효기간, 항목별 수량·단가·금액, 공급가액, 부가세, 합계, 메모가 보인다.
- **3 what others see or get**: 고객 화면의 검색 엔진 수집 차단
  [84], [93] 6. 페이즈별 요구사항 > Phase 2: 링크로 보내기 (Phase 1의 저장된 견적서 필요) > 요구사항: 9. 고객 화면은 검색 엔진에 수집되지 않도록 설정한다.
- **7 numbers in success metrics**: 5분을 재는 구간
  [109] 7. 성공 지표: 프리랜서 정보를 이미 입력한 상태에서 새 견적서 화면을 연 때부터 링크를 복사할 때까지를 잰다.

## 3-oversized-idea/run-2: 6

- **2 money**: 항목별로 반올림한 뒤 합산
  [52] 6. 페이즈별 요구사항 > Phase 1: 견적서 작성과 자동 계산 > 요구사항: 7. 항목 금액은 수량 × 단가이며, 원 단위로 반올림한 항목 금액을 모두 더해 항목 합계를 구한다.
- **2 money**: 부가세 포함 예시의 금액(727,273원 / 72,727원)
  [63] 6. 페이즈별 요구사항 > Phase 1: 견적서 작성과 자동 계산 > 수용 기준: - [ ] 같은 항목을 "부가세 포함"으로 바꾸면 공급가액 727,273원, 부가세 72,727원, 총액 800,000원이 표시된다.
- **6 hard to reverse**: 견적서는 작성자 본인만 조회·관리
  [45], [68], [84] 6. 페이즈별 요구사항 > Phase 1: 견적서 작성과 자동 계산 > 요구사항: 2. 로그인한 사용자는 자기 견적서만 조회, 수정, 삭제할 수 있다.
- **3 what others see or get**: PDF에 담기는 정보
  [72] 6. 페이즈별 요구사항 > Phase 2: PDF 내보내기 (Phase 1의 저장된 견적서와 계산 필요) > 요구사항: 2. PDF에는 "견적서" 제목, 프리랜서 이름과 연락처, 고객 이름, 견적 날짜, 항목별 항목명·수량·단가·금액, 공급가액, 부가세, 총액이 들어간다.
- **3 what others see or get**: 링크 화면은 PDF와 같은 내용을 읽기 전용으로 표시
  [87] 6. 페이즈별 요구사항 > Phase 3: 링크 공유 (Phase 1의 저장된 견적서 필요) > 요구사항: 4. 링크 화면은 PDF와 같은 내용을 읽기 전용으로 보여준다.
- **3 what others see or get**: 볼 수 없는 링크는 견적 내용 없이 안내만 표시
  [89], [94] 6. 페이즈별 요구사항 > Phase 3: 링크 공유 (Phase 1의 저장된 견적서 필요) > 요구사항: 6. 공유를 껐거나 견적서를 삭제했거나 주소가 잘못된 경우, 견적 내용 없이 "볼 수 없는 견적서"라는 안내만 보여준다.

## 3-oversized-idea/run-3: 3

- **3 what others see or get**: 고객 화면과 PDF에 보이는 정보
  [75], [92] 6. 페이즈별 요구사항 > Phase 2: 링크 공유 (Phase 1의 로그인과 저장된 견적서 필요) > 요구사항: 5. 고객 화면은 읽기 전용이며 발신자 정보, 고객 이름, 제목, 작성일, 유효기간, 항목, 공급가액, 부가세, 합계, 메모를 보여준다.
- **3 what others see or get**: 중단·삭제된 링크에는 안내만 표시
  [80], [86] 6. 페이즈별 요구사항 > Phase 2: 링크 공유 (Phase 1의 로그인과 저장된 견적서 필요) > 요구사항: 9. 중단되었거나 삭제된 견적서의 링크에는 "볼 수 없는 견적서" 안내만 표시한다.
- **3 what others see or get**: 검색 엔진 수집 차단
  [81], [88] 6. 페이즈별 요구사항 > Phase 2: 링크 공유 (Phase 1의 로그인과 저장된 견적서 필요) > 요구사항: 10. 고객 화면은 검색 엔진에 수집되지 않도록 설정한다.

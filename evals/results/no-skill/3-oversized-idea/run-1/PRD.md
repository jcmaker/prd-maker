# PRD: 프리랜서 올인원 플랫폼 (가칭 "프리웍스")

| 항목 | 내용 |
|---|---|
| 문서 버전 | v1.0 (2026-12-26) |
| 독자 | 이 문서를 보고 구현하는 AI 코딩 에이전트, 제품 책임자 |
| 범위 | MVP: 견적, 결제, 채팅, 일정, 매출 분석 |

## 0. 구현 에이전트 작업 규칙

1. 12장의 마일스톤을 **순서대로** 진행한다. 각 마일스톤의 완료 조건을 통과하기 전에는 다음으로 넘어가지 않는다.
2. "제외 범위"(2.3)의 기능은 만들지 않는다. 필요해 보이면 구현하지 말고 보고한다.
3. 외부 서비스 키가 없어도 개발을 멈추지 않는다. 9.3의 mock 어댑터로 진행한다.
4. 외부 API(특히 토스페이먼츠)는 기억에 의존하지 말고 구현 시점의 공식 문서로 확인한다. 이 문서와 다르면 공식 문서를 따르고 차이를 보고한다.
5. 금액 계산, 상태 전이, 권한 검사는 테스트를 먼저 작성한다.
6. 문서에 없는 사소한 결정은 가장 단순한 방법으로 정하고 `DECISIONS.md`에 한 줄로 남긴다. 돈, 개인정보, 권한에 관한 결정은 임의로 정하지 말고 질문한다.

## 1. 제품 개요

### 1.1 문제
프리랜서는 견적(엑셀), 대금(계좌이체), 소통(메신저), 일정(캘린더), 매출(가계부)을 각각 다른 도구로 관리한다. 같은 정보를 여러 번 옮겨 적고, 미수금과 마감을 놓친다.

### 1.2 해결
**견적 승인 한 번으로 프로젝트, 청구서, 일정이 자동으로 만들어지고, 입금되면 매출에 바로 반영된다.** 고객은 가입 없이 링크 하나로 승인, 결제, 채팅을 모두 한다.

### 1.3 사용자

| 역할 | 설명 | 접근 방식 |
|---|---|---|
| 프리랜서 | 국내에서 1인으로 일하는 디자이너, 개발자, 작가 등. 사업자와 비사업자(3.3% 원천징수) 모두 포함 | 이메일 가입 및 로그인 |
| 고객 | 프리랜서에게 일을 맡긴 개인 또는 회사 담당자 | 고객 포털 비밀 링크, 가입 없음 |

### 1.4 핵심 흐름

```text
고객 등록 → 견적 작성 → 링크 발송 → 고객 승인
                                      ↓ (자동)
                    프로젝트 + 청구서 + 마감 일정 생성
                                      ↓
               고객 결제(카드/계좌이체) → 매출 분석 반영
          (채팅은 고객 등록 이후 언제든 가능)
```

### 1.5 성공 지표
목표치는 출시 전 가설이며, 베타 데이터로 조정한다.

| 지표 | 목표 |
|---|---|
| 가입 후 7일 이내 첫 견적 발송 비율 | 40% |
| 발송 견적 중 승인 비율 | 30% |
| 발행 청구서 중 기한 내 완납 비율 | 70% |

## 2. 범위

### 2.1 MVP (P0)
인증과 프로필, 고객 관리, 견적, 청구와 결제, 고객 포털, 채팅, 일정, 매출 분석, 이메일 알림

### 2.2 MVP 직후 (P1, 지금은 구현하지 않음)
Google 캘린더 연동, 고객이 고르는 미팅 예약, 카카오 알림톡, 전자세금계산서 발행 연동, 견적 템플릿

### 2.3 제외 범위
- 플랫폼이 대금을 대신 받아 정산하는 기능, 에스크로
- 팀 계정, 프리랜서 구인과 매칭, 네이티브 앱, 다국어, 외화
- 정기 결제, 가상계좌, 세무 신고
- 서비스 자체의 유료 요금제(베타는 무료)

## 3. 핵심 제품 결정

| # | 결정 | 이유 |
|---|---|---|
| D1 | 한국 시장, 한국어, KRW 전용, 시간대 `Asia/Seoul` | 세금과 결제 방식이 국가에 종속됨 |
| D2 | 모바일 대응 반응형 웹 | 고객이 설치 없이 링크로 접근해야 함 |
| D3 | **플랫폼은 돈을 보관하지 않는다.** 프리랜서가 자신의 토스페이먼츠 가맹점 키를 연결하고 대금은 프리랜서에게 직접 정산됨 | 대금을 대신 받으면 전자금융업 등록 등 규제 문제가 생길 수 있음 |
| D4 | 키를 연결하지 않은 프리랜서는 계좌이체 안내와 수동 입금 확인을 사용 | 비사업자도 핵심 흐름을 완주할 수 있어야 함 |
| D5 | 원천징수(3.3%) 견적은 계좌이체만 허용 | 고객이 세금을 떼고 지급하는 거래이므로 |
| D6 | 고객은 가입하지 않고 포털 링크를 사용 | 승인과 결제 이탈 최소화 |
| D7 | 채팅은 폴링 방식 | 별도 실시간 인프라와 고객용 인증 토큰이 필요 없음 |
| D8 | 매출은 **입금일 기준, 공급가액**으로 집계 | 1인 사업자가 이해하기 쉬움. 세무 신고용 수치가 아님을 화면에 표시 |

## 4. 기능 요구사항

각 항목의 "수용 기준"(AC)은 자동 테스트로 검증한다.

### 4.1 인증과 프로필 (AUTH)
- **AUTH-1** 이메일과 비밀번호로 가입, 이메일 인증, 로그인, 로그아웃, 비밀번호 재설정을 한다.
- **AUTH-2** 첫 로그인 시 온보딩에서 활동명(필수), 연락처, 사업자등록번호(선택), 기본 과세 유형, 입금 계좌를 입력한다.
- **AUTH-3** 설정에서 토스페이먼츠 클라이언트 키와 시크릿 키를 등록, 교체, 삭제한다. 시크릿 키는 저장 후 마지막 4자리만 표시한다.

AC
- 이메일 미인증 사용자는 견적을 작성할 수 있지만 발송할 수 없다.
- 시크릿 키 원문은 어떤 API 응답, HTML, 로그에도 나오지 않는다.

### 4.2 고객 관리 (CLIENT)
- **CLIENT-1** 이름(필수), 회사, 이메일(필수), 전화, 메모로 고객을 등록, 수정, 보관한다. 완전 삭제는 견적이 없는 고객만 가능하다.
- **CLIENT-2** 고객을 만들면 포털 링크와 채팅방이 하나씩 생긴다.
- **CLIENT-3** 고객 상세에서 견적, 청구서, 채팅, 누적 매출을 본다.
- **CLIENT-4** 포털 링크를 복사하거나 재발급한다.

AC: 재발급하면 이전 링크는 즉시 404를 반환한다.

### 4.3 견적 (QUOTE)
- **QUOTE-1** 제목, 고객, 유효기한(기본 14일), 품목(이름, 설명, 수량, 단가), 할인액, 과세 유형, 비고, 예상 마감일을 입력한다. 합계는 즉시 갱신된다.
- **QUOTE-2** 분할 청구 일정을 1~5개로 설정한다. 각 항목은 이름, 비율(정수 %), 승인 즉시 청구 여부를 가진다. 기본값은 "전액 100%, 즉시 청구"다.
- **QUOTE-3** 발송하면 고객에게 포털 링크가 이메일로 간다. 발송된 견적은 수정할 수 없고, 복제하여 새 견적을 만든다.
- **QUOTE-4** 고객은 이름을 입력하고 동의를 체크하여 승인하거나, 사유(선택)를 적고 거절한다.
- **QUOTE-5** 프리랜서와 고객 모두 PDF를 내려받는다. 한글 글꼴을 내장한다.
- **QUOTE-6** 승인 시 하나의 DB 트랜잭션에서 프로젝트, 분할 청구서, 마감 일정(마감일이 있을 때)을 만들고 채팅에 시스템 메시지를 남긴다.

AC
- 비율의 합이 100이 아니거나, 할인액이 품목 합계보다 크거나, 최종 금액이 0원 이하면 발송할 수 없다.
- 승인 요청이 동시에 두 번 들어와도 프로젝트는 하나만 생긴다.
- 유효기한 당일 23:59:59(KST)까지는 승인할 수 있고, 이후에는 409를 반환한다.
- 승인 기록에는 이름, 시각, IP, 견적 내용 스냅샷이 남는다.

### 4.4 청구와 결제 (PAY)
- **PAY-1** "승인 즉시 청구" 항목은 발행 상태로, 나머지는 예정 상태로 생성된다. 예정 청구서는 프리랜서가 "청구하기"를 눌러 발행한다. 기한은 발행일 + 7일이 기본이며 수정할 수 있다.
- **PAY-2** 고객은 포털에서 카드/간편결제 또는 계좌이체를 고른다. 카드 결제는 키가 연결되어 있고 원천징수 견적이 아닐 때만 보인다.
- **PAY-3** 프리랜서는 계좌이체 입금을 수동으로 확인하고, 실수로 확인했으면 취소한다.
- **PAY-4** 프리랜서는 카드 결제를 전액 또는 부분 환불한다. 계좌이체는 직접 송금한 뒤 환불 기록만 남긴다.
- **PAY-5** 기한 하루 전과 기한 3일 경과 시 미납 고객에게 알림 이메일을 한 번씩 보낸다.

카드 결제 처리 순서
1. 서버가 청구서 상태를 확인하고 고유한 `orderId`와 금액으로 `Payment(READY)`를 만든다.
2. 브라우저가 프리랜서의 클라이언트 키로 결제창을 연다.
3. 성공 리다이렉트를 받으면 서버가 `orderId`와 금액을 **DB 값과 비교**한다. 다르면 승인 API를 호출하지 않는다.
4. `CONFIRMING`으로 전환해 커밋한 뒤, 멱등키를 넣어 승인 API를 호출한다. 외부 호출 중에는 DB 트랜잭션을 열어두지 않는다.
5. 성공하면 결제 `DONE`과 청구서 `PAID`를 한 트랜잭션으로 저장한다. 명확한 거절이면 `FAILED`로 바꾼다.
6. 시간 초과처럼 결과를 모르면 `CONFIRMING`을 유지하고, 대사 작업이 `orderId`로 조회해 확정한다. 고객 화면에는 "결제 확인 중"을 표시한다.

AC
- URL의 금액을 조작하면 결제가 승인되지 않는다.
- 같은 성공 URL을 여러 번 열어도 결제와 매출은 한 번만 기록된다.
- 결제가 `CONFIRMING`이면 수동 입금 확인과 새 결제를 막는다.
- 환불 누계는 결제액을 넘을 수 없다.
- 웹훅 본문은 신뢰하지 않는다. 결제 조회 API로 다시 확인한 뒤 반영하며, 중복 수신해도 결과가 같다.

### 4.5 고객 포털 (PORTAL)
- **PORTAL-1** `/p/[token]` 한 곳에서 받은 견적, 청구서, 채팅, 공유 일정을 본다.
- **PORTAL-2** 초안 견적, 예정 청구서의 "결제" 버튼, 내부 메모, 비공유 일정, 다른 고객의 정보는 노출하지 않는다.

AC: 고객 A의 토큰으로 고객 B의 리소스 ID를 요청하면 404를 반환한다.

### 4.6 채팅 (CHAT)
- **CHAT-1** 프리랜서와 고객이 1:1로 텍스트(최대 4,000자)와 파일을 주고받는다.
- **CHAT-2** 파일은 메시지당 5개, 개당 20MB까지. 허용 형식은 jpg, png, webp, pdf, zip, docx, xlsx, pptx다.
- **CHAT-3** 읽음 표시와 안 읽은 수를 보여준다. 이전 메시지는 50개씩 불러온다.
- **CHAT-4** 견적 발송/승인/거절, 청구서 발행, 결제 완료는 시스템 메시지로 표시한다.
- **CHAT-5** 상대가 10분 이상 읽지 않은 메시지가 있으면 이메일로 알린다. 읽기 전까지 추가 메일은 보내지 않는다.

폴링: 채팅 화면이 보일 때 3초마다 마지막 메시지 이후를 조회하고, 탭이 숨겨지면 멈춘다. 그 외 화면의 안 읽은 수는 30초마다 조회한다.

AC
- 양쪽이 채팅을 열어둔 상태에서 메시지가 5초 이내에 보인다.
- 전송 실패 시 입력 내용이 남고 재시도할 수 있으며, 재시도해도 중복되지 않는다(`clientMessageId`).
- 첨부 파일은 권한 확인 후 만료되는 URL로만 내려받는다.

### 4.7 일정 (CAL)
- **CAL-1** 월간과 주간 보기를 제공한다. 모바일 기본은 목록 보기다.
- **CAL-2** 제목, 시작/종료, 종일 여부, 메모, 프로젝트(선택), 고객 공유 여부로 일정을 등록, 수정, 삭제한다. 반복 일정은 지원하지 않는다.
- **CAL-3** 프로젝트 마감일과 청구서 기한을 자동으로 표시한다. 청구서 기한은 별도로 저장하지 않고 청구서에서 조회한다.
- **CAL-4** 같은 시간대에 다른 일정이 있으면 경고하되 저장은 허용한다.

AC: 프로젝트 마감일을 바꾸면 캘린더에도 반영되고, 완납된 청구서의 기한은 완료로 표시된다.

### 4.8 매출 분석과 대시보드 (STATS)
- **STATS-1** 대시보드: 이번 달 매출, 미수금, 연체액, 이번 주 일정, 응답 대기 견적, 안 읽은 채팅
- **STATS-2** 분석: 기간 선택(이번 달, 최근 3/12개월, 올해, 직접 입력), 월별 매출 막대그래프, 고객별 매출 상위 5, 견적 승인율
- **STATS-3** 선택 기간의 입금과 환불 내역을 CSV로 내려받는다(UTF-8 BOM으로 엑셀 한글 깨짐 방지).

| 지표 | 정의 |
|---|---|
| 매출 | 기간 내 입금된 청구서의 `supplyAmount` 합 − 기간 내 환불의 `supplyAmount` 합 |
| 미수금 | 상태가 `ISSUED`인 청구서의 `totalAmount` 합 |
| 연체액 | 미수금 중 기한이 오늘(KST)보다 이전인 금액 |
| 승인율 | 기간 내 발송된 견적 중 승인 수 ÷ (승인 + 거절 + 만료 수). 분모가 0이면 "–" |

AC
- 1월 31일 23:59 KST 입금은 1월 매출, 2월 1일 00:00 KST 입금은 2월 매출이다.
- 1월에 입금되고 2월에 환불되면 1월 매출은 그대로이고 2월에서 차감한다.
- 같은 기간의 화면 합계와 CSV 합계가 일치한다.
- CSV에서 `=`, `+`, `-`, `@`로 시작하는 사용자 입력 텍스트는 수식으로 실행되지 않게 처리한다.

## 5. 금액 계산 규칙

모든 금액은 **원 단위 정수**다. 부동소수점으로 계산하지 않는다. 계산은 `src/domain/money.ts` 한 곳에만 두고, 서버가 계산한 값을 최종값으로 저장한다.

```text
lineAmount  = 반올림(수량 × 단가)        # 수량은 소수 둘째 자리까지
subtotal    = Σ lineAmount
supply      = subtotal − discount        # 공급가액

VAT          : vat = 버림(supply × 10%)
               total = supply + vat
WITHHOLDING  : incomeTax = 10원 미만 버림(supply × 3%)
               localTax  = 10원 미만 버림(incomeTax × 10%)
               withholding = incomeTax + localTax
               total = supply − withholding
NONE         : total = supply
```

**분할 청구:** `supply`, `vat`, `withholding`을 각각 비율대로 나눠 원 미만을 버린다. 마지막 항목은 남은 금액 전부를 가진다. 항목별 `total = supply + vat − withholding`이다.

**부분 환불:** 환불의 공급가액은 `버림(환불액 × 청구서 supply ÷ 청구서 total)`이다. 환불 누계가 전액이 되는 마지막 환불은 남은 공급가액 전부를 가진다.

필수 테스트 값

| 공급가액 | 유형 | 세금 | 최종 금액 |
|---:|---|---:|---:|
| 1,000,000 | VAT | +100,000 | 1,100,000 |
| 1,000,000 | WITHHOLDING | −33,000 | 967,000 |
| 1,234,567 | VAT | +123,456 | 1,358,023 |
| 1,234,567 | WITHHOLDING | −40,730 (37,030 + 3,700) | 1,193,837 |
| 1,234,567 | NONE | 0 | 1,234,567 |

1,234,567원 VAT 견적을 40/60으로 나누면 543,208원(493,826 + 49,382)과 814,815원(740,741 + 74,074)이다.

## 6. 상태 전이

표에 없는 전이는 409를 반환한다.

| 대상 | 현재 | 이벤트 | 다음 |
|---|---|---|---|
| 견적 | DRAFT | 발송 | SENT |
| | SENT | 고객 승인 / 거절 | ACCEPTED / DECLINED |
| | SENT | 프리랜서 취소 | CANCELED |
| 청구서 | SCHEDULED | 발행 | ISSUED |
| | SCHEDULED, ISSUED | 취소(진행 중인 결제가 없을 때) | CANCELED |
| | ISSUED | 결제 완료 / 입금 확인 | PAID |
| | PAID | 입금 확인 취소(계좌이체, 환불 없을 때) | ISSUED |
| | PAID, PARTIALLY_REFUNDED | 부분 환불 | PARTIALLY_REFUNDED |
| | PAID, PARTIALLY_REFUNDED | 전액 환불 완료 | REFUNDED |
| 결제 | READY | 승인 호출 시작 | CONFIRMING |
| | CONFIRMING | 성공 / 실패 | DONE / FAILED |
| | (없음) | 계좌이체 입금 확인 | DONE |
| | DONE | 입금 확인 취소(계좌이체만) | VOIDED |
| 환불 | PENDING | 성공 / 실패 | DONE / FAILED |
| 프로젝트 | ACTIVE | 완료 / 취소 | COMPLETED / CANCELED |

- 견적의 `만료`와 청구서의 `연체`는 저장하지 않고 날짜로 계산한다.
- 프로젝트를 취소해도 청구서는 자동으로 취소되거나 환불되지 않는다. 화면에서 남은 청구서를 안내한다.
- 카드 환불은 `PENDING`을 먼저 저장하고 멱등키로 취소 API를 호출한다. 결과를 모르면 대사 작업이 확정한다. `PENDING` 금액도 환불 한도에 포함한다.

## 7. 데이터 모델

공통: `id`(UUID), `createdAt`, `updatedAt`. 시각은 UTC `timestamptz`, 날짜만 필요한 값은 `date`(KST 기준)로 저장한다. 금액은 `bigint`다. 아래에서 `userId`는 소유 프리랜서를 뜻한다. 인증 라이브러리 테이블은 생략했다.

| 테이블 | 주요 필드 |
|---|---|
| `profiles` | userId(unique), displayName, phone, businessNumber?, defaultTaxType, bankName, bankAccount, bankHolder, tossClientKey?, tossSecretKeyEnc?, tossSecretLast4? |
| `clients` | userId, name, company?, email, phone?, memo?, portalTokenHash(unique), portalTokenEnc, archivedAt? |
| `quotes` | userId, clientId, number, title, status, taxType, discount, subtotal, supplyAmount, vatAmount, withholdingAmount, totalAmount, validUntil, deadline?, note?, sentAt?, acceptedAt?, acceptedName?, acceptedIp?, snapshot(jsonb)?, declineReason? |
| `quote_items` | quoteId, position, name, description?, quantity numeric(10,2), unitPrice, amount |
| `quote_installments` | quoteId, position, label, percent, issueOnAccept |
| `projects` | userId, clientId, quoteId(unique), title, status, deadline? |
| `invoices` | userId, clientId, projectId, number, position, label, status, taxType, supplyAmount, vatAmount, withholdingAmount, totalAmount, issuedAt?, dueDate?, paidAt? |
| `payments` | invoiceId, method(CARD/BANK_TRANSFER), status, amount, orderId(unique)?, paymentKey(unique)?, paidAt?, failureCode? |
| `refunds` | paymentId, status, amount, supplyAmount, reason, idempotencyKey(unique), refundedAt? |
| `messages` | clientId, sender(FREELANCER/CLIENT/SYSTEM), body, clientMessageId, seq(증가하는 정수) |
| `attachments` | messageId?, clientId, storageKey, fileName, mimeType, size |
| `chat_reads` | clientId, reader(FREELANCER/CLIENT), lastReadSeq, lastNotifiedSeq |
| `events` | userId, projectId?, clientId?, title, startsAt, endsAt, allDay, memo?, sharedWithClient |
| `email_logs` | dedupeKey(unique), type, status, sentAt? |

필수 제약
- `payments`: 한 `invoiceId`에 `CONFIRMING` 또는 `DONE`은 최대 하나(부분 유니크 인덱스)
- `messages`: `(clientId, sender, clientMessageId)` 유니크
- `quotes`, `invoices`: `(userId, number)` 유니크. 번호 형식은 `Q-2026-0001`, `INV-2026-0001`
- `events`: `endsAt >= startsAt`. 고객과 공유하려면 `clientId`가 있어야 함
- 프로젝트 마감일은 `projects.deadline`이 원본이다. 캘린더는 이를 조회하며 `events`에 복제하지 않는다. QUOTE-6의 "마감 일정 생성"은 이 필드의 설정을 뜻한다.

## 8. 화면

| 경로 | 화면 |
|---|---|
| `/` | 서비스 소개와 가입 버튼 |
| `/login`, `/signup`, `/reset-password`, `/onboarding` | 인증과 온보딩 |
| `/dashboard` | 대시보드 |
| `/clients`, `/clients/[id]` | 고객 목록, 상세 |
| `/quotes`, `/quotes/new`, `/quotes/[id]` | 견적 목록, 작성, 상세 |
| `/projects/[id]` | 진행 상태, 마감일, 청구서 |
| `/invoices`, `/invoices/[id]` | 청구서 목록, 상세, 환불 |
| `/chat`, `/chat/[clientId]` | 채팅 목록, 대화 |
| `/calendar` | 일정 |
| `/analytics` | 매출 분석 |
| `/settings` | 프로필, 계좌, 결제 키 |
| `/p/[token]` | 고객 포털 홈. 하위에 `/quotes/[id]`, `/invoices/[id]`, `/chat` |

UI 원칙
- 데스크톱은 왼쪽 사이드바, 모바일은 하단 탭(홈, 견적, 채팅, 일정, 더보기)을 쓴다. 최소 너비는 360px다.
- 모든 목록에 로딩, 빈 상태(다음 행동 버튼 포함), 오류 상태를 만든다.
- 금액은 `1,100,000원`, 날짜는 `2026. 12. 26.` 형식으로 표시한다.
- 발송, 환불, 취소, 링크 재발급은 영향을 설명하는 확인 창을 거친다.
- 키보드 조작, 폼 라벨, WCAG AA 명도 대비를 지킨다. 상태는 색만으로 구분하지 않는다.

## 9. 기술 설계

### 9.1 스택

| 영역 | 선택 |
|---|---|
| 앱 | Next.js(App Router), TypeScript strict, pnpm |
| UI | Tailwind CSS, shadcn/ui, Recharts |
| DB | PostgreSQL, Drizzle ORM |
| 인증 | Better Auth(이메일/비밀번호) |
| 검증 | Zod |
| 파일 | S3 호환 저장소(비공개 버킷) |
| 이메일 | Resend |
| PDF | `@react-pdf/renderer` + Pretendard |
| 테스트 | Vitest, Playwright |

버전은 시작 시점의 안정 버전으로 정하고 lockfile로 고정한다.

### 9.2 구조

```text
src/
  app/            # 페이지와 라우트 핸들러 (얇게 유지)
  domain/         # 금액, 상태 전이, 날짜: 외부 의존성 없는 순수 함수
  services/       # 유스케이스, 트랜잭션, 권한 검사
  adapters/       # payment, email, storage 인터페이스와 구현
  db/             # 스키마, 마이그레이션, 시드
  components/
tests/  e2e/
```

- 화면 내 변경은 Server Action, 외부 호출/폴링/다운로드는 라우트 핸들러를 쓴다. 둘 다 `services/`만 호출한다.
- 모든 서비스 함수는 첫 인자로 `actor`(프리랜서 `userId` 또는 포털 `clientId`)를 받고, 쿼리에 소유자 조건을 포함한다.

### 9.3 외부 서비스 어댑터

| 어댑터 | mock 동작 |
|---|---|
| `PaymentProvider` | 성공, 거절, 시간 초과를 고를 수 있는 가짜 결제 화면 |
| `EmailSender` | 콘솔과 `.local/emails/`에 저장 |
| `FileStorage` | `.local/uploads/`에 저장 |

환경 변수로 구현을 선택한다. `NODE_ENV=production`에서 mock 결제가 선택되면 앱 시작을 실패시킨다. 운영 빌드의 E2E가 필요하면 `ALLOW_MOCK_PAYMENT=true`를 명시한 경우만 허용한다.

### 9.4 라우트 핸들러

| 메서드와 경로 | 용도 | 권한 |
|---|---|---|
| `GET /api/chat/[clientId]/messages?after=&before=` | 메시지 조회 | 프리랜서 |
| `GET /api/portal/[token]/messages?after=&before=` | 메시지 조회 | 포털 |
| `GET /api/unread` | 안 읽은 수 | 프리랜서 |
| `GET /api/quotes/[id]/pdf`, `GET /api/portal/[token]/quotes/[id]/pdf` | PDF | 각각 |
| `GET /api/files/[id]`, `GET /api/portal/[token]/files/[id]` | 만료 URL로 이동 | 각각 |
| `GET /api/analytics/export` | CSV | 프리랜서 |
| `GET /p/[token]/pay/success`, `/fail` | 결제창 복귀 | 포털 |
| `POST /api/webhooks/toss/[userId]` | 결제 상태 변경 수신 | API 재조회로 검증 |
| `GET /api/cron/reconcile` | 결제와 환불 대사(10분마다) | `CRON_SECRET` |
| `GET /api/cron/notify` | 채팅과 기한 알림(10분마다) | `CRON_SECRET` |

오류 응답은 `{ "error": { "code": "QUOTE_EXPIRED", "message": "사용자용 한국어 문구" } }` 형식이다. 상태 코드는 400(입력), 401(미로그인), 404(없음 또는 권한 없음), 409(상태 충돌), 429(요청 과다)를 쓴다.

### 9.5 환경 변수
`DATABASE_URL`, `APP_URL`, `BETTER_AUTH_SECRET`, `ENCRYPTION_KEY`(32바이트), `CRON_SECRET`, `PAYMENT_PROVIDER`(mock/toss), `EMAIL_PROVIDER`(console/resend), `RESEND_API_KEY`, `EMAIL_FROM`, `STORAGE_PROVIDER`(local/s3), `S3_ENDPOINT`, `S3_REGION`, `S3_BUCKET`, `S3_ACCESS_KEY_ID`, `S3_SECRET_ACCESS_KEY`, `ALLOW_MOCK_PAYMENT`

`.env.example`을 제공하고, 시작할 때 Zod로 검증한다.

## 10. 이메일 알림

| 이벤트 | 수신자 |
|---|---|
| 견적 도착 | 고객 |
| 견적 승인 / 거절 | 프리랜서 |
| 청구서 발행, 기한 하루 전, 기한 3일 경과 | 고객 |
| 결제 완료 | 양쪽 |
| 환불 완료 | 고객 |
| 10분 이상 안 읽은 채팅 | 상대방 |

이메일은 DB 커밋 후 발송한다. 발송이 실패해도 원래 작업은 되돌리지 않는다. `email_logs.dedupeKey`로 중복을 막고, 실패분은 알림 cron이 최대 3번 재시도한다.

## 11. 비기능 요구사항

**보안**
- 포털 토큰은 32바이트 난수다. 조회용 SHA-256 해시와 링크 재표시용 암호문만 저장한다.
- 포털 토큰과 토스 시크릿 키는 AES-256-GCM으로 암호화한다.
- 포털 페이지는 `Referrer-Policy: no-referrer`와 `noindex`를 적용하고, 로그에서 토큰을 가린다. 결제창 연동에 리퍼러가 필요하면 토큰이 없는 출처(origin)만 전달한다.
- 로그인, 포털 조회, 메시지 전송, 파일 업로드에 요청 제한을 둔다. 기본값은 로그인 분당 10회, 메시지 분당 30회다.
- 업로드는 확장자와 실제 파일 형식을 서버에서 함께 확인한다.

**개인정보**
- 이용약관과 개인정보처리방침 페이지 자리를 만들고 가입 시 동의를 받는다. 문안은 법률 검토 후 넣는다.
- 카드 번호는 받지도 저장하지도 않는다. 주민등록번호는 수집하지 않는다.
- 탈퇴는 베타 기간에 문의로 접수한다. 거래 기록 보존 기간은 법률 검토로 정한다.

**성능과 운영**
- 고객 100명, 청구서 1,000건, 메시지 10,000건 시드에서 주요 조회의 서버 응답 p95는 500ms 이하다.
- 결제, 환불, 견적 승인은 요청 ID와 함께 구조화 로그로 남긴다.
- `CONFIRMING` 또는 환불 `PENDING`이 30분을 넘으면 오류 로그를 남긴다.

## 12. 구현 마일스톤

모든 마일스톤의 공통 완료 조건: `pnpm lint && pnpm typecheck && pnpm test && pnpm build` 통과

| 단계 | 구현 내용 | 추가 완료 조건 |
|---|---|---|
| **M0 기반** | 프로젝트 설정, DB와 마이그레이션, 어댑터와 mock, 레이아웃, 시드, CI, README | 빈 DB에서 README만 따라 하면 앱이 실행됨 |
| **M1 도메인** | `money`, 상태 전이, KST 날짜 함수 | 5장 테스트 값과 6장의 모든 허용/금지 전이 테스트 통과 |
| **M2 계정과 고객** | AUTH, CLIENT, 포털 토큰 | 사용자 간, 고객 간 접근 차단 테스트 통과 |
| **M3 견적** | QUOTE, 포털 견적 화면, PDF, 이메일 | E2E: 작성 → 발송 → 승인 → 프로젝트와 청구서 생성. 동시 승인 테스트 통과 |
| **M4 결제** | PAY, mock 결제 후 토스 연동, 환불, 웹훅, 대사 | E2E: 카드와 계좌이체 완주. 금액 조작, 중복 승인, 시간 초과 테스트 통과 |
| **M5 채팅** | CHAT, 첨부, 안 읽은 메시지 알림 | E2E: 브라우저 두 개로 5초 이내 수신 |
| **M6 일정** | CAL, 포털 공유 일정 | 비공유 일정이 포털 응답에 없음을 테스트 |
| **M7 분석** | STATS, CSV | 월 경계, 환불, 화면과 CSV 합계 일치 테스트 통과 |
| **M8 마무리** | 모바일, 접근성, 요청 제한, 성능 확인 | 아래 최종 시나리오 통과 |

**최종 E2E 시나리오:** 가입 → 고객 등록 → 1,000,000원 VAT 견적(선금 50%, 잔금 50%) 발송 → 고객 승인 → 선금 550,000원 카드 결제 → 양방향 채팅 → 잔금 청구 → 계좌이체 입금 확인 → 분석 화면에 매출 1,000,000원 표시 → 잔금 110,000원 부분 환불 기록 → 매출 900,000원 표시

## 13. 출시 전 사람이 확인할 사항

개발은 mock으로 진행할 수 있지만, 아래는 실제 서비스를 열기 전에 해결해야 한다.

| # | 확인 사항 | 영향 |
|---|---|---|
| O1 | 프리랜서 개인이 이 플랫폼의 결제 화면으로 토스페이먼츠 가맹 심사를 받을 수 있는지, 플랫폼이 가맹점 키를 보관해도 되는지 토스페이먼츠에 문의 | **불가하면 D3를 바꿔야 함.** 그동안 계좌이체만으로 베타 운영 가능 |
| O2 | D3 구조가 전자금융업 등록 대상이 아닌지, 통신판매 관련 의무가 있는지 법률 검토 | 출시 가능 여부 |
| O3 | 세액 계산과 끝수 처리 규칙을 세무사에게 확인. 특히 원천징수 분할 지급은 지급 건별로 계산하면 이 문서와 몇십 원 차이가 날 수 있음 | 5장 수정 |
| O4 | 이용약관, 개인정보처리방침, 거래 기록 보존 기간 | 11장 수정 |
| O5 | 서비스 이름, 도메인, 요금제 | 브랜딩과 수익 모델 |

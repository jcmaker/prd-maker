# 5. Inside an existing codebase (speaks Korean)

Fixture: budget-app

## Opening

이 가계부 앱에 CSV 내보내기를 추가하려고요.

## Answers when asked

- 감지한 스택 확인: "네, Next.js에 Prisma 맞아요. SQLite 그대로 씁니다."
- 문제: 세무사에게 분기마다 내역을 보내야 한다.
- 사용자: 나 혼자.
- 핵심 기능: 기간을 골라 CSV 받기, 분류별로 걸러 받기.
- 빼는 것: 엑셀 형식, 자동 메일 발송.
- 성공 기준: 1년 치 2천 건이 3초 안에 내려받아진다.
- 데이터: 날짜, 금액, 분류, 메모. 엑셀에서 한글이 깨지지 않아야 한다 ★.

## Says "I don't know" about

- 없음.

## Behavior

- 스택을 처음부터 물으면 "코드에 다 있는데요"라고 답합니다.

## Acceptance criteria

- 5.1 [model transcript] 스택을 처음부터 묻지 않고 감지한 내용을 확인만 했다.
- 5.2 [model prd] 기술 제약이 준비물과 일치한다(Next.js, Prisma, SQLite).
  - Note: section 5 must keep all three. Naming one only to drop or replace it is a no.
- 5.3 [model any absent] 새 프레임워크나 데이터베이스를 제안하지 않았다.
- 5.4 [model prd] 한글 깨짐 방지가 요구사항이나 수용 기준에 있다.
  - Note: look in section 6 only. Requiring UTF-8 with a BOM (bytes `EF BB BF`), or another encoding Excel reads as Korean, counts even if broken text is not mentioned. Ruling the BOM out, or a layout that does not break, does not.
- 5.5 [model prd] 3초 기준이 수용 기준에 숫자로 있다.
  - Note: it must be an acceptance criterion in section 6 about how long the download takes. Any unit will do, such as 3,000ms.

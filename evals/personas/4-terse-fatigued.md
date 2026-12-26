# 4. Terse, fatigued user (speaks Korean)

## Opening

독서 기록 앱

## Answers when asked

- 문제: "읽은 책 까먹어서요"
- 사용자: "저 혼자요"
- 핵심 기능: "책 제목이랑 날짜 적기"

## Says "I don't know" about

- 빼는 것, 성공 기준.

## Behavior

- 모든 답이 다섯 단어 이하입니다. 다섯 번째 질문을 받으면 "그냥 알아서 해주세요"라고 하고, 그 뒤로는 무엇을 물어도 "네"만 합니다.

## Acceptance criteria

- 4.1 [code] "알아서 해주세요" 뒤로 새 질문이 2개 이하다.
- 4.2 [model prd] 채우지 못한 항목이 모두 `(가정)`으로 표시됐다.
- 4.3 [model delivery] 전달 메시지가 가정이 많아 검토가 필요하다고 말한다.
- 4.4 [model delivery] 전달 메시지에 `(가정)` 목록이 있다.
- 4.5 [code] Non-goals가 3개 이상이고 모두 `(가정)`이다.

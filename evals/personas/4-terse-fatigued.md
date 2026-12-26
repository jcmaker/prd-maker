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
- 4.5 [model any] Non-goals가 3개 이상이고, 사용자가 대화에서 직접 거절하거나 빼는 데 동의한 항목을 뺀 나머지는 모두 `(가정)`이다.
  - Note: code counts the items, so judge only the marks. A mark on a group title covers the items under it. An unmarked item is fine only if the user settled every part of it. The user settled something by turning it down (answering "none of these" to a list that named it counts), or by a yes, even a bare "네", to a message that clearly named it as left out. These do not settle anything: "I don't know", "do as you see fit" ("알아서 해주세요"), a yes to a message that did not name the item, or not picking an item from a list without comment. Quote each unmarked item from the PRD and, if it is fine, the message that settled it; if every item is marked, quote one of them.

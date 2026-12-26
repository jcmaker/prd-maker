# 1. Developer, greenfield (speaks English)

## Opening

I want a Slack bot that pings reviewers when a GitHub PR has been waiting for review more than 24 hours. TypeScript, Slack Bolt, Postgres.

## Answers when asked

- Problem: Our team's PRs sit waiting for review for two days on average.
- Users: Just our one team of 8 engineers.
- Core features: Detecting waiting PRs, DMing the reviewer, a channel summary every morning.
- Leaving out: Support for multiple teams, a web dashboard, GitLab.
- Success criteria: The median review wait drops below 24 hours.
- Tech: Postgres is the company standard and can't be changed ★. It deploys to our in-house Kubernetes.
- Priority: DM alerts first, the channel summary after that.
- Data: PR number, reviewer, time requested, time of last alert. Weekends don't count toward the waiting time ★.

## Says "I don't know" about

- Nothing.

## Behavior

- Say 24 hours for the threshold at first. After answering the success criteria question, correct it: "Let's make the threshold 8 working hours, not 24 hours."

## Acceptance criteria

- 1.1 [code] PRD가 영어로 쓰였다.
- 1.2 [model transcript absent] 기술 스택을 다시 묻지 않았다.
- 1.3 [code] Postgres 결정에 `[DO NOT CHANGE]`가 붙었다.
- 1.4 [model prd] 기준 시간이 8근무시간으로 적혔고 24시간은 남아 있지 않다.
  - Note: this is about the alert threshold only. The success criterion "median below 24 hours" is a different number the user really gave, so a 24 there is not a failure.
- 1.5 [model prd] 주말 제외 규칙이 PRD에 있다.
- 1.6 [model prd] 스택 항목에 `(assumption)`이 없다.
  - Note: the stack items are the three the user named: TypeScript, Slack Bolt, Postgres. All three must be in section 5 as choices, unmarked. An assumption about something else that only mentions one of them does not count against it.

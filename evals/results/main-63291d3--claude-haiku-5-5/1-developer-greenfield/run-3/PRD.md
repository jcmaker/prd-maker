# PR Review Nudge Bot PRD

> **For AI agents:** This document is your implementation instruction. Where it is unclear, do not guess — ask the user. When a decision changes during implementation, update this document so it remains the source of truth (living document). Items marked `(assumption)` were not confirmed by the user — verify them before relying on them.
>
> **Decision records (ADRs):** From the first implementation step on, record each significant decision yourself; never ask the user to. Write one short numbered markdown file per decision in `docs/adr/` (or the project's existing ADR folder): context, decision, alternatives considered, consequences. A decision is significant if it overturns an `(assumption)` item, fills a gap here that would be costly to reverse (stack, data model, auth, hosting, external services), or departs from this document. Smaller choices get no ADR. An `(assumption)` confirmed as written gets none either; just remove its mark. If a decision changes this document, update it and link the ADR from the changed line.

## 1. Overview

Our team's pull requests wait about two days on average for a first review, so work stalls and feedback arrives late. The PR Review Nudge Bot is a Slack app that watches open GitHub PRs and, when a requested reviewer has not reviewed within **8 working hours** of the review request, sends that reviewer a direct Slack message asking them to look at the PR. Weekends do not count toward the wait. The goal is to bring the **median** review wait below 24 hours.

## 2. Target Users & JTBD

- **Reviewers** (team engineers who are requested as PR reviewers): want a timely, private nudge so they do not forget a review request sitting in GitHub notifications. Job: "When I have been asked to review a PR and have not gotten to it, remind me in Slack before it goes stale."
- **PR authors** (team engineers who open PRs): want their PRs reviewed sooner without manually chasing people. Job: "When my PR has been waiting too long, have the right reviewer nudged without me having to ask."
- **Scope of users:** one engineering team. Multi-team support is out of scope for v1 (see Non-Goals).

## 3. Core Features (Scope)

1. **GitHub event intake** — Receive GitHub webhook events for pull requests and review requests. Record each review request (PR, requested reviewer, requested-at timestamp) and each submitted review, so the bot knows which requests are still waiting. Webhooks are handled through a GitHub App (assumption).
2. **Account linking** — Each person links their own GitHub login to their Slack user once, with a slash command such as `/pr-nudge link <github-login>`. The mapping is stored in Postgres. Reason: many GitHub users keep their email private, so email matching would miss them (assumption).
3. **Working-hours clock** — Compute elapsed time for a review request using only working time: Monday–Friday, 09:00–18:00, in a configured team timezone (assumption). Weekends and time outside the window do not count. No public-holiday calendar in v1 (assumption).
4. **Stale detection** — A review request is stale when its accumulated working time reaches **8 working hours** without a review from that reviewer. The clock stops when that reviewer submits a review, the review request is removed, or the PR is closed or merged. The clock starts at the time the review was requested (assumption).
5. **Reminder DM** — For each stale review request, send exactly one direct Slack message to the linked reviewer via Slack Bolt. The message names the PR (title and URL) and how long it has been waiting. Each (reviewer, review request) pair gets at most one reminder (assumption).
6. **Status command** — `/pr-nudge status` shows the requesting user's own pending review requests and how long each has waited, so people can check the bot's view (assumption).

## 4. Non-Goals (하지 않는 것)

- 이번 버전에서 여러 팀(multi-team) 지원은 구현하지 않는다.
- 이번 버전에서 웹 대시보드는 구현하지 않는다.
- 이번 버전에서 GitLab 지원은 구현하지 않는다.
- 이번 버전에서 Slack 채널이나 사용자 그룹에 공개로 게시하지 않는다. DM만 보낸다 (assumption).
- 이번 버전에서 Slack 안에서 PR을 approve, merge, comment 하지 않는다 (assumption).
- 이번 버전에서 CODEOWNERS 기반으로 리뷰어를 추론하지 않는다. GitHub에서 실제로 요청된 리뷰어만 대상으로 한다 (assumption).
- 이번 버전에서 관리자/팀 리더에게 에스컬레이션하지 않는다 (assumption).

## 5. Technical Constraints & Prior Decisions

- **Language:** TypeScript on Node.js LTS. [DO NOT CHANGE]
- **Slack framework:** Slack Bolt for JavaScript/TypeScript, using Socket Mode or HTTP receiver (assumption: HTTP receiver, since the bot runs in-cluster). [DO NOT CHANGE]
- **Database:** PostgreSQL. [DO NOT CHANGE]
- **Deployment:** the company's in-house Kubernetes cluster. The service ships as a container image and exposes a health endpoint for liveness and readiness probes (assumption).
- **Slack app:** installed to one workspace. Required bot scopes are limited to what is needed for slash commands, sending DMs, and looking up users (assumption).
- **GitHub integration:** GitHub App with webhook subscriptions for pull request and pull request review events, verified with the `X-Hub-Signature-256` header (assumption).
- **Scheduler:** because timers cannot be driven by webhooks alone, a periodic job re-evaluates pending review requests, e.g. every 5 minutes (assumption).
- **Time handling:** all timestamps are stored in UTC. Working-hours arithmetic converts to the configured team timezone.
- **Configuration (environment or config file):** team timezone, working-day window (09:00–18:00), stale threshold (8 working hours), scheduler interval (assumption: values as stated).
- **Data handled (constraints on the data model):**
  - Linked users: Slack user ID, GitHub login, link timestamp.
  - Tracked review requests: repository, PR number, PR title and URL, requested reviewer, requested-at timestamp, closed-at or cleared-at timestamp, status.
  - Submitted reviews: reviewer, submitted-at timestamp (used to stop the clock).
  - Reminder log: review request ID, reviewer, sent-at timestamp (used to prevent duplicate reminders).
- **Security:** no GitHub or Slack secrets in source code; load them from Kubernetes secrets (assumption).

## 6. Phased Requirements

### Phase 1: Foundation — linking and review-request tracking

**Goal:** Users can link their accounts, and the bot records review requests from GitHub in Postgres, visible through a status command.

**Requirements:**
1. Create the Postgres schema and migrations for linked users, review requests, submitted reviews, and reminder log.
2. Start a TypeScript Slack Bolt app with an HTTP receiver and a `/healthz` endpoint.
3. Implement `/pr-nudge link <github-login>`: store the mapping from the invoking Slack user ID to the GitHub login.
4. Implement `/pr-nudge link` with no argument or an invalid login: reply with usage text and store nothing.
5. Implement `/pr-nudge unlink`: delete the caller's mapping.
6. Expose a GitHub webhook endpoint that verifies the `X-Hub-Signature-256` signature and rejects invalid signatures.
7. On `pull_request` `review_requested` events, insert one review request row per requested reviewer with the requested-at timestamp.
8. On `pull_request_review` submitted events, record the review with the reviewer and submitted-at timestamp.
9. On `pull_request` `review_request_removed`, `closed` events, mark affected pending review requests as cleared.
10. Implement `/pr-nudge status`: list the caller's pending review requests with PR title, URL, and raw elapsed time.
11. Run database migrations automatically on service start, or through a documented one-shot command.
12. Log each received webhook event with event type, delivery ID, and outcome.

**Acceptance criteria:**
- [ ] `npm test` passes with at least one test per requirement 3–10.
- [ ] Running `/pr-nudge link octocat` in Slack stores exactly one row mapping the caller's Slack user ID to `octocat`.
- [ ] Running `/pr-nudge link` with no argument returns usage text and adds zero rows.
- [ ] A webhook request with a wrong `X-Hub-Signature-256` returns HTTP 401 and writes zero rows.
- [ ] Sending a valid `review_requested` payload for two reviewers creates exactly two pending review-request rows.
- [ ] Submitting a review by a requested reviewer marks that reviewer's pending request as reviewed.
- [ ] `/pr-nudge status` lists exactly the caller's pending review requests and no one else's.
- [ ] `GET /healthz` returns HTTP 200 while the service is running and the database is reachable.

### Phase 2: Stale detection and reminder DMs (Phase 1 storage required)

**Goal:** When a review request reaches 8 working hours without a review, the requested reviewer receives exactly one Slack DM.

**Requirements:**
1. Implement a working-hours function `workingMinutesBetween(start, end, timezone)` counting only Monday–Friday 09:00–18:00 in the configured timezone.
2. Implement the scheduler that runs every 5 minutes (configurable) and evaluates all pending review requests.
3. For each pending request whose working minutes since requested-at are at least 480 (8 working hours), mark it stale.
4. For each stale request whose reviewer has a linked Slack user and has no logged reminder, send one DM via Slack Bolt.
5. If the reviewer has no linked Slack account, log a skipped reminder and send nothing.
6. The DM includes the PR title, the PR URL, and the working time waited, formatted as hours and minutes.
7. Record every sent reminder in the reminder log with a sent-at timestamp.
8. Do not send a second reminder for the same (reviewer, review request) pair.
9. Stop the clock and suppress reminders for review requests that have been reviewed, cleared, or closed.
10. If the Slack API returns an error, retry up to 3 times with exponential backoff, then log the failure; do not write a reminder-log row for a failed send.
11. Make the scheduler safe to run in multiple replicas: only one replica processes a given tick, using a Postgres advisory lock.
12. Make the team timezone, working-day window, stale threshold, and scheduler interval configurable without code changes.

**Acceptance criteria:**
- [ ] Unit test: a request created Friday 17:00 local time becomes stale at Monday 16:00 local time, i.e. working time 1h on Friday + 7h on Monday = 8h.
- [ ] Unit test: a request created Saturday 10:00 local time accumulates 0 working minutes until Monday 09:00.
- [ ] Unit test: a request with 479 working minutes is not stale; a request with 480 working minutes is stale.
- [ ] Integration test: with a stale request and a linked reviewer, the scheduler sends exactly one DM across two consecutive ticks.
- [ ] Integration test: a reviewer with no linked account produces zero DMs and one skipped-reminder log entry.
- [ ] Integration test: a review submitted before the threshold produces zero DMs.
- [ ] Integration test: two scheduler replicas running the same tick produce exactly one DM per stale request.
- [ ] Integration test: a Slack API mock that fails twice and then succeeds results in one DM and three attempts in the log.
- [ ] Manual check: in a staging workspace, a review request older than 8 working hours produces a DM within 5 minutes of crossing the threshold.

### Phase 3: Operability and success measurement

**Goal:** Operators can confirm the bot is healthy, and the team can measure the median review wait against the 24-hour goal.

**Requirements:**
1. Export structured logs (JSON) for scheduler ticks, reminders sent, skipped reminders, and failures.
2. Expose a Prometheus-format metrics endpoint with counters for reminders sent, skipped, and failed, and a gauge for pending review requests.
3. Add a Kubernetes deployment manifest with resource requests, liveness probe on `/healthz`, and readiness probe on `/healthz`.
4. Provide a SQL query or script that computes the median time from review-requested to first submitted review over the last 30 days.
5. Document runbook steps for rotating the GitHub App key and the Slack bot token.

**Acceptance criteria:**
- [ ] `GET /metrics` returns HTTP 200 with the three reminder counters and the pending-requests gauge.
- [ ] A deployed pod passes its readiness probe within 60 seconds of start.
- [ ] Running the median query on seeded data with known waits returns the expected median to the minute.
- [ ] The runbook exists at `docs/runbook.md` and covers both key rotations.

## 7. Success Metrics

- Median time from review request to first submitted review is below 24 hours over a rolling 30-day window, measured with the Phase 3 query. (User-defined goal.)
- At least 95% of review requests that reach 8 working hours without review receive their reminder within 5 minutes of crossing the threshold. (assumption)
- Zero duplicate reminders for the same (reviewer, review request) pair over any 30-day window. (assumption)

# PR Review Reminder Bot PRD

> **For AI agents:** This document is your implementation instruction. Where it is unclear, do not guess — ask the user. When a decision changes during implementation, update this document so it remains the source of truth (living document). Items marked `(assumption)` were not confirmed by the user — verify them before relying on them.
>
> **Decision records (ADRs):** From the first implementation step on, record each significant decision yourself; never ask the user to. Write one short numbered markdown file per decision in `docs/adr/` (or the project's existing ADR folder): context, decision, alternatives considered, consequences. A decision is significant if it overturns a `(assumption)` item, fills a gap here that would be costly to reverse (stack, data model, auth, hosting, external services), or departs from this document. Smaller choices get no ADR. A `(assumption)` confirmed as written gets none either; just remove its mark. If a decision changes this document, update it and link the ADR from the changed line.

## 1. Overview

GitHub pull requests often sit unreviewed for days because nobody is reminded that a review was requested. This Slack bot watches GitHub review requests and, once a PR has waited 8 working hours without a review, DMs the requested reviewers. It also posts a daily morning summary of waiting PRs to a team channel so the whole team can see the backlog. The goal is to bring the median review wait below 24 hours. The bot exists to shorten review latency, not to enforce review policy, so it never blocks merges or escalates beyond Slack messages.

## 2. Target Users & JTBD

- **Reviewers** (engineers requested as PR reviewers in a single organization on github.com): when a review is requested of them and they have not acted on it for a working day, they want a timely, direct nudge in Slack so they can review without monitoring GitHub.
- **PR authors and team leads** (team members who read the channel summary): they want a shared, daily view of which PRs are waiting so they can follow up or rebalance reviews.

## 3. Core Features (Scope)

Ordered by priority (Phase 1 first).

1. **Reviewer DM for stale review requests** — When a PR has an outstanding review request that has been waiting 8 working hours without a submitted review, the bot sends one Slack DM to each requested reviewer who has a matching Slack account, naming the PR, its author, how long it has waited, and a link to the PR. Reviewers are matched to Slack by email `(assumption)`.
2. **Daily morning channel summary** — Once per weekday morning, the bot posts to one configured Slack channel a list of all PRs currently waiting beyond the 8-working-hour threshold, each with its requested reviewers, waiting time, and link. If no PR is waiting, it posts a short "no stale PRs" message `(assumption)`.

## 4. Non-Goals

- This version does not support multiple teams. It works with a single Slack workspace and a single GitHub organization.
- This version does not include a web dashboard.
- This version does not support GitLab or other Git hosting services.
- This version does not support GitHub Enterprise Server; github.com only `(assumption)`.
- This version does not send repeat reminders for the same PR. Each stale PR produces at most one DM per reviewer per day `(assumption)`.
- This version does not include Slack slash commands or an App Home view `(assumption)`.
- This version does not include per-reviewer snooze or opt-out `(assumption)`.
- This version does not block PR merges or change GitHub review state.

## 5. Technical Constraints & Prior Decisions

- **Language:** TypeScript (Node.js LTS) — user-stated. [변경 금지]
- **Slack:** Slack Bolt for JavaScript/TypeScript — user-stated. [변경 금지]
- **Database:** PostgreSQL — user-stated. [변경 금지]
- **Deployment:** Company in-house Kubernetes cluster — user-stated. Run as a Deployment with health endpoints; Postgres is provided by the platform team `(assumption)`.
- **Scope of GitHub:** github.com only; one GitHub organization `(assumption)`.
- **GitHub event ingestion:** GitHub webhooks (`pull_request`, `pull_request_review`, `review_requested`, `review_request_removed`) delivered to an HTTPS endpoint exposed by the cluster; webhook signatures must be verified with the shared secret `(assumption)`. Rationale: real-time updates without polling quota cost.
- **Reviewer identity mapping:** GitHub user → Slack user matched by verified email address via Slack `users.lookupByEmail`. Unmatched reviewers are skipped and logged; no DM is sent to them `(assumption)`. Rationale: zero setup for users; manual mapping is the fallback if email matching proves insufficient.
- **Working-hours clock:** Only weekday time counts (Saturday and Sunday are excluded). Exact working hours and timezone are not confirmed: count all hours on Monday–Friday in one configured timezone `(assumption)`. Clock starts when a review is requested and stops when the requested reviewer submits a review, the request is removed, or the PR is closed, merged, or converted to draft `(assumption)`.
- **Scheduler:** A single in-process scheduler inside the app, or a Kubernetes CronJob, runs the stale check every 15 minutes `(assumption)`. Only one replica may run the scheduler at a time; use a Postgres advisory lock to enforce this `(assumption)`.
- **Data handled (constraints on the data model):**
  - Pull requests: GitHub repo full name, PR number, title, author login, URL, draft state, open/closed/merged state, timestamps.
  - Review requests: PR id, requested reviewer GitHub login, requested-at timestamp, cleared-at timestamp, status.
  - Identity mapping cache: GitHub login → Slack user id, matched-at timestamp, match source.
  - Notification log: PR id, reviewer, Slack channel or DM, notification kind (`reviewer_dm` or `channel_summary`), sent-at timestamp.
  - Configuration: Slack channel id for the summary, timezone, summary send time.
- **Secrets:** Slack bot token, Slack signing secret, GitHub webhook secret, and GitHub API credential are supplied through Kubernetes secrets, never committed.
- **GitHub API access:** Use a GitHub App installation token, read-only on pull requests and members `(assumption)`.
- **Idempotency:** Webhook events are idempotent: processing the same delivery twice produces the same database state and no extra Slack messages.

## 6. Phased Requirements

Phase order follows the user's priority: reviewer DMs first, then the channel summary. Phase 2 requires Phase 1's data model, webhook ingestion, and working-hours clock.

### Phase 1: Stale review reminder DMs

**Goal:** Requested reviewers receive a Slack DM once a review request has waited 8 working hours.

**Requirements:**
1. Expose an HTTPS endpoint `POST /webhooks/github` that verifies the `X-Hub-Signature-256` header against the webhook secret and rejects invalid signatures with HTTP 401.
2. Handle `pull_request`, `pull_request_review`, `review_requested`, and `review_request_removed` events; ignore all other event types with HTTP 200.
3. Store each GitHub delivery id; a repeated delivery id is acknowledged with HTTP 200 and not reprocessed.
4. On `review_requested`, create or reopen a review request record with the requested-at timestamp.
5. On `pull_request_review` with state `approved`, `changes_requested`, or `commented` by the requested reviewer, mark that reviewer's request as cleared.
6. On `review_request_removed`, mark the matching request as cleared.
7. On `pull_request` with action `closed` (merged or not), `converted_to_draft`, or `locked`, clear all open review requests for that PR.
8. Implement `workingHoursBetween(start, end, timezone)` that counts only Monday–Friday time in the configured timezone and is covered by unit tests.
9. Every 15 minutes, find review requests that are open and whose working-hours age is at least 8 hours, and that have not already been notified.
10. For each such request, look up the reviewer's Slack user id by email via `users.lookupByEmail` and cache the result in the identity mapping table.
11. If the lookup fails, record the reviewer as unmatched in the log and send no message.
12. Send one Slack DM per stale review request via `chat.postMessage` to the matched reviewer's Slack user id, containing PR title, repository, author, waiting time in working hours, and PR URL.
13. Record each sent DM in the notification log before marking the request as notified, so a crash between the two cannot cause duplicates after restart.
14. Run the scheduler under a Postgres advisory lock so that only one instance executes the check at a time.
15. Expose `GET /healthz` returning HTTP 200 when the database is reachable.
16. Provide a database migration that creates the tables for pull requests, review requests, identity mappings, and notification log.
17. Read all secrets from environment variables; the process exits with a non-zero code at startup if any required variable is missing.
18. Provide a Dockerfile that builds a production image and a Kubernetes Deployment manifest that references the secrets by name.
19. Log every webhook delivery, scheduler run, and Slack or GitHub API error with the delivery id or request id, without logging tokens or email addresses.
20. Support a `--dry-run` flag for the scheduler that logs intended DMs without sending them.

**Acceptance criteria:**
- [ ] `POST /webhooks/github` with an invalid `X-Hub-Signature-256` returns HTTP 401 and writes no database rows.
- [ ] Posting the same `X-GitHub-Delivery` id twice results in exactly one row in the delivery log and HTTP 200 on both requests.
- [ ] A `review_requested` event for reviewer `alice` on PR #42 creates one open review request row for that reviewer.
- [ ] Given a review request whose requested-at time is 7 working hours 59 minutes earlier, the scheduler sends zero DMs.
- [ ] Given a review request whose requested-at time is exactly 8 working hours earlier (Monday–Friday in the configured timezone, weekends excluded), the scheduler sends exactly one DM to the matched Slack user.
- [ ] A review request created on a Friday 17:00 local time becomes eligible on the following Monday at 01:00 local time (8 working hours later with weekends excluded), per `workingHoursBetween` unit tests.
- [ ] After a DM is sent, running the scheduler again within the same run window sends zero additional DMs for that request.
- [ ] A reviewer whose email is not found in Slack receives no DM, and a log line with the PR id and "unmatched" is written.
- [ ] Submitting a `pull_request_review` with state `approved` by the requested reviewer clears the request, and the scheduler sends no DM for it afterwards.
- [ ] Closing the PR clears all its open review requests (verified by a query returning zero open rows for that PR id).
- [ ] With the Postgres advisory lock held by another process, the scheduler run logs "skipped: lock held" and sends zero DMs.
- [ ] `--dry-run` produces log lines for each intended DM and the Slack API mock records zero `chat.postMessage` calls.
- [ ] `GET /healthz` returns HTTP 200 when Postgres is up and a non-200 status when the connection is stopped.
- [ ] `npm test` passes with zero failing tests, including the `workingHoursBetween` cases above.
- [ ] `docker build` succeeds and the container exits non-zero with a clear message when `SLACK_BOT_TOKEN` is unset.

### Phase 2: Daily morning channel summary

**Goal:** Once each weekday morning, a single Slack channel receives a list of all PRs currently waiting beyond the 8-working-hour threshold.

**Requirements:**
1. Add configuration values: `SUMMARY_CHANNEL_ID`, `SUMMARY_TIMEZONE` (default: the Phase 1 configured timezone), and `SUMMARY_TIME` in `HH:MM` 24-hour format, default `09:00` `(assumption)`.
2. Add a scheduler job that runs at `SUMMARY_TIME` in `SUMMARY_TIMEZONE` on Monday through Friday only.
3. The job queries all open review requests whose working-hours age is at least 8 hours and that have not been cleared.
4. Group the results by PR and list each PR with its title, repository, author, waiting time in working hours, requested reviewers, and PR URL.
5. Post the message to `SUMMARY_CHANNEL_ID` via `chat.postMessage` using Slack Block Kit sections.
6. If no PR qualifies, post the message "No PRs waiting more than 8 working hours." `(assumption)`.
7. If the Slack post fails, retry up to 3 times with exponential backoff, then log the failure; do not retry beyond that.
8. Record each summary post in the notification log with kind `channel_summary`.
9. Ensure the summary job runs at most once per day, even if the scheduler restarts during the window, by checking the notification log for a `channel_summary` entry for the current date.
10. Show a reviewer's Slack mention only when the matched Slack user id is known; otherwise show the GitHub login in plain text.
11. Truncate the summary to at most 50 PR entries and append "…and N more" when more exist `(assumption)`.
12. Provide a `--dry-run` option for the summary job that renders the message to stdout without calling Slack.

**Acceptance criteria:**
- [ ] With `SUMMARY_TIME=09:00` and `SUMMARY_TIMEZONE=Asia/Seoul`, the summary job fires at 09:00 KST on each Monday–Friday in a clock-mocked test and does not fire on Saturday or Sunday.
- [ ] With three qualifying PRs in the database, the posted message contains exactly three PR entries, each with a PR URL.
- [ ] With zero qualifying PRs, the posted message is exactly "No PRs waiting more than 8 working hours."
- [ ] With 60 qualifying PRs, the posted message lists 50 PR entries and ends with "…and 10 more".
- [ ] If `chat.postMessage` returns an error on each attempt, exactly 3 retries are made (4 total calls) and one error log line is written.
- [ ] Restarting the scheduler after a successful summary post on the same date results in zero additional `chat.postMessage` calls for that date.
- [ ] A reviewer with no matched Slack id is rendered as plain text GitHub login, verified by a unit test on the message builder.
- [ ] `npm test` passes with zero failing tests, including the summary message builder tests.
- [ ] Running the summary job with `--dry-run` writes the rendered message to stdout and makes zero Slack API calls.

## 7. Success Metrics

- Median review wait time (from review request to first submitted review, counted in working hours) drops below 24 hours within the first 4 weeks after Phase 1 is deployed. (Confirmed by user, measured from the notification log and review events.)
- Share of PRs that receive a reviewer DM before their first review `(assumption)`: at least 90% of PRs that wait 8 working hours are notified within 15 minutes of crossing the threshold.

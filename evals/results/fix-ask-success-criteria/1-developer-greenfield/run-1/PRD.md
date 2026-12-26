# PR Review Reminder Bot PRD

> **For AI agents:** This document is your implementation instruction. Where it is unclear, do not guess — ask the user. When a decision changes during implementation, update this document so it remains the source of truth (living document). Items marked `(assumption)` were not confirmed by the user — verify them before relying on them.
>
> **Decision records (ADRs):** From the first implementation step on, record each significant decision yourself; never ask the user to. Write one short numbered markdown file per decision in `docs/adr/` (or the project's existing ADR folder): context, decision, alternatives considered, consequences. A decision is significant if it overturns an `(assumption)` item, fills a gap here that would be costly to reverse (stack, data model, auth, hosting, external services), or departs from this document. Smaller choices get no ADR. An `(assumption)` confirmed as written gets none either; just remove its mark. If a decision changes this document, update it and link the ADR from the changed line.

## 1. Overview

GitHub pull requests sit waiting because reviewers don't notice, or forget, that a review was requested. This Slack bot sends a reviewer a DM once a PR has waited 8 working hours for their review, and posts a channel summary each morning of the PRs still waiting. The goal is to bring the team's median review wait below 24 hours.

## 2. Target Users & JTBD

One team of 8 engineers sharing one Slack workspace.

- **Reviewer:** When a PR has been waiting on me, I want a direct reminder with a link, so I can review it before it blocks a teammate.
- **PR author:** When my PR is waiting, I want the reviewer reminded automatically, so I don't have to chase them.
- **Team:** Each morning, we want one list of the PRs waiting for review, so we can decide what to review first.

## 3. Core Features (Scope)

1. **Reviewer DM** — When a requested reviewer has not reviewed a PR within 8 working hours, the bot sends them a Slack DM linking to the PR. It sends one DM per review request.
2. **Weekend-aware waiting time** — Saturdays and Sundays never count toward the waiting time. This applies to the DM threshold, the digest and the success metric.
3. **Morning digest** — The bot posts one summary each morning to the team channel, listing every PR still waiting for review and who it is waiting on.

## 4. Non-Goals

- This version does not include a web dashboard or admin UI; settings live in configuration.
- This version does not include snooze buttons or other interactive controls in Slack messages.
- This version does not send repeat or escalation pings for the same review request.
- This version does not assign, suggest or change reviewers. (assumption)
- This version does not write to GitHub: no comments, labels, approvals or merges. (assumption)
- This version does not account for public holidays or personal vacation; they count as normal weekdays. (assumption)
- This version does not support multiple teams, multiple Slack workspaces or public installation. (assumption)

## 5. Technical Constraints & Prior Decisions

**Decided by the user**

- Database: Postgres — company standard. `[DO NOT CHANGE]`
- Language and Slack framework: TypeScript with Slack Bolt.
- Hosting: the company's in-house Kubernetes.
- DM threshold: 8 working hours.

**Defaults**

- GitHub sync: poll the GitHub API every 5 minutes instead of using webhooks, because an in-house cluster may not accept inbound traffic. (assumption)
- Slack connection: Bolt in Socket Mode, so no public URL is needed. The bot handles no inbound Slack events in this version. (assumption)
- GitHub auth: a GitHub App with read-only access to pull requests and metadata, so access is not tied to one person's account. (assumption)
- GitHub host: `GITHUB_API_URL` defaults to `https://api.github.com` and can point to GitHub Enterprise Server, because the user did not say which one the team uses. (assumption)
- Working hours: Mon–Fri 9:00–17:00, configurable. The user has not decided the hours; this default makes 8 working hours equal one full working day. (assumption)
- Time zone: one IANA time zone for the whole team, set in `TEAM_TIMEZONE`. It is required and has no default, because the user has not decided it. (assumption)
- User matching: a config file maps GitHub usernames to Slack user IDs, which is enough for 8 people. (assumption)
- Process model: one replica runs both polling and scheduling, so two instances cannot send the same message. (assumption)

**Definitions**

- **Wait start:** the time the review was requested, or the time the PR left draft if that is later. (assumption)
- **Wait end:** the reviewer submits any review (approve, request changes or comment), the request is removed, or the PR is closed, merged or returned to draft. (assumption)
- **Re-request:** asking the same reviewer again after they reviewed creates a new review request with its own wait and its own DM. (assumption)
- **Team requests:** when a GitHub team is requested instead of a person, the PR appears in the digest under the team name and no DM is sent. (assumption)

**Data stored or displayed**

- Pull requests: repository, number, title, URL, author, state, draft status.
- Review requests: PR, reviewer or team, wait start, wait end, end reason.
- Reviews: PR, reviewer, submission time.
- Sent messages: type (DM or digest), review request or digest date, sent time, Slack message ID.

## 6. Phased Requirements

### Phase 1: Reviewer DMs

**Goal:** A reviewer gets exactly one Slack DM when a PR has waited 8 working hours for their review.

**Requirements:**

1. Read these settings at startup: repository list, `TEAM_TIMEZONE`, working days and hours, DM threshold (default 8 hours), polling interval, and the user mapping file path.
2. If a required setting is missing or invalid, exit with a non-zero code and an error naming that setting.
3. Read GitHub, Slack and database credentials from environment variables supplied by Kubernetes Secrets, and never log them.
4. Create and update the Postgres schema through versioned migrations.
5. On each poll, sync open PRs, their review requests and their reviews from every configured repository.
6. When a tracked PR is no longer open, fetch and store its final state and any reviews submitted since the last poll.
7. Calculate working hours between two times in `TEAM_TIMEZONE`, counting only configured working days and hours and handling daylight saving changes.
8. Send a DM when an active review request for an individual reaches the threshold.
9. Include the PR title, repository, number, author, working hours waited and a link to the PR in the DM.
10. Send no DMs on Saturday or Sunday; if one is overdue because of downtime, send it on the next working day. (assumption)
11. Record each sent DM and enforce one DM per review request with a database uniqueness constraint.
12. If a reviewer has no Slack mapping, log a warning with their GitHub username and continue processing other requests.
13. If a GitHub or Slack call fails or is rate-limited, log it, honor any `Retry-After` value, and retry on a later poll without stopping the process.
14. Provide a `DRY_RUN` setting that logs messages instead of sending them and does not record them as sent. (assumption)
15. Provide a health endpoint that Kubernetes probes can call.
16. Provide a Dockerfile, Kubernetes manifests, and a README covering setup, required GitHub and Slack permissions, and local running.

**Acceptance criteria:**

- [ ] `npm run build` and `npm test` exit with code 0.
- [ ] Starting without `TEAM_TIMEZONE` exits with a non-zero code and an error containing `TEAM_TIMEZONE`.
- [ ] With the default hours, a test shows a review requested Friday 16:00 reaches the threshold Monday 16:00.
- [ ] With the default hours, a test shows a review requested Saturday 12:00 has 0 working hours on Sunday 23:59 and 8 on Monday 17:00.
- [ ] A test shows no DM is sent at 7 h 59 min and exactly 1 DM is sent once 8 h is reached.
- [ ] A test running 10 more polls and a process restart after a recorded DM sends 0 further DMs for that request.
- [ ] A test shows 0 DMs for a PR that is in draft, closed or merged, or already reviewed by that reviewer.
- [ ] A test shows a re-requested review produces 1 new DM after another 8 working hours.
- [ ] A test with 1 unmapped and 1 mapped overdue reviewer logs 1 warning and sends 1 DM.
- [ ] A test in which Slack returns HTTP 429 once ends with exactly 1 DM sent.
- [ ] With `DRY_RUN=true`, an overdue request produces a log entry and 0 Slack API message calls.
- [ ] In the cluster, the pod reports Ready, and an overdue test PR produces a DM within 10 minutes of reaching the threshold.

### Phase 2: Morning Digest (requires Phase 1's synced PR data and working-hours calculation)

**Goal:** The team channel gets one summary each working morning of the PRs still waiting for review.

**Requirements:**

1. Add settings for the digest channel ID and digest time.
2. Post the digest Monday to Friday at 9:00 in `TEAM_TIMEZONE`. (assumption)
3. Include every non-draft open PR with at least one active review request, including those below the 8-hour threshold. (assumption)
4. For each PR, show the title as a link, repository, author, pending reviewers and longest working hours waited.
5. Sort PRs by longest wait first and mark those at or over the DM threshold. (assumption)
6. Show reviewers without a Slack mapping, and requested teams, by their GitHub names.
7. Show reviewer names as plain text so the digest does not trigger a second notification. (assumption)
8. If no PRs are waiting, post a one-line message saying so. (assumption)
9. Record each digest and enforce one per calendar date with a database uniqueness constraint.
10. If the bot was down at digest time, post on recovery if it is before 12:00 that day; otherwise skip that day. (assumption)
11. If the list exceeds Slack's message size limits, continue it in the digest's thread.

**Acceptance criteria:**

- [ ] `npm test` exits with code 0, including all Phase 1 tests.
- [ ] A test clock moved from Friday 00:00 to Monday 23:59 produces exactly 2 digests, on Friday and Monday.
- [ ] A test with PRs waiting 2, 10 and 5 working hours lists them as 10, 5, 2 and marks only the 10-hour PR as overdue.
- [ ] A test with 0 waiting PRs posts exactly 1 message.
- [ ] Restarting the process after the digest is recorded posts 0 more digests that day.
- [ ] A test starting the bot at 11:00 after a missed digest posts 1 digest; starting it at 13:00 posts 0.
- [ ] A test with 100 waiting PRs shows all 100 across the digest and its thread.
- [ ] In the cluster, the digest appears in the configured channel within 10 minutes of the configured time.

### Phase 3: Review Wait Metric (requires Phase 1's stored review requests and reviews)

**Goal:** The team can check whether the median review wait is below 24 hours.

**Requirements:**

1. Provide an `npm run metrics` command that prints the median review wait for PRs first reviewed in the last 28 days. (assumption)
2. Measure each PR from its first wait start to its first submitted review by anyone other than the author, counting all 24 hours of each weekday and excluding Saturday and Sunday. (assumption)
3. Print the number of PRs measured and the number still waiting for a first review, so a low median cannot hide unreviewed PRs. (assumption)
4. Accept a `--days` option to change the period. (assumption)

**Acceptance criteria:**

- [ ] `npm test` exits with code 0, including all Phase 1 and Phase 2 tests.
- [ ] A test shows a review requested Friday 12:00 and submitted Monday 12:00 measures 24 hours.
- [ ] A test with waits of 10, 20 and 60 hours reports a median of 20 hours and a count of 3.
- [ ] With 0 reviewed PRs in the period, `npm run metrics` prints a "no data" message and exits with code 0.

## 7. Success Metrics

- The median review wait is below 24 hours.
- The wait runs from review request to first review, counting all hours except weekends, over a rolling 28 days as reported by `npm run metrics`. (assumption)

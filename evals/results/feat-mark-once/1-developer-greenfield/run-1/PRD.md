# PR Review Reminder Bot PRD

> **For AI agents:** This document is your implementation instruction. Where it is unclear, do not guess — ask the user. When a decision changes during implementation, update this document so it remains the source of truth (living document). Items marked `(assumption)` were not confirmed by the user — verify them before relying on them.
>
> **Decision records (ADRs):** From the first implementation step on, record each significant decision yourself; never ask the user to. Write one short numbered markdown file per decision in `docs/adr/` (or the project's existing ADR folder): context, decision, alternatives considered, consequences. A decision is significant if it overturns an `(assumption)` item, fills a gap here that would be costly to reverse (stack, data model, auth, hosting, external services), or departs from this document. Smaller choices get no ADR. An `(assumption)` confirmed as written gets none either; just remove its mark. If a decision changes this document, update it and link the ADR from the changed line.

## 1. Overview

GitHub pull requests stall when reviewers don't notice that a review is waiting on them. This bot sends each pending reviewer a Slack direct message once a PR has waited 8 working hours for review, and posts a summary of waiting PRs to the team channel every morning. The goal is faster first reviews: a median review wait below 24 hours, with weekends not counted.

## 2. Target Users & JTBD

One team of 8 engineers sharing one Slack workspace and one GitHub organization.

- **Reviewer:** When a PR has been waiting on me for a full working day, I want a private nudge with a link, so I can review it before it blocks a teammate.
- **Team:** When the day starts, I want to see which PRs are waiting for review, so we can clear them early.

## 3. Core Features (Scope)

Features are in priority order: the direct message comes first, the summary second (assumption).

1. **Overdue review DM** — When a review request has waited 8 working hours without a review, the bot sends the pending reviewer one Slack direct message. Only Monday to Friday counts; weekend time never does. Working hours are 9:00–17:00 (assumption), in one shared team time zone (assumption). The user has not decided the hours or the time zone, so both are settings, and the time zone has no default. A review by anyone other than the PR author or a bot ends the wait for all pending reviewers of that PR (assumption). Draft PRs are ignored until marked ready for review (assumption).

2. **Morning channel summary** — Every morning the bot posts one message to the team channel listing the PRs waiting for review. It posts at the start of working hours (assumption), and not on weekends (assumption). It lists every waiting PR, including those not yet at 8 working hours (assumption). If nothing is waiting, it posts a short message saying so (assumption).

3. **Review wait report** — A command-line report prints the median review wait, so the team can check the success metric in section 7 (assumption).

## 4. Non-Goals

- This version sends one DM per review request and does not repeat reminders — the user left repeats out of v1.
- This version has no snooze button — the user left it out of v1.
- This version has no slash command for listing waiting PRs — the user left it out, and the morning summary covers the need.
- This version serves one team only; other teams, companies and per-tenant installs are not supported — it is an internal tool for 8 engineers.
- This version has no web interface or user login — all interaction happens in Slack, and settings live in the deployment configuration (assumption).
- This version does not handle public holidays or personal time off; a weekday holiday counts as a normal working day (assumption) — this avoids a calendar integration.

## 5. Technical Constraints & Prior Decisions

- Language and Slack framework: TypeScript with Slack Bolt — chosen by the user.
- Database: Postgres — company standard. `[DO NOT CHANGE]`
- Hosting: the team's in-house Kubernetes cluster — chosen by the user.
- Starting point: a new codebase (assumption).
- GitHub access: the bot polls the GitHub API instead of receiving webhooks, so the cluster needs no public endpoint (assumption).
- GitHub credentials: a read-only access token with access to the watched repositories, supplied as a Kubernetes secret (assumption).
- Slack connection: Bolt runs in Socket Mode, which also needs no public endpoint (assumption).
- Process model: one replica, with the old pod stopped before a new one starts, so two instances never send the same message.
- Data stored: PR identity (repository, number, title, link, author), review requests (reviewer, start time, end time, end reason), first review time, sent DMs, and posted summaries (assumption).
- Settings: watched repositories, summary channel, GitHub-username-to-Slack-user-ID map, working hours and time zone.

## 6. Phased Requirements

### Phase 1: Overdue review DMs

**Goal:** Every pending reviewer gets exactly one DM when their review request reaches 8 working hours.

**Requirements:**

1. Read all settings and secrets from the environment or a mounted config file. If a required value is missing, including the time zone, exit with an error naming it.
2. Create the Postgres schema through versioned migrations.
3. Poll the watched repositories every 5 minutes for open PRs, their pending reviewers and their reviews.
4. Take the request time from GitHub's PR timeline, not from when the bot first saw the request.
5. Start the wait at the later of the review request time and the time the PR was last marked ready for review.
6. When a team is requested as reviewer, treat each member of that GitHub team as a pending reviewer (assumption).
7. End the wait when a qualifying review is submitted, the request is removed, or the PR is closed, merged or converted to draft.
8. Treat a re-requested review as a new review request with a new wait and its own DM (assumption).
9. Compute working time in the configured time zone, counting only configured hours from Monday to Friday, and stay correct across daylight saving changes.
10. When a wait reaches 8 working hours, DM the reviewer with the PR title, link, repository, author and working hours waited.
11. Send DMs only during working hours; a DM that becomes due but could not be sent in time goes out when working hours next begin (assumption).
12. Record each sent DM in Postgres, with a uniqueness constraint per review request, so restarts do not cause repeats.
13. If Slack or GitHub returns an error or a rate limit, log it and retry on a later poll without stopping the process.
14. If a reviewer has no Slack mapping, log a warning with the GitHub username and continue with the others.
15. On first launch, send DMs for PRs that are already overdue (assumption).
16. Provide a Dockerfile, Kubernetes manifests, and a README covering Slack app scopes, GitHub token permissions and all settings.
17. Provide a health endpoint for Kubernetes probes, reachable inside the cluster only.

**Acceptance criteria:** (time-based tests use an injected clock and 9:00–17:00 working hours)

- [ ] `npm run build` and `npm test` exit with code 0.
- [ ] A review requested Friday 15:00 triggers no DM at Monday 14:59 and is due at Monday 15:00.
- [ ] A review requested Saturday 12:00 becomes due at Monday 17:00, and its DM is sent no later than the start of working hours on Tuesday.
- [ ] Polling the same overdue PR 10 times, with a process restart in between, sends exactly 1 DM per pending reviewer.
- [ ] A PR with two pending reviewers sends 0 DMs if either one reviews it before the threshold.
- [ ] A comment-only review by the PR author does not end the wait.
- [ ] A draft PR with requested reviewers sends 0 DMs.
- [ ] Starting without a time zone setting exits with a non-zero code and names the missing setting.
- [ ] A simulated Slack failure followed by a successful poll during working hours results in exactly 1 delivered DM.

### Phase 2: Morning channel summary (requires Phase 1's polling and stored review requests)

**Goal:** The team channel gets one accurate summary of waiting PRs each weekday morning.

**Requirements:**

1. Post the summary to the configured channel at the start of working hours, using data refreshed by a poll immediately before.
2. Show each PR's title, link, author, pending reviewers and working hours waited.
3. Sort by longest wait first and visibly mark PRs at or above 8 working hours.
4. Show reviewers by name without an @mention, so the summary does not notify them a second time (assumption).
5. Show the GitHub username for reviewers with no Slack mapping.
6. Record each posted summary by date so a restart does not post it twice.
7. If the bot was down at the scheduled time, post when it recovers on the same day during working hours; otherwise skip that day (assumption).
8. Split the list across messages when it exceeds Slack's message size limit, so no PR is dropped.

**Acceptance criteria:**

- [ ] With 3 waiting PRs, one summary lists all 3, longest wait first.
- [ ] A PR that has been reviewed, closed or converted to draft does not appear.
- [ ] Across a simulated Monday to Sunday, exactly 5 summaries are posted.
- [ ] Restarting the process after the summary is posted produces 0 further summaries that day.
- [ ] With 0 waiting PRs, the bot posts the message saying nothing is waiting.

### Phase 3: Review wait report (requires Phase 1's stored request and review times)

**Goal:** The team can check the success metric with one command.

**Requirements:**

1. Provide `npm run report:review-wait`, which prints the median review wait and the number of PRs measured.
2. Measure each PR once, from its first review request (or when it was marked ready, if later) to its first qualifying review (assumption).
3. Count all 24 hours of each weekday and none of Saturday or Sunday, in the team time zone (assumption). The user confirmed the weekend exclusion only; confirm the rest of this rule before building the report.
4. Cover PRs first reviewed in the last 28 days by default (assumption), with an option to change the period.
5. Keep this calculation separate from the 8-working-hour DM threshold, which counts working hours only.

**Acceptance criteria:**

- [ ] A PR requested Friday 12:00 and first reviewed Monday 12:00 measures 24 hours.
- [ ] For waits of 10, 20 and 40 hours, the report prints a median of 20 hours and a count of 3.
- [ ] With no reviewed PRs in the period, the report prints a count of 0 and exits with code 0.

## 7. Success Metrics

- The median review wait drops below 24 hours, weekends not counted, measured with the Phase 3 report a few weeks after launch. How the 24 hours is counted on weekdays is still undecided; Phase 3 holds the working rule.

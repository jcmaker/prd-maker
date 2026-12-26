# PR Review Reminder Bot PRD

> **For AI agents:** This document is your implementation instruction. Where it is unclear, do not guess — ask the user. When a decision changes during implementation, update this document so it remains the source of truth (living document). Items marked `(assumption)` were not confirmed by the user — verify them before relying on them.
>
> **Decision records (ADRs):** From the first implementation step on, record each significant decision yourself; never ask the user to. Write one short numbered markdown file per decision in `docs/adr/` (or the project's existing ADR folder): context, decision, alternatives considered, consequences. A decision is significant if it overturns an `(assumption)` item, fills a gap here that would be costly to reverse (stack, data model, auth, hosting, external services), or departs from this document. Smaller choices get no ADR. An `(assumption)` confirmed as written gets none either; just remove its mark. If a decision changes this document, update it and link the ADR from the changed line.

## 1. Overview

GitHub pull requests stall when reviewers don't notice that someone is waiting on them. This Slack bot detects PRs waiting for review, sends the reviewer a direct message once the wait reaches 8 working hours, and posts a channel summary every morning. The goal is faster first reviews: a median wait below 24 hours.

## 2. Target Users & JTBD

The users are one team of 8 engineers sharing one Slack workspace. Each engineer is both a PR author and a reviewer.

- **Reviewer:** When a PR has been waiting on me for a full working day, I want a direct message with a link, so I can review it without having to watch GitHub.
- **Author:** When my PR is waiting, I want the reviewer reminded automatically, so I don't have to chase them.
- **Team:** At the start of the day, I want one list of all waiting PRs, so we can see what is stuck.

## 3. Core Features (Scope)

1. **Waiting PR detection** — The bot finds open PRs in the configured repositories that have an outstanding review request, and measures how long each reviewer has been waited on. Only working hours count: 9:00-17:00 UTC, Monday to Friday, as a configurable placeholder (assumption). The user has not chosen the hours or timezone; both must be settled before launch. Draft PRs are ignored, and their clock starts when they are marked ready for review (assumption). Public holidays count as normal working days (assumption).
2. **Reviewer DM** — When a review request reaches 8 working hours without a review from that reviewer, the bot sends them a Slack DM. Each review request produces at most one DM; requesting the same reviewer again after a review starts a new request and a new clock (assumption).
3. **Morning channel summary** — Every morning the bot posts one message to a configured Slack channel listing all PRs waiting for review. It posts at 9:00 in the team timezone (assumption), Monday to Friday only (assumption). It includes PRs that have not yet reached 8 working hours, longest wait first (assumption).

## 4. Non-Goals

- This version sends no repeat reminders for the same review request — the morning summary keeps unreviewed PRs visible (assumption).
- This version has no snooze button — with one DM per request there is nothing recurring to pause (assumption).
- This version has no slash command — the DM and the summary already deliver the information (assumption).
- This version supports one team in one Slack workspace; multi-team settings and multi-workspace installation are excluded — it is an internal tool for a single team of 8.
- This version has no web dashboard or login — users interact only through Slack, and operators change settings in configuration (assumption).
- This version only reads from GitHub; it does not assign reviewers, comment, or merge — its purpose is to remind people (assumption).

## 5. Technical Constraints & Prior Decisions

- Language: TypeScript, on Node.js — stated by the user.
- Slack framework: Slack Bolt — stated by the user.
- Storage: Postgres — company standard. `[DO NOT CHANGE]`
- Hosting: the team's in-house Kubernetes — stated by the user.
- GitHub access: poll the GitHub API instead of receiving webhooks, so the cluster needs no public URL (assumption).
- GitHub authentication: a GitHub App with read-only access to pull requests and metadata — not tied to one person's account (assumption).
- GitHub host: github.com, not a self-hosted GitHub Enterprise Server (assumption).
- Slack connection: Bolt in Socket Mode, which needs no public URL. Version 1 only sends messages and handles no inbound Slack events (assumption).
- Runtime: one replica that runs polling and scheduling in the same process — sufficient for one team. Duplicate prevention must rely on Postgres, not on process memory.
- Settings: working hours, timezone, threshold, summary time, channel, repositories, and the GitHub-to-Slack user mapping live in a config file mounted from a ConfigMap. Tokens and the database URL come from Kubernetes Secrets.
- Data handled: PR repository, number, title, URL, author, and state; reviewer GitHub logins and matching Slack user IDs; review request times; submitted review times; and a record of sent DMs and summaries. History is kept indefinitely, and source code and review text are never stored (assumption).

## 6. Phased Requirements

### Phase 1: Detection and reviewer DMs

**Goal:** Reviewers receive a Slack DM when a PR has waited on them for 8 working hours.

**Requirements:**

1. Load and validate the config at startup. If a required value is missing or invalid, exit with a non-zero code and an error naming the field.
2. Apply database schema changes through versioned migrations.
3. Poll the configured repositories every 5 minutes for open PRs, outstanding review requests, and submitted reviews.
4. Take each request's start time from GitHub's review request event, not from the time the bot first saw it.
5. If a PR was a draft when the review was requested, start the clock when it was marked ready for review.
6. Calculate waiting time from the configured working hours, working days, and timezone, including daylight saving changes.
7. Treat a request as finished when that reviewer submits any review (approve, request changes, or comment), the request is removed, or the PR is closed or merged (assumption).
8. When a request reaches the threshold (default 8 working hours), send that reviewer one DM with the PR title, link, repository, author, and working hours waited.
9. If several reviewers are requested on one PR, track and message each one separately (assumption).
10. If a review is requested from a GitHub team instead of a person, record it but send no DM (assumption).
11. Send no DMs on Saturday or Sunday; hold a DM delayed by an outage until Monday 9:00 (assumption).
12. On first launch, send DMs for requests that are already past the threshold (assumption).
13. Find the reviewer's Slack account through the configured mapping. If there is no mapping, log a warning with the GitHub login and continue with the other reviewers.
14. Record each DM in Postgres, with a uniqueness rule per review request, so restarts do not send it again.
15. If GitHub or Slack returns an error or a rate limit, log it and retry on a later poll without stopping the process.
16. Provide a dry-run command that prints each waiting request, its reviewer, and its working hours waited, without sending Slack messages.
17. Provide a Dockerfile, Kubernetes manifests, a health check endpoint, and a README covering GitHub App setup, Slack app setup, and configuration.
18. Keep tokens out of logs.

**Acceptance criteria:**

- [ ] With 9:00-17:00 working hours, an automated test shows that a request made Friday at 15:00 reaches 8 working hours on Monday at 15:00.
- [ ] An automated test shows that a request made Saturday at 12:00 reaches 8 working hours on Monday at 17:00.
- [ ] Changing the hours or timezone in the config changes the calculated wait in an automated test, with no code change.
- [ ] The dry-run command lists a test PR with an outstanding review request and sends 0 Slack messages.
- [ ] A request that passes the threshold on a weekday produces exactly 1 DM within 10 minutes (assumption).
- [ ] Restarting the process after a DM was sent produces 0 additional DMs for that request.
- [ ] A request reviewed before the threshold produces 0 DMs.
- [ ] A draft PR produces 0 DMs.
- [ ] With one unmapped and one mapped reviewer both past the threshold, the log contains the unmapped login and the mapped reviewer receives 1 DM.
- [ ] After a simulated Slack failure, the process is still running and the DM is delivered on a later poll.
- [ ] Starting with a missing Slack token exits with a non-zero code and names the missing setting.
- [ ] The Kubernetes deployment reaches the Ready state and its health check returns HTTP 200.

### Phase 2: Morning summary and success measurement

Requires Phase 1's detection, stored review requests, and Slack connection.

**Goal:** The team sees all waiting PRs in one channel message each weekday morning and can measure whether reviews are getting faster.

**Requirements:**

1. Post one summary to the configured channel at the configured time and timezone.
2. List each waiting PR once, with its title, link, author, outstanding reviewers, and longest working-hours wait.
3. Visually distinguish PRs at or past the 8-working-hour threshold from those below it.
4. Include PRs waiting on a GitHub team, showing the team name.
5. Show reviewers by Slack display name without notifying them; show the GitHub login if there is no mapping (assumption).
6. When no PRs are waiting, post a one-line message saying so (assumption).
7. If the list exceeds Slack's message size limit, continue it in the message's thread so that no PR is dropped.
8. Record each summary in Postgres by date so that restarts do not post it twice.
9. If the bot was down at the scheduled time, post the summary when it recovers before 12:00 that day; otherwise skip that day (assumption).
10. Provide a command that prints the median first-review wait for PRs whose first review request falls in the last 30 days (assumption).
11. For that median, measure from a PR's first review request, or from ready for review if later, to the first review submitted by anyone other than the author. Count all 24 hours of each weekday and exclude Saturday and Sunday (assumption).
12. In the median, count open unreviewed PRs with their wait so far, and exclude PRs closed or merged without a review (assumption).

**Acceptance criteria:**

- [ ] With 3 waiting PRs, the summary contains exactly those 3 links, ordered from longest to shortest wait.
- [ ] A PR with 2 outstanding reviewers appears once and shows both names.
- [ ] The summary appears in the channel within 5 minutes of the configured time (assumption).
- [ ] Automated tests with a simulated clock show 0 summaries on Saturday and Sunday and 1 on Monday.
- [ ] Restarting the process after the summary was posted produces 0 additional summaries that day.
- [ ] With 0 waiting PRs, exactly 1 one-line message is posted.
- [ ] With 100 waiting PRs, all 100 links appear across the message and its thread.
- [ ] For a fixed test data set with waits of 4, 10, and 30 hours, the median command prints 10 hours.
- [ ] An automated test shows that a first review Monday at 15:00 for a request made Friday at 15:00 counts as 24 hours in the median.

## 7. Success Metrics

- One month after launch, the median first-review wait over the previous 30 days is below 24 hours, as printed by the Phase 2 median command.

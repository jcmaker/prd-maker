# PR Review Reminder Bot PRD

> **For AI agents:** This document is your implementation instruction. Where it is unclear, do not guess — ask the user. When a decision changes during implementation, update this document so it remains the source of truth (living document). Items marked `(assumption)` were not confirmed by the user — verify them before relying on them.
>
> **Decision records (ADRs):** From the first implementation step on, record each significant decision yourself; never ask the user to. Write one short numbered markdown file per decision in `docs/adr/` (or the project's existing ADR folder): context, decision, alternatives considered, consequences. A decision is significant if it overturns an `(assumption)` item, fills a gap here that would be costly to reverse (stack, data model, auth, hosting, external services), or departs from this document. Smaller choices get no ADR. An `(assumption)` confirmed as written gets none either; just remove its mark. If a decision changes this document, update it and link the ADR from the changed line.

## 1. Overview

Pull requests stall because reviewers do not notice that a review is waiting on them. This Slack bot detects GitHub PRs awaiting review, DMs each reviewer after 8 working hours, and posts a summary to the team channel every weekday morning. The goal is to bring the team's median review wait below 24 hours, with weekends excluded.

## 2. Target Users & JTBD

The users are one team of 8 engineers sharing one Slack workspace. Each engineer is both a PR author and a reviewer.

- **Reviewer:** when a review has been waiting on me for 8 working hours, I want a direct message with a link, so I can review it before it blocks a teammate.
- **PR author:** when my PR is waiting, I want the reviewer reminded automatically, so I do not have to chase them.
- **Team:** when the workday starts, I want to see every waiting PR in one channel post, so we can clear the queue.

## 3. Core Features (Scope)

1. **Waiting PR detection** — The bot polls GitHub for open PRs with outstanding review requests and calculates how long each reviewer has been waited on. Saturdays and Sundays never count toward waiting time.
2. **Reviewer DM** — When a review request reaches 8 working hours without a review, the bot sends that reviewer one Slack DM with a link to the PR. It sends one DM per review request.
3. **Morning channel summary** — Every Monday to Friday morning, the bot posts one message to the team channel listing the PRs that are waiting and who each is waiting on.

## 4. Non-Goals

- This version does not send repeat reminders or escalate to the channel after the first DM.
- This version does not include a snooze button or any other interactive Slack control.
- This version does not include a slash command for listing waiting PRs.
- This version does not support other teams, other companies, or multiple Slack workspaces.
- This version does not account for public holidays or individual time off; those days count as normal weekdays (assumption).
- This version does not include a web dashboard or admin UI; settings are changed through configuration (assumption).
- This version does not write to GitHub: it does not comment on, label, assign or merge PRs (assumption).

## 5. Technical Constraints & Prior Decisions

**Stack and hosting**

- Language: TypeScript — chosen by the user. `[DO NOT CHANGE]`
- Slack framework: Slack Bolt — chosen by the user. `[DO NOT CHANGE]`
- Database: Postgres — company standard. `[DO NOT CHANGE]`
- Hosting: the company's in-house Kubernetes cluster. `[DO NOT CHANGE]`
- Codebase: new project, with no existing code to integrate.
- Replicas: one running instance, so two pollers cannot send the same message (assumption).

**Connections**

- GitHub data is collected by polling, using outbound connections only. The user has not decided whether the cluster can accept inbound traffic, and polling works either way.
- Poll interval: 5 minutes, configurable; this is short relative to an 8-hour threshold (assumption).
- Slack connects through Bolt's Socket Mode, because it needs no public endpoint (assumption).
- GitHub credential: a read-only token or GitHub App installation covering only the configured repositories (assumption).
- Credentials are supplied through Kubernetes Secrets and are never stored in the repository, database or logs (assumption).

**Time rules**

- **Weekdays:** Monday to Friday count; Saturday and Sunday do not. `[DO NOT CHANGE]`
- **Working hours:** time between the configured start and end of the workday, on weekdays. Used for the 8-hour DM threshold. No lunch break is deducted (assumption).
- **Weekday hours:** all 24 hours of each weekday, nights included. Used only for the success metric.
- Workday start and end are undecided. Both are configurable, with 09:00–18:00 as a placeholder (assumption).
- The team time zone is undecided. It is a required setting with no default, given as an IANA name such as `Europe/Paris`.
- DM threshold: 8 working hours.

**Waiting rules**

- A wait starts when the reviewer is requested or when the PR leaves draft, whichever is later (assumption).
- A wait ends when that reviewer submits any review (approve, request changes or comment), the request is removed, the PR returns to draft, or the PR is closed or merged (assumption).
- Requesting the same reviewer again after their review starts a new wait, which can trigger a new DM (assumption).
- Requests to a GitHub team rather than a person appear in the summary under the team's name and do not trigger DMs (assumption).

**Data handled**

- Pull requests: repository, number, title, URL, author, draft state, open/closed state.
- Review requests: PR, reviewer, wait start time, wait end time, end reason.
- Reviews: PR, reviewer, submission time, for calculating the success metric.
- User mapping: GitHub username to Slack user ID, maintained as a config list.
- Sent messages: type (DM or summary), related review request or summary date, sent time.
- The bot stores no source code, diffs or review comment text (assumption).

## 6. Phased Requirements

### Phase 1: Waiting PR detection

**Goal:** Running one command shows every review the team is waiting on and for how long.

**Requirements:**

1. Read all settings from configuration: repositories, time zone, workday start and end, DM threshold, poll interval, user mapping, and credentials.
2. Exit at startup with a non-zero code and a message naming the setting when a required setting is missing or invalid.
3. Create and update the Postgres schema through versioned migrations.
4. Poll every configured repository at the configured interval.
5. On each poll, process every PR updated since the last successful poll, including closed ones, so a PR opened and reviewed between polls is still recorded. On the first run, import all open PRs plus every PR updated in the previous 30 days, which supplies the baseline in Section 7 (assumption).
6. Take wait start and end times from GitHub event timestamps, not from the time of the poll.
7. Store PRs, review requests and reviews without creating duplicates when the same data is polled again.
8. Calculate working hours and weekday hours as defined in Section 5, in the configured time zone, including across daylight saving changes.
9. Read every page of paginated GitHub results.
10. When a GitHub request fails or is rate limited, log the error and retry on a later poll without exiting or advancing the last successful poll time.
11. Provide a command, `npm run waiting`, that prints repository, PR number, reviewer and working hours waited for each open wait (assumption).
12. Provide a container image and Kubernetes manifests for deploying the bot.

**Acceptance criteria:**

- [ ] `npm test` exits with code 0.
- [ ] A test shows that, with a 09:00–18:00 workday, a wait starting Monday 15:00 reaches 8 working hours at Tuesday 14:00.
- [ ] A test shows that, with a 09:00–18:00 workday, a wait starting Friday 17:00 reaches 8 working hours at Monday 16:00.
- [ ] A test shows that Friday 17:00 to Monday 09:00 equals 16 weekday hours.
- [ ] A test shows that a wait starting on Saturday has 0 working hours at Monday 09:00.
- [ ] Starting the bot without a time zone exits with a non-zero code and prints the name of the missing setting.
- [ ] With a test PR awaiting one reviewer, `npm run waiting` prints exactly one row for that PR and reviewer.
- [ ] After that reviewer submits a review and one poll completes, `npm run waiting` no longer prints the row.
- [ ] A test starting with an empty database shows a PR merged 20 days ago, with its reviews, stored after the first poll.
- [ ] Polling the same unchanged data twice leaves the PR, review request and review row counts unchanged.
- [ ] A test simulating a GitHub 500 response shows the process still running and the next poll succeeding.
- [ ] After the manifests are applied to the cluster, the bot's pod reports `Ready`.

### Phase 2: Reviewer DM (requires Phase 1's stored waits and working-hour calculation)

**Goal:** Each reviewer gets one Slack DM when a review has waited 8 working hours on them.

**Requirements:**

1. After each poll, find open waits that have reached the DM threshold and have no recorded DM.
2. Look up the reviewer's Slack user ID in the user mapping and send the DM through Slack Bolt.
3. Include the PR title, repository, PR number, author, working hours waited and a link to the PR.
4. Send at most one DM per review request, enforced by a uniqueness constraint in Postgres.
5. Send DMs only during working hours; hold any that become due during an outage until the next working period (assumption).
6. When a Slack request fails, log the error and retry on the next poll.
7. When a reviewer has no Slack mapping, log a warning with their GitHub username and continue with the other reviewers.
8. Provide a dry-run setting that logs messages instead of sending them (assumption).

**Acceptance criteria:**

- [ ] A test shows no DM at 7 hours 59 minutes of working time and exactly one DM at 8 hours.
- [ ] Running 10 more polls after a DM is sent produces 0 additional DMs for that review request.
- [ ] Restarting the bot after a DM is sent produces 0 additional DMs for that review request.
- [ ] A PR with two overdue reviewers produces exactly two DMs, one to each.
- [ ] A test shows 0 DMs sent on Saturday and Sunday.
- [ ] A test simulating one Slack failure shows the DM delivered on the next poll.
- [ ] With one unmapped and one mapped overdue reviewer, the log names the unmapped user and the mapped reviewer receives a DM.
- [ ] A DM received in the real Slack workspace contains all 6 items from requirement 3, and its link opens the correct PR.
- [ ] With dry run on, 0 Slack messages are sent and each due message appears in the log.

### Phase 3: Morning channel summary and success metric (requires Phase 1's stored waits and Phase 2's Slack connection)

**Goal:** The team sees the full review queue each weekday morning and can check whether the median wait is improving.

**Requirements:**

1. Add settings for the summary channel and summary time.
2. Post one summary to the channel each Monday to Friday at the configured time, defaulting to the start of the workday (assumption).
3. List every PR with an open wait, including those under the DM threshold (assumption).
4. For each PR, show its title, link, the reviewers or teams it is waiting on, and the longest working hours waited.
5. Sort PRs by longest wait first.
6. When no PRs are waiting, post a one-line message saying so (assumption).
7. Post at most one summary per date, enforced by a uniqueness constraint in Postgres.
8. If the bot was down at the summary time, post when it recovers on the same day, provided the workday has not ended (assumption).
9. When a listed reviewer has no Slack mapping, show their GitHub username.
10. When the list exceeds Slack's message limits, show the longest waits that fit and state how many were left out.
11. Provide a command, `npm run metrics`, that prints the median review wait and the number of PRs counted over the last 30 days, as defined in Section 7 (assumption).

**Acceptance criteria:**

- [ ] A test shows exactly one summary at the configured time on each of Monday to Friday, and 0 on Saturday and Sunday.
- [ ] Restarting the bot after the summary is posted produces 0 additional summaries that day.
- [ ] With three waiting PRs at 2, 10 and 5 working hours, the summary lists them in the order 10, 5, 2.
- [ ] With no waiting PRs, the summary is a single line saying no reviews are waiting.
- [ ] A test starting the bot 1 hour after the summary time shows exactly one summary posted.
- [ ] A test with 200 waiting PRs posts without a Slack error and states the number left out.
- [ ] A summary appears in the configured channel of the real Slack workspace, and each PR link opens the correct PR.
- [ ] With test waits of 10, 20 and 40 weekday hours, `npm run metrics` prints a median of 20 and a count of 3.

## 7. Success Metrics

- One month after launch, the median review wait is below 24 weekday hours. Weekends are excluded and weekday nights are included.
- Measurement: for each PR first reviewed in the last 30 days, the weekday hours from its first review request (or from leaving draft, if later) to its first submitted review by someone other than the author (assumption).
- Baseline: record the same median for the 30 days before launch, so the change can be compared (assumption).

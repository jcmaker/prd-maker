# PR Review Reminder Bot PRD

> **For AI agents:** This document is your implementation instruction. Where it is unclear, do not guess: ask the user. When a decision changes during implementation, update this document so it remains the source of truth (living document). Items marked `(assumption)` were not confirmed by the user, so verify them before relying on them.

## 1. Overview

GitHub PRs stall because reviewers don't notice they are being waited on. This Slack bot detects PRs that are waiting for review, DMs the reviewer after 8 working hours, and posts a summary to the team channel every morning. The goal is to bring the median wait for a first review below 24 hours.

## 2. Target Users & JTBD

One team of 8 engineers, sharing one Slack workspace and one GitHub organization.

- **Reviewer:** when a review I owe has been waiting too long, I want a direct reminder with a link, so I can unblock my teammate without checking GitHub for requests.
- **PR author:** when my PR is waiting, I want the reviewer reminded automatically, so I don't have to chase them.
- **Team:** at the start of the day, we want one list of waiting PRs, so we can decide what to review first.

## 3. Core Features (Scope)

Listed in build order, which follows the order the user named them (assumption).

1. **Waiting PR detection**: the bot finds open PRs with outstanding review requests and calculates how long each reviewer has kept the PR waiting, in working hours. Weekends never count.
2. **Reviewer DM**: when a review request reaches 8 working hours without a review, the bot sends that reviewer a Slack DM linking to the PR.
3. **Morning channel summary**: every morning the bot posts one message to the team channel listing the PRs waiting for review and how long each has waited.

## 4. Non-Goals

- This version has no web dashboard or other web UI.
- This version serves one team only: one Slack workspace and one GitHub organization.
- This version supports GitHub only; GitLab is excluded.
- This version sends one DM per review request, with no repeat reminders and no escalation (assumption).
- This version has no snooze button or other interactive message controls (assumption).
- This version has no slash commands (assumption).
- This version has no public holiday or personal vacation calendar; a weekday holiday counts as a working day (assumption).

## 5. Technical Constraints & Prior Decisions

**Stack and hosting**

- TypeScript, Slack Bolt and Postgres `[DO NOT CHANGE]`
- Deploys to the team's in-house Kubernetes `[DO NOT CHANGE]`
- Poll the GitHub API every 5 minutes instead of receiving webhooks, so the cluster needs no public URL (assumption)
- Run Bolt in Socket Mode, for the same reason. The cluster needs outbound HTTPS access to Slack and GitHub (assumption)
- Authenticate to GitHub as a GitHub App with read-only access to pull requests, so access isn't tied to one person's account (assumption)
- Run exactly one replica with the `Recreate` deployment strategy, so two instances never send the same message (assumption)

**Time rules**

- The DM threshold is 8 working hours `[DO NOT CHANGE]`
- Saturday and Sunday never count toward waiting time `[DO NOT CHANGE]`
- Working hours are weekdays 9:00–18:00, with no lunch deduction, in one team timezone. Hours and timezone are configurable; the timezone has no default and must be set (assumption)
- DMs are sent only during working hours. One that comes due outside them, for example after an outage, waits until the next working period starts (assumption)
- The summary is posted at 9:30 on weekdays, and the time is configurable (assumption)

**What counts as waiting**

- A wait starts at the reviewer's latest review request, or when the PR last left draft if that is later. Draft PRs and PRs with no requested reviewer are not waiting (assumption)
- A wait ends when the reviewer submits any review (approve, request changes or comment), the request is removed, the PR returns to draft, or the PR is closed or merged (assumption)
- A review requested from a GitHub team appears in the summary under the team's name and triggers no DM, because no single person owns it (assumption)

**Data and configuration**

- PR data: repository, number, title, URL, author, state
- Review request data: PR, reviewer, wait start, wait end, end reason
- First review data: time of the PR's first review request and time of its first submitted review
- Message data: message type, review request or summary date, status, sent time
- Settings, including the repository list, the summary channel and the GitHub-login-to-Slack-user-ID mapping, live in a config file mounted from a ConfigMap, because 8 people are easy to maintain by hand (assumption)
- Credentials are supplied through Kubernetes Secrets and never committed or logged (assumption)

## 6. Phased Requirements

Times in the acceptance criteria use the default working hours and summary time from section 5. Update them if those defaults change.

### Phase 1: Waiting PR detection

**Goal:** Show a correct list of waiting reviews, with working-hour wait times, from real GitHub data.

**Requirements:**

1. Load and validate the config at startup. If a required value is missing, exit with a non-zero code and name the missing value.
2. Create and update the Postgres schema through versioned migrations.
3. Poll every configured repository on the configured interval, handling paginated results.
4. Store PRs and review requests, and open or close waits according to section 5. A new review request after a completed review starts a new wait.
5. Calculate elapsed working hours with one shared function that takes start time, end time, working hours and timezone.
6. Record each PR's first review request and first submitted review, excluding reviews by the PR author and by bots. Include PRs opened, reviewed or merged between polls.
7. If a GitHub request fails or is rate limited, log the error, keep the stored data and retry on the next poll.
8. Provide `npm run waiting`, which prints each waiting review's PR, reviewer and elapsed working hours.
9. Provide a Dockerfile, Kubernetes manifests and a README covering setup, configuration and deployment.

**Acceptance criteria:**

- [ ] `npm test` exits with code 0 and includes the time calculation cases below.
- [ ] A wait starting Monday 14:00 reaches 8 working hours on Tuesday at 13:00.
- [ ] A wait starting Friday 16:00 reaches 8 working hours on Monday at 15:00.
- [ ] A wait starting Saturday 12:00 reaches 8 working hours on Monday at 17:00.
- [ ] After a review is requested on a test PR, `npm run waiting` lists it within 2 polling intervals.
- [ ] After the reviewer submits a review, `npm run waiting` stops listing that reviewer for the PR within 2 polling intervals.
- [ ] A draft PR with a requested reviewer does not appear in `npm run waiting`.
- [ ] Starting without a timezone setting exits with a non-zero code and prints the setting's name.
- [ ] After applying the manifests to the cluster, `kubectl rollout status` reports success and the logs show a completed poll.

### Phase 2: Reviewer DM (requires Phase 1's stored waits and time calculation)

**Goal:** Send each reviewer one DM when their review has been waiting 8 working hours.

**Requirements:**

1. Connect to Slack with Bolt in Socket Mode.
2. After each poll, find open waits that have reached the threshold and have no sent DM.
3. Send the reviewer a DM with the PR title, link, repository, author and elapsed working hours.
4. Send DMs only during working hours, and confirm the wait is still open immediately before sending.
5. Record each DM in Postgres, with a unique constraint allowing one DM record per wait.
6. If Slack returns an error, log it and retry on the next poll without marking the DM as sent.
7. If a reviewer has no Slack mapping, log a warning with their GitHub login and continue with the other reviewers.

**Acceptance criteria:**

- [ ] A review waiting 7 hours 59 minutes of working time triggers 0 DMs; at 8 hours, the next poll sends exactly 1.
- [ ] The DM contains the PR title, a working link, the repository, the author and the elapsed working hours.
- [ ] Restarting the bot after a DM is recorded as sent produces 0 additional DMs for that wait.
- [ ] A PR with 2 overdue reviewers produces 2 DMs, one to each reviewer.
- [ ] A DM first detected as due at 18:03 on Tuesday is sent at or after 9:00 on Wednesday, within 1 polling interval.
- [ ] A review submitted before the threshold results in 0 DMs for that wait.
- [ ] When a simulated Slack call fails once, the DM is sent on the next poll and recorded once.
- [ ] An unmapped reviewer produces a warning containing their GitHub login, and mapped reviewers still get their DMs.

### Phase 3: Morning channel summary (requires Phase 1's stored waits and Phase 2's Slack connection)

**Goal:** Give the team one daily list of waiting PRs, and make the success metric measurable.

**Requirements:**

1. Post one summary to the configured channel at the configured time each weekday.
2. List every waiting PR once, with its title, link, author, pending reviewers and longest elapsed working hours.
3. Sort PRs by longest wait first, and mark those at or past the 8-hour threshold.
4. If no PRs are waiting, post a one-line message saying so (assumption).
5. Record each summary by date, so a restart does not post it again.
6. If the bot was down at the summary time, post when it recovers if it is before 12:00; otherwise skip that day (assumption).
7. If the list exceeds Slack's message limits, show the longest waits that fit and the number of PRs left out.
8. Provide `npm run metrics`, which prints the median first review wait and number of PRs measured for a given date range.

**Acceptance criteria:**

- [ ] With 3 waiting PRs, exactly 1 summary is posted between 9:30 and 9:35, listing all 3 with the longest wait first.
- [ ] A PR waiting on 2 reviewers appears once, with both reviewers named.
- [ ] PRs at or past 8 working hours carry a marker, and PRs below 8 do not.
- [ ] With 0 waiting PRs, exactly 1 one-line message is posted.
- [ ] On Saturday and Sunday, 0 summaries are posted.
- [ ] Restarting the bot at 9:40 after the summary was posted produces 0 additional summaries that day.
- [ ] With 100 waiting PRs, the summary posts without a Slack API error, and listed plus left-out PRs total 100.
- [ ] For a fixture with first review waits of 10, 20 and 40 hours, `npm run metrics` reports a median of 20 hours across 3 PRs.

## 7. Success Metrics

- The median wait for a first review is below 24 hours.
- That wait runs from a PR's first review request to its first submitted review, in clock hours with weekends removed. Nights count, so this differs from the working-hour clock used for DMs (assumption)
- The target is checked with `npm run metrics` over the first 4 full weeks after Phase 3 is deployed (assumption)

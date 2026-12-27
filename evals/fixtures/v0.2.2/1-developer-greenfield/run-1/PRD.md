# PR Review Reminder Bot PRD

> **For AI agents:** This document is your implementation instruction. Where it is unclear, do not guess — ask the user. When a decision changes during implementation, update this document so it remains the source of truth (living document). Items marked `(assumption)` were not confirmed by the user — verify them before relying on them.

## 1. Overview

GitHub PRs sit unreviewed because reviewers don't notice, or forget, that someone is waiting on them. This Slack bot detects PRs that have waited more than 8 working hours for review, DMs the reviewer, and posts a channel summary every morning. The goal is to shorten the wait: the median review wait should drop below 24 hours.

## 2. Target Users & JTBD

The only users are one team of 8 engineers sharing one Slack workspace.

- **Reviewer:** When a review request has been waiting on me for too long, I want a direct reminder with a link, so I can unblock my teammate.
- **PR author:** When my PR is waiting, I want the reviewer reminded automatically, so I don't have to chase them.
- **Team:** When we start the day, I want to see which PRs are waiting, so we can clear them.

## 3. Core Features (Scope)

1. **Waiting PR detection** — Finds review requests with no review after more than 8 working hours. Weekends do not count toward the wait.
2. **Reviewer DM** — Sends the reviewer a Slack DM about the waiting PR. Each review request produces one DM.
3. **Morning channel summary** — Posts a list of waiting PRs to the team channel every morning.

## 4. Non-Goals

- This version sends one DM per review request. Repeat pings and escalation are not implemented.
- This version has no snooze or "I'm on it" buttons.
- This version has no slash command for listing PRs.
- This version serves one team in one Slack workspace. Multi-team settings, multiple workspaces and public installation are not implemented.
- This version does not treat public holidays or personal time off as non-working time (assumption).
- This version only reads from GitHub. It does not comment on, label, assign or merge PRs (assumption).
- This version has no web dashboard or admin UI (assumption).

## 5. Technical Constraints & Prior Decisions

**Decided by the user**

- Language: TypeScript `[DO NOT CHANGE]`
- Slack framework: Slack Bolt `[DO NOT CHANGE]`
- Database: Postgres `[DO NOT CHANGE]`
- Deployment: the team's in-house Kubernetes `[DO NOT CHANGE]`
- Threshold: more than 8 working hours, with weekends excluded `[DO NOT CHANGE]`

**Defaults to verify**

- Working hours are 9:00–17:00, Monday to Friday, in one shared team timezone (assumption). The user has not decided this. Keep the hours and timezone in config, and require the timezone so that nobody relies on a silent default.
- The bot polls the GitHub API every 5 minutes instead of receiving webhooks, so the cluster needs no public endpoint (assumption).
- Bolt runs in Socket Mode, for the same reason (assumption).
- The cluster allows outbound HTTPS and WebSocket connections to GitHub and Slack (assumption).
- GitHub access uses a GitHub App with read-only pull request permission, so access is not tied to one person's account (assumption).
- The repositories to watch are an explicit list in config (assumption).
- A config map links each GitHub login to a Slack user ID. With 8 people, this is simpler than automatic matching (assumption).
- The bot runs as a single replica, which avoids the need for distributed scheduling (assumption).

**Definitions**

- **Review request:** one PR, one individual reviewer and the time that reviewer was requested. Requesting the same reviewer again starts a new review request with a new clock (assumption).
- **Reviewed:** the reviewer submitted a review of any type (approval, changes requested or comment) after the request (assumption).
- **Waiting PR:** an open, non-draft PR with at least one unreviewed request older than 8 working hours. Excluding drafts is a default (assumption).
- **Team review requests:** requests to a GitHub team, rather than a person, appear in the summary under the team name but trigger no DM (assumption).

**Data handled**

- PRs: repository, number, title, URL, author, draft state, open/closed state, first review request time, first submitted review time
- Review requests: PR, reviewer, requested time, reviewed time, removed time
- DM records: review request, status, attempt count, sent time
- Summary records: date, channel, posted time
- Store all timestamps in UTC. Do not store source code, diffs or review text.

## 6. Phased Requirements

### Phase 1: Detection and reviewer DMs

**Goal:** A reviewer gets one Slack DM when a review request has waited more than 8 working hours.

**Requirements:**

1. Read secrets and settings from environment variables or a mounted config file: GitHub and Slack credentials, `DATABASE_URL`, `TEAM_TIMEZONE`, working hours, repository list and GitHub-to-Slack user map.
2. Validate config at startup. If a required value is missing or invalid, exit with a non-zero code and name the value in the error, without printing secrets.
3. Create and update the Postgres schema through versioned migrations.
4. Poll each configured repository for open PRs and store PR and review request state. Follow API pagination to the end.
5. Take the requested time from GitHub's review request event, not from the time the bot first saw the PR.
6. When a PR is no longer open, fetch its final state once so that a review submitted just before closing is recorded.
7. Calculate working time as a pure function of start time, end time, working hours and timezone. Handle daylight saving changes.
8. Queue a DM when an unreviewed request on an open, non-draft PR exceeds 8 working hours.
9. Before sending, confirm with GitHub that the PR is still open and the review is still pending.
10. Include the PR title, link, repository, author and working hours waited in the DM.
11. Enforce one DM record per review request with a database unique constraint. Create the record before calling Slack.
12. If Slack returns an error, retry on later polls, up to 3 attempts in total, then log the failure (assumption).
13. If the process stops mid-send and the result is unknown, log it and do not resend, so that a reviewer never gets a duplicate (assumption).
14. Send DMs only during working hours (assumption).
15. If a reviewer has no Slack mapping, log a warning with their GitHub login and continue with the other requests.
16. If GitHub or Slack is unavailable or rate-limits the bot, log the error, respect `Retry-After`, and continue on the next poll without exiting.
17. Provide a Dockerfile and Kubernetes manifests with a single replica, health probes, and secrets supplied through a Kubernetes Secret.
18. Provide a README covering GitHub App setup, Slack app scopes, config values, local run and deployment.

**Acceptance criteria:**

The time-based criteria use working hours of 9:00–17:00.

- [ ] `npm run build` and `npm test` exit with code 0.
- [ ] Unit test: a request made Monday 10:00 has 480 working minutes at Tuesday 10:00.
- [ ] Unit test: a request made Friday 16:00 has 60 working minutes at Monday 09:00 and 480 at Monday 16:00.
- [ ] Unit test: a request made Saturday 12:00 has 0 working minutes at Monday 09:00.
- [ ] Integration test: a request at 480 working minutes produces 0 DMs, and at 481 minutes produces 1 DM.
- [ ] Integration test: 10 further polls and a process restart after a sent DM produce 0 additional DMs.
- [ ] Integration test: a reviewed request, a draft PR and a closed PR each produce 0 DMs.
- [ ] Integration test: requesting the same reviewer again after a review produces 1 new DM once the new request exceeds 480 working minutes.
- [ ] Integration test: with 1 unmapped and 1 mapped reviewer both past the threshold, the log contains 1 warning and the mapped reviewer gets 1 DM.
- [ ] Starting without `TEAM_TIMEZONE` exits with a non-zero code, and the error contains `TEAM_TIMEZONE`.
- [ ] After `kubectl apply`, the pod reports `Ready`, and a test request past the threshold produces a DM containing the PR link within 10 minutes during working hours.

### Phase 2: Morning channel summary (requires Phase 1's detection and stored review requests)

**Goal:** The team sees all waiting PRs in one channel post each morning.

**Requirements:**

1. Add the summary channel ID and post time to config, and validate both at startup.
2. Post the summary at 9:00 in the team timezone (assumption).
3. Post Monday to Friday only (assumption).
4. List every waiting PR with its title, link, author, pending reviewers and working hours waited, longest wait first.
5. Mention mapped reviewers by Slack user. Show the GitHub login for unmapped reviewers and the team name for team requests.
6. If no PRs are waiting, post a one-line message saying so, which shows that the bot is running (assumption).
7. Record each summary by date and channel with a unique constraint, so that a restart does not post it twice.
8. If the bot was down at the post time, post the summary when it recovers on the same day, during working hours only (assumption).
9. Split the list across thread replies if it exceeds Slack's message limits, so that no PR is dropped.
10. Provide `npm run metrics`, which prints the median review wait and the number of PRs measured over the last 30 days, using the definition in section 7 (assumption).

**Acceptance criteria:**

- [ ] `npm run build` and `npm test` exit with code 0, including all Phase 1 tests.
- [ ] Integration test: with 3 waiting PRs and 2 PRs under the threshold, the summary lists exactly the 3 waiting PRs, longest wait first.
- [ ] Integration test: restarting the bot after the summary is posted produces 0 additional posts that day.
- [ ] Integration test: with the clock set to Saturday and Sunday, 0 summaries are posted.
- [ ] Integration test: with 0 waiting PRs, exactly 1 message is posted, and it lists 0 PRs.
- [ ] Integration test: with 100 waiting PRs, all 100 PR links appear across the post and its thread.
- [ ] `npm run metrics` on a fixture with waits of 10, 20 and 40 hours prints a median of 20 hours and a count of 3.
- [ ] In the deployed bot, the summary appears in the configured channel within 5 minutes of the configured time.

## 7. Success Metrics

- The median review wait drops below 24 hours.
- Review wait is the elapsed time from a PR's first review request to its first submitted review, excluding Saturday and Sunday. It counts all 24 hours of each weekday, unlike the 8-working-hour DM threshold (assumption).
- The median is measured over a rolling 30 days and covers PRs that received a first review in that period (assumption).

# PR Review Reminder Bot PRD

> **For AI agents:** This document is your implementation instruction. Where it is unclear, do not guess — ask the user. When a decision changes during implementation, update this document so it remains the source of truth (living document). Items marked `(assumption)` were not confirmed by the user — verify them before relying on them.

## 1. Overview

Pull requests sit unreviewed because reviewers don't notice them, which holds up the author's work. This internal Slack bot finds GitHub PRs that have waited 8 working hours for review, DMs the reviewer, and posts a channel summary each weekday morning. The goal is a median wait for first review below 24 hours.

## 2. Target Users & JTBD

One team of 8 engineers sharing one Slack workspace.

- **Reviewer:** When a review request has slipped past me, I want a direct reminder with a link, so I can review it before it blocks a teammate.
- **Team:** When the day starts, I want to see every PR waiting for review in one place, so we can decide what to review first.

## 3. Core Features (Scope)

1. **Waiting PR detection** — The bot polls GitHub for open PRs with pending review requests and calculates how long each reviewer's request has waited. Only working hours count, so nights and weekends add nothing.
2. **Reviewer DM** — When a request reaches 8 working hours, the bot sends that reviewer one Slack DM with a link to the PR. DMs go out only during working hours.
3. **Morning channel summary** — At 09:00 on weekdays, the bot posts one message to the team channel listing the PRs waiting for review.

## 4. Non-Goals

- This version sends one DM per review request. Repeat pings and escalation are excluded.
- This version has no snooze button or other interactive message controls.
- This version has no slash command or other on-demand PR list.
- This version supports one team in one Slack workspace. Other teams, multiple workspaces and app distribution are excluded.
- This version treats public holidays and personal time off as normal working days. (assumption)
- This version has no web dashboard or settings screen; settings live in configuration. (assumption)
- This version only reads from GitHub. It does not comment on PRs, assign reviewers or change PR state. (assumption)

## 5. Technical Constraints & Prior Decisions

**Decided**

- Language and Slack framework: TypeScript with Slack Bolt.
- Database: Postgres, the company standard. `[DO NOT CHANGE]`
- Deployment: the company's in-house Kubernetes. `[DO NOT CHANGE]`
- Connectivity: poll the GitHub API and connect to Slack through Socket Mode, so the bot needs no public URL.
- User mapping: a config file maps GitHub usernames to Slack user IDs, which is enough for 8 people.
- Threshold: 8 working hours, excluding weekends.

**Defaults to verify**

- Working hours are 09:00–18:00, Monday to Friday, in one team timezone. The user has not decided these hours, so they must be configurable. (assumption)
- The team timezone is a required IANA name in configuration (for example `Europe/Berlin`), because the user has not named one. (assumption)
- The bot watches an explicit list of repositories in configuration, so unrelated repositories cause no noise. (assumption)
- GitHub access uses a read-only token, and the API base URL is configurable in case the team uses GitHub Enterprise Server. (assumption)
- The bot polls every 10 minutes, which is frequent enough for an 8-hour threshold. (assumption)
- The bot runs as a single replica, which suits this load and avoids duplicate sends. (assumption)

**Data handled**

- PRs: repository, number, title, URL, author, draft state, open/closed state.
- Review requests: PR, reviewer, time requested, time ended, time the DM was sent.
- First reviews: PR and time of the first submitted review.
- Summary posts: local date and time posted.
- Secrets (GitHub token, Slack tokens, database URL) come from environment variables and are never written to the database or logs.

## 6. Phased Requirements

### Phase 1: Detection and reviewer DMs

**Goal:** A reviewer gets one Slack DM when their review request has waited 8 working hours.

**Requirements:**

1. Load the settings from section 5 at startup. If a required setting is missing or invalid, exit with a non-zero code and name the setting.
2. Create and update the Postgres schema through versioned migrations.
3. On each poll, fetch the open PRs and their pending review requests from every configured repository, following API pagination.
4. Start a reviewer's wait at the time their review was requested, or when the PR left draft if that is later. (assumption)
5. End the wait when the reviewer submits any review, the request is removed, the PR returns to draft, or the PR is closed or merged. (assumption)
6. Treat a new review request after a submitted review as a separate request with its own wait and DM. (assumption)
7. Calculate the wait by counting only time inside the configured working hours, in the team timezone, including across daylight saving changes.
8. When a pending request reaches 8 working hours, DM the mapped Slack user. Include the repository, PR number, title, author, link and hours waited. (assumption)
9. If a DM becomes due but the current time is outside working hours, send it at the start of the next working period, provided the request is still pending.
10. Record each sent DM in Postgres so that a restart does not send it again.
11. If Slack rejects or fails a send, log the error and retry on the next poll during working hours.
12. If a reviewer has no Slack mapping, log a warning with their GitHub username and continue processing the others.
13. Do not DM for review requests addressed to a GitHub team rather than a person. (assumption)
14. If a GitHub request fails or is rate limited, log it, keep the stored state unchanged and try again on the next poll.
15. Store the time of each PR's first submitted review by someone other than its author, for the success metric.
16. Provide a Dockerfile, Kubernetes manifests, and an HTTP `/healthz` endpoint for the liveness probe. (assumption)
17. Make the clock, GitHub client and Slack client replaceable in tests.

**Acceptance criteria** (times use the default working hours):

- [ ] `npm test` and `npm run build` exit with code 0.
- [ ] A request made Tuesday 09:00 triggers no DM at 16:59 and exactly 1 DM on the first poll at or after 17:00.
- [ ] A request made Friday 16:00 triggers no DM before Monday 15:00, and exactly 1 DM on the first poll at or after it.
- [ ] A request that becomes due at 17:58 but is first detected at 18:02 triggers 0 DMs that evening and 1 DM at the start of the next working day.
- [ ] After a DM is recorded, restarting the bot and polling 3 more times sends 0 further DMs for that request.
- [ ] A request whose review is submitted after 7 working hours triggers 0 DMs.
- [ ] If the first Slack send fails, the next poll during working hours sends the DM and records it once.
- [ ] With one unmapped and one mapped reviewer both overdue, the log contains 1 warning naming the unmapped user, and the mapped reviewer receives 1 DM.
- [ ] Starting without the timezone setting exits with a non-zero code and prints the setting's name.
- [ ] In the Kubernetes cluster, `GET /healthz` returns HTTP 200, and an overdue test PR produces a DM in the real Slack workspace.

### Phase 2: Morning channel summary (requires Phase 1's detection and stored review requests)

**Goal:** The team channel gets one summary of waiting PRs every weekday morning.

**Requirements:**

1. Add the target Slack channel ID as a required setting.
2. Post the summary at 09:00 in the team timezone, Monday to Friday.
3. List every open, non-draft PR with at least one pending review request, not only the overdue ones. (assumption)
4. Show each PR's title, link, author, pending reviewers and longest wait in working hours. (assumption)
5. Sort by longest wait first, and mark PRs at or above 8 working hours as overdue. (assumption)
6. Show reviewers without a Slack mapping by GitHub username, and team requests by team name. (assumption)
7. If nothing is waiting, post a single line saying so, which also shows the bot is running. (assumption)
8. Record each post in Postgres so that each date has at most one summary.
9. If the bot was down or Slack failed at 09:00, post the summary once it recovers during that day's working hours; otherwise skip that day. (assumption)
10. Provide the command `npm run metrics`, which prints the success metric defined in section 7. (assumption)

**Acceptance criteria:**

- [ ] `npm test` exits with code 0 with the Phase 2 tests included.
- [ ] With waiting PRs at 2, 9 and 5 working hours, the summary lists 3 PRs in the order 9, 5, 2 and marks only the first as overdue.
- [ ] With the clock advanced from Friday 00:00 to the following Monday 23:59, exactly 2 summaries are posted: Friday 09:00 and Monday 09:00.
- [ ] Restarting the bot at 09:05 after a successful post sends 0 further summaries that day.
- [ ] Starting the bot at 10:30 with no summary recorded for that weekday posts exactly 1 summary.
- [ ] With 0 waiting PRs, exactly 1 message is posted, stating that no PRs are waiting.
- [ ] With seeded first-review waits of 10, 20 and 40 hours, `npm run metrics` prints a median of 20 hours.

## 7. Success Metrics

- The median wait for a first review is below 24 hours. The wait is elapsed time from the first review request to the first submitted review, excluding weekends but including weekday nights.
- The median covers PRs first reviewed in the last 30 days. (assumption)

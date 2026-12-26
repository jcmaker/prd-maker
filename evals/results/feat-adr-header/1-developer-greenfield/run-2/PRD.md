# PR Review Reminder Bot PRD

> **For AI agents:** This document is your implementation instruction. Where it is unclear, do not guess — ask the user. When a decision changes during implementation, update this document so it remains the source of truth (living document). Items marked `(assumption)` were not confirmed by the user — verify them before relying on them.
>
> **Decision records (ADRs):** From the first implementation step on, record each significant decision yourself; never ask the user to. Write one short numbered markdown file per decision in `docs/adr/` (or the project's existing ADR folder): context, decision, alternatives considered, consequences. A decision is significant if it confirms or overturns an `(assumption)` item, fills a gap here that would be costly to reverse (stack, data model, auth, hosting, external services), or departs from this document. Smaller choices get no ADR. If a decision changes this document, update it and link the ADR from the changed line.

## 1. Overview

GitHub pull requests sit waiting because reviewers don't notice, or forget, that a review is pending. This Slack bot sends a DM to each reviewer whose review has been pending for 8 working hours, and posts a summary of waiting PRs in the team channel every morning. The goal is faster first reviews: the median review wait should drop below 24 hours.

## 2. Target Users & JTBD

The users are one team of 8 engineers sharing one Slack workspace and one GitHub organization.

- **Reviewer:** When a review I owe has been waiting for a working day, I want a private reminder with a link, so I can review it before it blocks a teammate.
- **PR author:** When my PR is waiting, I want the bot to remind the reviewer, so I don't have to chase them.
- **Team:** When the day starts, I want one list of waiting PRs, so we can see what needs attention.

## 3. Core Features (Scope)

1. **Overdue review DM** — The bot sends a Slack DM to each requested reviewer who has not submitted a review after 8 working hours. Only that reviewer sees the DM. It contains the PR title, repository, author, waiting time and a link.
2. **Working-time clock** — Waiting time counts working hours only, so weekends never count toward the threshold. A PR sent for review on Friday afternoon does not trigger a DM on Saturday.
3. **Repeat reminders** — The DM repeats after every further 8 working hours until the reviewer submits a review. A setting turns repeats off (assumption)
4. **Morning channel summary** — Every weekday morning, the bot posts one message in the team channel listing the PRs waiting for review. This is built after the DM alerts.

## 4. Non-Goals

- This version does not include a snooze button on reminders (assumption)
- This version does not include a slash command that lists a user's pending PRs (assumption)
- This version supports one team in one Slack workspace; multi-workspace installation and OAuth install flows are not implemented.
- This version does not treat public holidays or personal time off as non-working time (assumption)
- This version does not send DMs for reviews requested from a GitHub team instead of an individual; those PRs appear only in the morning summary (assumption)
- This version does not escalate overdue reviews to a channel or a manager (assumption)
- This version does not assign reviewers, or approve, comment on or merge PRs; its GitHub access is read-only (assumption)
- This version does not include a web dashboard or admin UI (assumption)

## 5. Technical Constraints & Prior Decisions

- **Language and framework:** TypeScript with Slack Bolt, as chosen by the user.
- **Database:** PostgreSQL. It is the company standard. `[DO NOT CHANGE]`
- **Deployment:** the company's in-house Kubernetes cluster. `[DO NOT CHANGE]`
- **GitHub data source:** poll the GitHub API every 5 minutes, because it is undecided whether GitHub can reach the cluster with webhooks. Polling works either way (assumption)
- **Slack connection:** Bolt in Socket Mode, so no inbound endpoint is needed (assumption)
- **GitHub authentication:** a GitHub App installed on the organization with read-only pull request access, so the bot does not depend on one person's account (assumption)
- **Working hours:** Monday to Friday, 09:00–18:00, in one timezone shared by the team, with no lunch deduction. The timezone has no default and must be configured (assumption)
- **Replicas:** one running replica, which is enough for 8 users and avoids duplicate scheduling (assumption)
- **Configuration:** repositories, the GitHub-to-Slack user mapping, timezone, working hours, threshold, repeat setting, summary channel and summary time live in a Kubernetes ConfigMap (assumption)
- **Secrets:** Slack tokens, GitHub credentials and the database URL are read from Kubernetes Secrets and never written to logs or the repository (assumption)
- **Data stored:**
  - Pull request: repository, number, title, URL, author, draft and open/closed state.
  - Review request: PR, reviewer, time requested, time reviewed or removed.
  - First review: PR, reviewer, time submitted.
  - Notification: type (DM or summary), target, threshold number or summary date, time sent, status.

**Definitions**

- **Pending review:** an individual reviewer is currently requested on an open, non-draft PR and has not submitted a review since that request. Any submitted review (approve, request changes or comment) ends it (assumption)
- **Wait start:** the time the review was requested from that reviewer, or the time the PR left draft if later. Requesting a review again starts a new wait (assumption)

## 6. Phased Requirements

### Phase 1: Overdue review DMs

**Goal:** Every reviewer with a review pending for 8 working hours receives a DM, running in the in-house cluster.

**Requirements:**

1. Load configuration at startup and exit with an error naming the setting if a required one is missing or invalid.
2. Apply versioned database migrations before the bot starts polling.
3. Poll every configured repository for open PRs and their requested reviewers every 5 minutes (assumption)
4. Read the wait start from GitHub's event timestamps, not from when the bot first saw the PR.
5. Store the PR, review request and first review data listed in Section 5.
6. Calculate waiting time from working hours only, as defined in Section 5.
7. Send a DM to the reviewer when a pending review reaches 8 working hours.
8. Include the PR title, repository, author, working hours waited and PR link in the DM.
9. Send a further DM after every additional 8 working hours while the review is still pending, unless repeats are turned off (assumption)
10. Send DMs only during working hours. A DM that falls due outside them is sent when the next working period opens (assumption)
11. After downtime, send at most one DM per pending review, even if several thresholds passed (assumption)
12. Check with GitHub that the review is still pending immediately before sending a DM.
13. Record each notification under a unique key of review request and threshold number, so restarts do not send duplicates.
14. If a reviewer has no Slack mapping, log a warning with their GitHub username and continue with the others.
15. Retry failed or rate-limited GitHub and Slack calls, honoring the `Retry-After` header when present.
16. Provide a `npm run dry-run` command that prints the DMs that are due without sending or recording them (assumption)
17. Provide a Dockerfile, Kubernetes manifests and an HTTP health endpoint at `/healthz` for cluster probes (assumption)
18. Provide a README covering Slack app setup, GitHub App setup, configuration and deployment.

**Acceptance criteria:**

- [ ] `npm test` exits with code 0, using a controllable clock and mocked GitHub and Slack APIs.
- [ ] A review requested Tuesday 09:00 triggers no DM at 16:59 and exactly 1 DM by 17:10.
- [ ] A review requested Friday 17:00 triggers no DM on Saturday or Sunday, and its first DM between Monday 16:00 and 16:10.
- [ ] With repeats on, that Friday 17:00 request triggers its second DM between Tuesday 15:00 and 15:10; with repeats off, it triggers no second DM.
- [ ] A review requested Tuesday 10:00 and still pending triggers its first DM by Wednesday 09:10, and none between Tuesday 18:00 and Wednesday 09:00.
- [ ] A reviewer who submits a review before the threshold receives 0 DMs for that request.
- [ ] A PR with 2 pending reviewers at the threshold produces 2 DMs, one to each reviewer.
- [ ] Draft and closed PRs produce 0 DMs.
- [ ] Restarting the bot after a DM is sent produces 0 additional DMs for the same threshold.
- [ ] Each DM contains the title, repository, author, hours waited and a link to the PR.
- [ ] An unmapped reviewer produces 1 warning log containing their GitHub username, and mapped reviewers on the same PR still receive their DMs.
- [ ] Starting without a timezone exits with a non-zero code and an error naming the setting.
- [ ] `npm run dry-run` prints due DMs while sending 0 Slack messages and writing 0 notification rows.
- [ ] In the cluster, the pod reaches `Ready` and `/healthz` returns HTTP 200.

### Phase 2: Morning channel summary (requires Phase 1's polling, stored PR data and notification records)

**Goal:** The team sees all PRs waiting for review in one channel message each weekday morning.

**Requirements:**

1. Post one summary to the configured team channel at 09:30, Monday to Friday, in the configured timezone (assumption)
2. List every open, non-draft PR with at least one pending individual or team review request (assumption)
3. Show the PR title, link, author, pending reviewers and working hours waited for each PR.
4. Sort PRs by waiting time, longest first (assumption)
5. Mark PRs that have reached the 8-working-hour threshold as overdue (assumption)
6. Show reviewer names as plain text, so the summary does not notify people who already receive DMs (assumption)
7. Post a one-line "No PRs waiting for review" message when the list is empty (assumption)
8. If the bot was down at 09:30, post the summary on recovery before 12:00, otherwise skip that day (assumption)
9. Record each summary by date, so restarts do not post duplicates.
10. Split the list across a message and its thread replies when it exceeds Slack's message size limits.
11. Provide a `npm run report:median-wait` command that prints the median first-review wait and the number of PRs for a given date range (assumption)

**Acceptance criteria:**

- [ ] `npm test` exits with code 0 with all Phase 1 tests still included.
- [ ] On a weekday, exactly 1 summary is posted between 09:30 and 09:35.
- [ ] On Saturday and Sunday, 0 summaries are posted.
- [ ] With 3 waiting PRs, the summary lists all 3, longest wait first, each with its title, link, author, reviewers and hours waited.
- [ ] A PR waiting 8 or more working hours is marked overdue, and one waiting 7 is not.
- [ ] A PR requested only from a GitHub team appears in the summary and produces 0 DMs.
- [ ] With 0 waiting PRs, the one-line empty message is posted.
- [ ] Restarting the bot at 09:40 after the summary was posted produces 0 additional summaries.
- [ ] When the bot recovers at 10:00 after missing 09:30, it posts 1 summary; when it recovers at 13:00, it posts 0.
- [ ] A summary listing 100 waiting PRs is delivered in full with 0 Slack API errors.
- [ ] For fixture PRs with waits of 10, 20 and 40 hours, `npm run report:median-wait` prints a median of 20 hours and a count of 3.

## 7. Success Metrics

- **Primary:** the median first-review wait is below 24 hours.
- **How the wait is measured:** clock hours, day and night, from the PR's first review request (or leaving draft, if later) to the first review by a person other than the author. Saturdays and Sundays are excluded. Friday 17:00 to Monday 10:00 therefore counts as 17 hours (assumption)
- **Evaluation period:** the first 4 weeks after Phase 1 is deployed, computed from stored data with `npm run report:median-wait` (assumption)

# PR Review Reminder Bot PRD

> **For AI agents:** This document is your implementation instruction. Where it is unclear, do not guess — ask the user. When a decision changes during implementation, update this document so it remains the source of truth (living document). Items marked `(assumption)` were not confirmed by the user — verify them before relying on them.
>
> **Decision records (ADRs):** From the first implementation step on, record each significant decision yourself; never ask the user to. Write one short numbered markdown file per decision in `docs/adr/` (or the project's existing ADR folder): context, decision, alternatives considered, consequences. A decision is significant if it confirms or overturns an `(assumption)` item, fills a gap here that would be costly to reverse (stack, data model, auth, hosting, external services), or departs from this document. Smaller choices get no ADR. If a decision changes this document, update it and link the ADR from the changed line.

## 1. Overview

GitHub PRs stall because reviewers don't notice, or forget, that a review is waiting on them. This Slack bot sends a DM to each reviewer whose review has been pending for 8 working hours, and posts a channel summary every morning. The goal is to bring the median review wait below 24 hours.

## 2. Target Users & JTBD

One team of 8 engineers, who both write and review PRs.

- **Reviewer:** when a review has been waiting on me too long, I want a direct reminder, so that I don't hold up a teammate.
- **Team:** when the day starts, I want to see which PRs are waiting, so that we can unblock them.

## 3. Core Features (Scope)

1. **Overdue review DM** — When a requested review has been pending for 8 working hours, the bot sends that reviewer one Slack DM linking to the PR. Weekends do not count toward the waiting time.
2. **Morning channel summary** — Every morning the bot posts a summary of PRs to the team's Slack channel. What it lists is still undecided; section 5 gives the default.

## 4. Non-Goals

- This version sends one DM per review request and does not repeat reminders.
- This version does not include a snooze button.
- This version does not include a slash command for listing pending reviews.
- This version supports one team in one Slack workspace; multi-team and multi-workspace support are not implemented. (assumption)
- This version does not include a web dashboard or settings UI; configuration is done through files and environment variables. (assumption)
- This version does not track review requests made to a GitHub team, only those made to individuals. (assumption)
- This version does not account for public holidays or personal time off. (assumption)

## 5. Technical Constraints & Prior Decisions

**Confirmed**

- TypeScript, Slack Bolt and Postgres. `[DO NOT CHANGE]`
- Deployed to the team's in-house Kubernetes. `[DO NOT CHANGE]`
- The overdue threshold is 8 working hours, and weekends do not count. `[DO NOT CHANGE]`
- Overdue pings go to the reviewer by DM, not to the channel. `[DO NOT CHANGE]`

**Undecided by the user: confirm before relying on the default**

- Working hours are Monday to Friday, 09:00-17:00, in one shared team time zone. (assumption)
- The time zone is unknown, so `TEAM_TIMEZONE` is a required setting with no default. Ask the user for the value. (assumption)
- No pings are sent on weekends. A DM delayed into a weekend, for example by an outage, is sent when working hours start on Monday. (assumption)
- The summary lists every open PR awaiting review, longest wait first, and marks those at or over 8 working hours, so the team can act before a PR becomes overdue. (assumption)
- The summary is posted at 09:00 team time, Monday to Friday. (assumption)
- The bot polls the GitHub API every 5 minutes, because it is not known whether GitHub can reach the cluster with webhooks. Polling needs only outbound access. (assumption)

**Defaults chosen for this PRD**

- A wait starts when the reviewer is requested, or when a draft PR is marked ready if that is later. It ends when that reviewer submits any review, the request is removed, or the PR closes. A re-request starts a new wait. (assumption)
- The bot only sends Slack messages, so it needs no public Slack endpoint. If inbound Slack events are added later, use Socket Mode. (assumption)
- The bot runs as a single replica, which avoids duplicate polling and is enough for 8 users. (assumption)
- GitHub access uses a read-only credential limited to a configured list of repositories. (assumption)
- A configuration file maps GitHub usernames to Slack user IDs, which is simple to maintain for 8 people. (assumption)

**Data handled**

- Review request: repository, PR number, title, URL, author, reviewer, wait start time, wait end time, end reason (reviewed, removed, closed).
- DM record: review request, status, time sent.
- Summary record: date, time posted.
- Tokens come from Kubernetes Secrets and are never written to the database, logs or repository.

## 6. Phased Requirements

### Phase 1: Overdue review DM

**Goal:** Each reviewer gets one DM when a review has been waiting on them for 8 working hours.

**Requirements:**

1. Read the Slack and GitHub credentials, database URL, repository list, user mapping, `TEAM_TIMEZONE` and working hours from configuration. If a required value is missing, exit with an error naming it.
2. Create and update the Postgres schema through versioned migrations.
3. Poll the configured repositories for open, non-draft PRs with pending individual reviewers.
4. Take wait start times and review times from GitHub's timestamps, not from the time of polling.
5. Store each wait, and record its end time and end reason once it ends.
6. Calculate working time from the configured hours and time zone, excluding Saturday and Sunday and handling daylight saving changes.
7. When a pending wait reaches 8 working hours, DM the reviewer the PR title, repository, author, link and working hours waited.
8. Send at most one DM per wait, including after a restart. The one accepted exception is a crash between Slack accepting a message and the bot recording it. (assumption)
9. If GitHub or Slack returns an error or rate limit, log it and retry on a later poll without stopping the process.
10. If a reviewer has no Slack mapping, log a warning with their GitHub username and continue with the others.
11. Provide a Dockerfile, Kubernetes manifests, and a README covering setup, required Slack and GitHub permissions, and local running.

**Acceptance criteria:**

- [ ] `npm test` exits with code 0. Time-based tests use a controllable clock and the default working hours.
- [ ] A review requested Monday 10:00 triggers no DM at Tuesday 09:59, and one DM on the first poll at or after Tuesday 10:00.
- [ ] A review requested Friday 15:00 becomes overdue Monday 15:00.
- [ ] A review requested Saturday 12:00 becomes overdue Monday 17:00.
- [ ] A DM that fails on Friday and can next be sent on Saturday is sent on Monday at or after 09:00.
- [ ] With 2 pending reviewers on an overdue PR, each gets exactly 1 DM. If 1 has already reviewed, only the other gets a DM.
- [ ] After a DM is recorded as sent, restarting the bot and running 3 more polls sends 0 further DMs for that wait.
- [ ] Re-requesting a review after it was submitted starts a new wait at 0 working hours.
- [ ] A draft PR triggers 0 DMs.
- [ ] After a simulated GitHub 500 response, the process is still running and the next poll succeeds.
- [ ] Starting without `TEAM_TIMEZONE` exits with a non-zero code and an error containing `TEAM_TIMEZONE`.
- [ ] `kubectl rollout status` reports success after the manifests are applied to the target cluster.

### Phase 2: Morning channel summary (requires Phase 1's stored waits and working-time calculation)

**Goal:** The team sees the PRs awaiting review in its Slack channel every working morning.

**Requirements:**

1. Read the summary channel ID and posting time from configuration.
2. Refresh PR data from GitHub before building the summary. If the refresh fails, use the stored data and show when it was last updated. (assumption)
3. Post the summary at the configured time on working days.
4. List each PR once, with its title, link, author, pending reviewers and longest current wait in working hours.
5. Sort by longest wait first and mark PRs at or over 8 working hours. (assumption)
6. Show reviewers by name without @mentioning them, so that overdue pings stay in DMs. (assumption)
7. If no PRs are waiting, post a one-line message saying so. (assumption)
8. Post at most one summary per day, including after a restart. If the bot was down at the posting time, post on recovery the same day. (assumption)
9. Provide `npm run report:median -- --days 30`, which prints the median review wait and the number of reviews counted, using the definition in section 7. (assumption)

**Acceptance criteria:**

- [ ] With waits of 2, 9 and 5 working hours on 3 PRs, the summary lists them in the order 9, 5, 2 and marks only the 9-hour PR.
- [ ] A PR with 2 pending reviewers appears once and names both.
- [ ] With the default settings, 1 summary is posted on Monday at 09:00 and 0 on Saturday and Sunday.
- [ ] Restarting the bot at 09:10 after a summary was posted at 09:00 posts 0 further summaries that day.
- [ ] With 0 PRs waiting, the bot posts exactly 1 message saying that none are waiting.
- [ ] The summary text contains 0 Slack user mentions (`<@`).
- [ ] With completed waits of 10, 20 and 40 hours in the test database, `npm run report:median -- --days 30` prints a median of 20 hours and a count of 3.
- [ ] `npm test` exits with code 0, including all Phase 1 tests.

## 7. Success Metrics

- One month after launch, the median review wait is below 24 hours.
- The wait is measured from the wait start to the reviewer's submitted review, in elapsed hours including nights but excluding Saturday and Sunday in the team time zone. (assumption)
- Only waits that ended in a review during the previous 30 days are counted. (assumption)

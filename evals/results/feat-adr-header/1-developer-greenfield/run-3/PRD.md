# PR Review Reminder Bot PRD

> **For AI agents:** This document is your implementation instruction. Where it is unclear, do not guess — ask the user. When a decision changes during implementation, update this document so it remains the source of truth (living document). Items marked `(assumption)` were not confirmed by the user — verify them before relying on them.
>
> **Decision records (ADRs):** From the first implementation step on, record each significant decision yourself; never ask the user to. Write one short numbered markdown file per decision in `docs/adr/` (or the project's existing ADR folder): context, decision, alternatives considered, consequences. A decision is significant if it confirms or overturns an `(assumption)` item, fills a gap here that would be costly to reverse (stack, data model, auth, hosting, external services), or departs from this document. Smaller choices get no ADR. If a decision changes this document, update it and link the ADR from the changed line.

## 1. Overview

GitHub PRs sit unreviewed because nothing tells a reviewer that someone has been waiting on them. This Slack bot sends the reviewer a DM once a PR has waited 8 working hours, and posts a summary of waiting PRs to the team channel every morning. The goal is to bring the median review wait below 24 hours.

## 2. Target Users & JTBD

One team of 8 engineers sharing one Slack workspace.

- **Reviewer:** when a PR has been waiting on me for a full workday, I want a direct reminder, so I can review it before it blocks a teammate.
- **PR author:** when my PR is waiting, I want the reviewer reminded automatically, so I don't have to chase them.
- **Team:** at the start of the day, we want one list of waiting PRs, so we can decide what to review first.

## 3. Core Features (Scope)

Priority order: reviewer DM first, then the digest (assumption).

1. **Overdue review DM** — When a requested reviewer has not reviewed a PR after 8 working hours, the bot sends them a Slack DM about it. Each review request produces one DM; after that, only the digest shows the PR (assumption).
2. **Working-time clock** — Waiting time counts only during working hours, 09:00–17:00 Monday to Friday by default, in one team-wide timezone. Weekends never count. Hours are configurable and the timezone is a required setting.
3. **Morning digest** — Every morning, the bot posts a summary of PRs waiting for review to one team channel.

## 4. Non-Goals

- This version does not include a web dashboard.
- This version serves one team only; it does not support multiple teams.
- This version works with GitHub only; it does not support GitLab.
- This version does not provide snooze or mute controls (assumption).
- This version does not escalate ignored reminders to a channel or another person (assumption).
- This version does not account for public holidays or personal time off; they count as ordinary weekdays (assumption).
- This version does not approve, comment on or reassign PRs from Slack (assumption).
- This version does not assign reviewers; it only reminds reviewers already requested on GitHub (assumption).

## 5. Technical Constraints & Prior Decisions

**Decided by the user**

- Language: TypeScript.
- Slack framework: Slack Bolt.
- Database: Postgres, the company standard. `[DO NOT CHANGE]`
- Hosting: the company's in-house Kubernetes.
- Working hours: 09:00–17:00 Monday to Friday by default, configurable without code changes. The timezone has no default, and the bot must refuse to start without it.

**Derived defaults**

- Slack connection: Socket Mode, because it needs no public inbound URL on the in-house cluster (assumption).
- GitHub data: poll the GitHub API every 5 minutes instead of receiving webhooks, for the same reason (assumption).
- GitHub access: repositories are on github.com, listed in configuration, and read with a read-only token (assumption).
- Process model: one replica, because a single scheduler avoids duplicate messages and the load is one team (assumption).
- Identity mapping: a GitHub login to Slack user ID map in configuration, because 8 people do not justify a sign-up flow (assumption).
- Secrets come from Kubernetes Secrets and other settings from a ConfigMap (assumption).

**Definitions**

- **Review request:** one reviewer being asked to review one PR. Re-requesting a review after it was submitted creates a new review request (assumption).
- **Clock start:** when the review was requested on GitHub, or when the PR left draft if that is later (assumption).
- **Clock stop:** when that reviewer submits any review: approve, request changes or comment (assumption).
- **Cancelled:** the request is removed, or the PR is closed, merged or returned to draft before a review. Cancelled requests trigger no DM and are left out of the success metric (assumption).
- **Review wait:** clock hours from clock start to clock stop, including nights and excluding Saturday and Sunday in the team timezone (assumption). This is used only for the success metric; the DM threshold uses working hours.

**Data handled**

- Review requests: repository, PR number, title, URL, author, reviewer, clock start, clock stop, status (waiting, reviewed or cancelled).
- Sent messages: which review requests have had a DM, and which dates have had a digest.
- The bot stores no source code, diffs or review text (assumption).

## 6. Phased Requirements

### Phase 1: Overdue review DMs

**Goal:** A reviewer receives a DM when a PR has waited on them for 8 working hours, with the bot running on Kubernetes.

**Requirements:**

1. Load the repositories, timezone, working hours, DM threshold (default 8 working hours) and identity map from configuration.
2. Exit with a non-zero code and an error naming the setting when the timezone is missing or is not a valid IANA name.
3. Every 5 minutes, fetch open PRs in the configured repositories and update stored review requests using the definitions in section 5.
4. Take clock-start times from GitHub's own event times, so requests made before the first launch or during downtime are measured correctly.
5. Calculate working hours in the team timezone, including across daylight saving changes.
6. When a waiting request reaches the threshold, DM the reviewer with the PR title, link, repository, author and working hours waited.
7. Send DMs only during working hours. A DM that becomes due at or after closing time goes out when the next working day opens (assumption).
8. Send one DM per review request, and store that it was sent so restarts do not repeat it.
9. If a GitHub or Slack call fails, log the error and retry on the next cycle without exiting.
10. If a reviewer is missing from the identity map, log a warning with their GitHub login and continue with other reviewers.
11. If a GitHub team is requested instead of a person, send no DM for that request (assumption).
12. Provide database migrations, a Dockerfile, Kubernetes manifests and a README covering Slack app scopes, GitHub token permissions and every setting.

**Acceptance criteria:**

- [ ] With default hours, an automated test shows a request made Monday 14:00 becomes due Tuesday 14:00.
- [ ] With default hours, an automated test shows a request made Friday 15:00 becomes due Monday 15:00.
- [ ] An automated test shows a request made Saturday 12:00 reaches 8 working hours at Monday 17:00 and its DM is sent at Tuesday 09:00 or within 10 minutes after.
- [ ] An automated test shows the due time is correct when a daylight saving change falls between request and due time.
- [ ] A request that becomes due during working hours produces a DM within 10 minutes.
- [ ] The DM contains the PR title, link, repository, author and working hours waited.
- [ ] After three more polling cycles and one restart, the same request has still produced exactly 1 DM.
- [ ] A request that is reviewed, removed, or whose PR is closed, merged or in draft before the threshold produces 0 DMs.
- [ ] Starting without a timezone exits non-zero and prints the name of the missing setting.
- [ ] With the Slack API returning errors for one cycle, the process stays up and sends the DM on a later successful cycle.
- [ ] After the manifests are applied to the cluster, `kubectl rollout status` succeeds for the bot's deployment.

### Phase 2: Morning digest (requires Phase 1's stored review requests, working-time clock and scheduler)

**Goal:** The team channel receives a summary of waiting PRs every morning, and the team can check the success metric.

**Requirements:**

1. Load the digest channel and post time from configuration. The default time is 09:00 in the team timezone (assumption).
2. Post the digest Monday to Friday only (assumption).
3. List every open, non-draft PR with at least one waiting review request, including those under 8 working hours (assumption).
4. For each PR, show the title, link, author, waiting reviewers and the longest working-hours wait, sorted longest first.
5. Show reviewers as plain names, without @mentions, because overdue reviewers already get a DM (assumption).
6. When nothing is waiting, post one line saying so (assumption).
7. Post at most one digest per date. If the bot was down at the post time, post on recovery if it is still within that day's working hours (assumption).
8. Provide a command that prints the median review wait, the number of reviewed requests and the number still waiting, for requests made in the last 28 days (assumption).

**Acceptance criteria:**

- [ ] On a weekday, the digest appears in the configured channel within 10 minutes of the configured time.
- [ ] An automated test shows 0 digests are posted on Saturday and Sunday.
- [ ] With three waiting PRs of different ages, the digest lists all three, longest wait first, each with title, link, author, reviewers and wait.
- [ ] Draft, closed, merged and fully reviewed PRs do not appear in the digest.
- [ ] With no waiting PRs, the bot posts exactly one message saying nothing is waiting.
- [ ] Restarting the bot after the digest is posted produces 0 additional digests that day.
- [ ] An automated test shows a review wait from Friday 12:00 to Monday 12:00 is calculated as 24 hours.
- [ ] With seeded review waits of 10, 20 and 40 hours, the metric command prints a median of 20 hours, 3 reviewed and 0 waiting.

## 7. Success Metrics

- The median review wait, as defined in section 5, drops below 24 hours.
- The median is measured over review requests made in a rolling 28-day window, using the Phase 2 command (assumption).

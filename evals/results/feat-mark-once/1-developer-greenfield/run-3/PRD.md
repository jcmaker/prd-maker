# PR Review Reminder Bot PRD

> **For AI agents:** This document is your implementation instruction. Where it is unclear, do not guess — ask the user. When a decision changes during implementation, update this document so it remains the source of truth (living document). Items marked `(assumption)` were not confirmed by the user — verify them before relying on them.
>
> **Decision records (ADRs):** From the first implementation step on, record each significant decision yourself; never ask the user to. Write one short numbered markdown file per decision in `docs/adr/` (or the project's existing ADR folder): context, decision, alternatives considered, consequences. A decision is significant if it overturns an `(assumption)` item, fills a gap here that would be costly to reverse (stack, data model, auth, hosting, external services), or departs from this document. Smaller choices get no ADR. An `(assumption)` confirmed as written gets none either; just remove its mark. If a decision changes this document, update it and link the ADR from the changed line.

## 1. Overview

Pull requests stall when a requested reviewer doesn't notice or forgets them, which leaves the author blocked. This Slack bot finds GitHub PRs that have waited 8 working hours for review, sends the reviewer a direct message, and posts a channel summary every morning. The goal is a median review wait below 24 hours.

## 2. Target Users & JTBD

The users are one team of 8 engineers sharing one Slack workspace. Each engineer is both a PR author and a reviewer.

- **Reviewer:** When a PR has been waiting on me for a working day, I want to be told directly, so I can review it before it blocks a teammate.
- **Author:** When my PR is waiting, I want the reviewer reminded automatically, so I don't have to chase them.
- **Team:** Each morning, we want to see which PRs are stuck and on whom, so we can unblock them.

## 3. Core Features (Scope)

1. **Detect waiting PRs** — The bot tracks each open review request in the configured repositories and measures its wait in working hours. A request is overdue at 8 working hours, and weekends don't count.
   - The wait starts when the review is requested and ends when that reviewer submits any review: approval, change request or comment. A new request to the same reviewer starts a new wait (assumption).
   - Draft PRs and requests to bot accounts are ignored. When a draft becomes ready for review, the wait starts at that moment (assumption).
   - PRs with no requested reviewer are not tracked (assumption).
2. **DM the reviewer** — When a review request becomes overdue, the bot sends that reviewer one direct message with the PR title, link, repository, author and time waited. Each review request triggers at most one DM.
3. **Morning channel summary** — Every morning the bot posts one message to a configured team channel, listing the overdue PRs and the reviewers they are waiting on.
   - It lists only overdue review requests, not every open one (assumption).
   - It is posted at 09:00 in the team time zone (assumption).
   - It is also posted on Saturdays and Sundays (assumption).

## 4. Non-Goals

- This version sends one DM per review request and no repeat reminders — the user does not consider them core, and overdue PRs stay visible in the morning summary.
- This version has no snooze button — the user does not consider it core.
- This version has no slash command for listing waiting PRs — the user does not consider it core.
- This version serves one team in one Slack workspace; multi-team configuration and multi-workspace installation are excluded — the only users are the user's own team.
- This version treats public holidays and personal time off as ordinary working days — a holiday calendar adds upkeep, and only weekends were requested as an exclusion (assumption).
- This version has no web interface or dashboard — all output goes to Slack (assumption).

## 5. Technical Constraints & Prior Decisions

**Decided**

- Language: TypeScript. `[DO NOT CHANGE]`
- Slack framework: Slack Bolt. `[DO NOT CHANGE]` Use Socket Mode, so Slack needs no inbound access to the cluster.
- Storage: Postgres. `[DO NOT CHANGE]`
- Hosting: the team's in-house Kubernetes. `[DO NOT CHANGE]`
- Codebase: new, with no existing code to integrate.

**Defaults to verify**

- GitHub is read by polling its API, not by webhooks — the user has not decided whether the cluster can receive requests from GitHub, and polling works either way (assumption).
- GitHub access uses a GitHub App with read-only permissions, installed on the tracked repositories — its access is not tied to one engineer's account (assumption).
- Repositories are on github.com; the API base URL is a setting in case the team uses GitHub Enterprise Server (assumption).
- Data stored: repository, PR number, title, link, author, draft and open state; reviewer; request and review times; DM and summary delivery records (assumption).
- The mapping from GitHub usernames to Slack user IDs is kept by hand in a configuration file — 8 people rarely change, and GitHub profiles don't reliably expose a matching email (assumption).
- Stored records have no automatic deletion — the volume from one team is small and the history is needed for the success metric (assumption).

**Open decisions: the user has not chosen these yet**

- **Counted hours:** configurable as `WORK_START` and `WORK_END`, Monday to Friday. The placeholder is 09:00–17:00, which makes 8 working hours one working day (assumption).
- **Time zone:** `TEAM_TIMEZONE` is a required IANA time zone name with no default. Ask the user for the value before the first deployment. One time zone applies to the whole team (assumption).

## 6. Phased Requirements

### Phase 1: Detect waiting PRs

**Goal:** A command run locally lists the team's overdue review requests using real GitHub data.

**Requirements:**

1. Read all settings from environment variables and the user mapping file. If a required setting is missing or invalid, exit with a non-zero code and name the setting.
2. Accept a list of repositories to track, in `owner/name` form.
3. Make the overdue threshold configurable, with a default of 8 working hours.
4. Create and update the Postgres schema through versioned migrations.
5. Fetch all open PRs and their current review requests from every configured repository, following pagination.
6. Take each request's start time from the GitHub event that created it, not from the time the bot first saw it.
7. Calculate the wait using only minutes inside the counted hours, Monday to Friday, in `TEAM_TIMEZONE`, including across daylight saving changes.
8. Close a stored request when the reviewer submits a review, the request is removed, or the PR is merged or closed. Record which of these happened and when.
9. When GitHub requests review from a team instead of a person, track the request under the team's name (assumption).
10. If GitHub returns an error or a rate limit for one repository, log it, keep that repository's stored data unchanged, and continue with the others.
11. Provide `npm run waiting`, which fetches current data once and prints each overdue request with repository, PR number, title, reviewer and working hours waited, longest first.

**Acceptance criteria:**

- [ ] With counted hours 09:00–17:00, a request made Friday at 15:00 is not overdue Monday at 14:59 and is overdue Monday at 15:00.
- [ ] With the same hours, a request made Saturday at 12:00 becomes overdue Monday at 17:00.
- [ ] A test covering a week with a daylight saving change returns 8 counted hours for each full weekday.
- [ ] Starting without `TEAM_TIMEZONE` exits with a non-zero code and prints `TEAM_TIMEZONE`.
- [ ] A draft PR with a requested reviewer does not appear in the `npm run waiting` output.
- [ ] After a reviewer submits a comment-only review, the next `npm run waiting` no longer lists their request.
- [ ] Running `npm run waiting` twice against unchanged GitHub data creates no additional review request rows.
- [ ] When one of two repositories returns HTTP 500, the overdue requests of the other are still printed.

### Phase 2: DM reviewers from Kubernetes (requires Phase 1's detection and storage)

**Goal:** The bot runs continuously in the team's cluster and sends each reviewer one DM when a request becomes overdue.

**Requirements:**

1. Run as a long-lived service that polls GitHub every 5 minutes (assumption).
2. Skip a poll if the previous one is still running.
3. Find the reviewer's Slack user ID in the mapping file and send the DM described in section 3.
4. Refresh the request from GitHub before sending, and send nothing if it is no longer open.
5. Record delivery in Postgres with a uniqueness rule per review request, so restarts and overlapping instances cannot cause a second DM.
6. If Slack rejects a DM, log the error and retry at the next poll. If the process stops mid-send and the outcome is unknown, log it and don't send again.
7. If a reviewer has no Slack mapping, send no DM and log their GitHub username; the request still appears in the summary (assumption).
8. Send no DM for requests made to a GitHub team; they appear only in the summary (assumption).
9. Send no DMs on Saturday or Sunday; one that is still due, for example after an outage, goes out on Monday (assumption).
10. On first launch, send a DM for each request that is already overdue (assumption).
11. Provide a container image definition and Kubernetes manifests that run one replica, apply migrations before the service starts, and take credentials from Kubernetes Secrets.
12. Expose a health endpoint inside the cluster that fails when Postgres is unreachable or no poll has completed in the last 15 minutes.
13. Keep tokens and private keys out of logs and source control.
14. Document in the README the GitHub App permissions, the Slack scopes, every setting, and the deployment steps.

**Acceptance criteria:**

- [ ] A request that becomes overdue on a weekday while the service is running produces exactly one DM within 10 minutes (assumption), containing the PR title, link, repository, author and time waited.
- [ ] Restarting the pod after a DM was sent produces no second DM for the same request.
- [ ] Two service instances run against the same database in a test send exactly one DM for one overdue request.
- [ ] When the reviewer submits a review before the threshold, no DM is sent.
- [ ] When Slack rejects the first attempt and accepts the second, exactly one DM is delivered.
- [ ] An overdue request for an unmapped reviewer sends no DM and writes a log line containing their GitHub username.
- [ ] With the clock set to a Saturday, a due DM is not sent; with the clock moved to Monday, it is sent.
- [ ] `kubectl rollout status` reports success after the manifests are applied to the team's cluster.
- [ ] The health endpoint returns a non-2xx status while Postgres is stopped.

### Phase 3: Morning channel summary and metric (requires Phase 1's detection and Phase 2's running service)

**Goal:** The team sees overdue PRs in its channel every morning and can check the median review wait.

**Requirements:**

1. Make the summary channel and posting time configurable.
2. Refresh data from GitHub before building the summary. If a repository can't be refreshed, use its stored data and say so in the message.
3. Group the list by PR, showing its title, link, each overdue reviewer and working hours waited, longest wait first.
4. Mention no one with a notification in the summary; show reviewers by name only (assumption).
5. When nothing is overdue, post a one-line message saying so (assumption).
6. Record each summary by date so that no date gets two posts.
7. If the service was down at the posting time, post on recovery if it is before 12:00 in the team time zone; otherwise skip that day (assumption).
8. If the list exceeds Slack's message limits, split it into thread replies so that no overdue PR is omitted.
9. Provide `npm run metrics -- --from <date> --to <date>`, which prints the median review wait as defined in section 7, the number of completed reviews, and the number of requests still open (assumption).

**Acceptance criteria:**

- [ ] With two overdue requests on one PR and one on another, the summary shows two PR entries and three reviewers, longest wait first.
- [ ] The summary appears in the configured channel within 10 minutes of the configured time.
- [ ] Restarting the service after the summary was posted produces no second summary for that date.
- [ ] With no overdue requests, the channel receives one message saying that nothing is overdue.
- [ ] A test with 100 overdue PRs shows all 100 across the message and its thread.
- [ ] A service started at 11:00 after missing the 09:00 post sends the summary; one started at 13:00 does not.
- [ ] For completed waits of 10, 20 and 40 hours, `npm run metrics` prints a median of 20 hours.

## 7. Success Metrics

- The median review wait is below 24 hours. Measure it with `npm run metrics` over the first 4 weeks after launch (assumption).
- Review wait is the clock time from a review request to that reviewer's submitted review, including nights and excluding Saturday and Sunday in the team time zone. This differs from the 8-working-hour reminder threshold, which counts only working hours (assumption).
- Requests to GitHub teams and requests that end without a review are left out of the median. The number still open is reported beside it, so unanswered requests stay visible.

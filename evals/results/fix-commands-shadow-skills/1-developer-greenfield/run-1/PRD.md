# PR Review Reminder Bot PRD

> **For AI agents:** This document is your implementation instruction. Where it is unclear, do not guess — ask the user. When a decision changes during implementation, update this document so it remains the source of truth (living document). Items marked `(assumption)` were not confirmed by the user — verify them before relying on them.
>
> **Decision records (ADRs):** From the first implementation step on, record each significant decision yourself; never ask the user to. Write one short numbered markdown file per decision in `docs/adr/` (or the project's existing ADR folder): context, decision, alternatives considered, consequences. A decision is significant if it overturns an `(assumption)` item, fills a gap here that would be costly to reverse (stack, data model, auth, hosting, external services), or departs from this document. Smaller choices get no ADR. An `(assumption)` confirmed as written gets none either; just remove its mark. If a decision changes this document, update it and link the ADR from the changed line.

## 1. Overview

The team's GitHub PRs wait about two days on average for review, which delays merges. This Slack bot detects PRs that have waited 8 working hours for review, sends the reviewer a direct message, and posts a channel summary every morning. The goal is to bring the median review wait below 24 hours.

## 2. Target Users & JTBD

The users are one team of 8 engineers who both write and review PRs.

- **Reviewer:** When a PR has been waiting on me for a full working day, I want a direct message with its link, so I can review it before it blocks a teammate.
- **PR author:** When my PR is waiting, I want the bot to remind the reviewer, so the review happens without my chasing it.
- **Team:** At the start of each working day, I want to see which PRs are waiting and on whom, so we can clear them.

## 3. Core Features (Scope)

1. **Waiting PR detection** — The bot tracks open PRs in the configured GitHub repositories and measures how long each requested reviewer has had a pending review request. Only working hours count, and weekends never count. A request becomes overdue at 8 working hours.
2. **Reviewer DM** — When a review request becomes overdue, the bot sends that reviewer a Slack direct message identifying and linking to the PR.
3. **Morning channel summary** — Every weekday morning, the bot posts a list of PRs waiting for review, and whom each is waiting on, to the team's Slack channel.

## 4. Non-Goals

- This version does not include a web dashboard or any other web UI.
- This version serves one team only; multi-team support is excluded.
- This version supports GitHub only; GitLab is excluded.
- This version sends one DM per review request; repeat DMs and a snooze button are excluded. (assumption)
- This version has no slash commands. (assumption)
- This version only reads from GitHub; it does not assign reviewers, comment, approve or merge. (assumption)
- This version does not skip public holidays or personal time off; only weekends and off-hours are skipped. (assumption)
- This version does not track PRs that have no requested reviewer. (assumption)

## 5. Technical Constraints & Prior Decisions

**Decided by the user**

- Language: TypeScript.
- Slack framework: Slack Bolt.
- Database: Postgres, a company standard. `[DO NOT CHANGE]`
- Hosting: the company's in-house Kubernetes, a company standard. `[DO NOT CHANGE]`
- Overdue threshold: 8 working hours. Weekends do not count.

**Defaults**

- Working hours are Monday to Friday, 9:00–18:00, with no lunch deduction, in one timezone shared by the team. Hours are configurable. The user has not chosen the hours or timezone, so the timezone is a required setting with no default. (assumption)
- The morning summary posts at 9:00 on weekdays; the time is configurable. (assumption)
- The bot polls the GitHub API every 5 minutes instead of receiving webhooks, so the cluster needs no inbound internet access. (assumption)
- Slack connects through Bolt's Socket Mode, for the same reason. (assumption)
- The cluster allows outbound HTTPS and WebSocket connections to GitHub and Slack. (assumption)
- The GitHub API base URL is configurable and defaults to `https://api.github.com`, because the user has not said whether they use GitHub Enterprise Server. (assumption)
- GitHub access uses a token with read-only access to pull requests and metadata in the configured repositories, because the bot never writes to GitHub. (assumption)
- A config file, mounted as a ConfigMap, holds the repository list, Slack channel ID, working hours, timezone, summary time and GitHub-username-to-Slack-user-ID map. A hand-kept map is enough for 8 people. (assumption)
- Tokens and the database URL come from Kubernetes Secrets as environment variables and never appear in the repository or logs. (assumption)
- The bot runs as a single replica with the `Recreate` strategy, because one process can handle 8 users and this avoids overlapping schedulers. (assumption)
- Deployment uses plain Kubernetes manifests, because the user has not named a company deployment tool. (assumption)

**Data stored** (assumption)

- Pull request: repository, number, title, URL, author, draft and open/closed state, first review request time, first review time.
- Review request: pull request, reviewer or team, requested time, clock start time, end time.
- Notification: type (DM or summary), the review request or summary date it covers, delivery status, sent time.
- Source code, diffs and review comment text are never stored.

## 6. Phased Requirements

### Phase 1: Waiting PR detection

**Goal:** Running on Kubernetes, the bot detects waiting and overdue review requests and lists them on the command line.

**Requirements:**

1. Load the config file and environment variables at startup. If a required value is missing or invalid, exit with a non-zero code and name the setting.
2. Apply versioned Postgres migrations before polling starts.
3. Poll open PRs in every configured repository every 5 minutes, following API pagination. (assumption)
4. Treat a review request as waiting while GitHub lists the reviewer or team as requested on an open, non-draft PR.
5. Start the clock at the time of the latest review request for that reviewer, or when the PR last became ready for review, whichever is later. Read both times from GitHub's PR timeline, not from the poll time. (assumption)
6. End the request when the reviewer submits a review of any type, the request is removed, the PR returns to draft, or the PR closes. (assumption)
7. Treat a later re-request of the same reviewer as a new review request with a new clock. (assumption)
8. Calculate waiting time as elapsed working hours in the configured timezone, and mark a request overdue at 8.0 working hours or more.
9. Record each PR's first review by someone other than its author, excluding bot accounts. When a PR leaves the open list, fetch it once more so a review submitted between polls is not missed. (assumption)
10. If a GitHub request fails or is rate limited, log the error, keep the stored state, and try again on a later poll after any wait GitHub specifies. (assumption)
11. Provide `npm run check`, which polls once and prints each waiting request's repository, PR number, reviewer, working hours waited and overdue status, without sending Slack messages. (assumption)
12. Provide a Dockerfile, Kubernetes manifests, and an HTTP health endpoint at `/healthz` for the liveness probe. (assumption)
13. Document setup in a README: GitHub token permissions, config fields, Secrets and deployment commands. (assumption)

**Acceptance criteria:**

- [ ] `npm test` exits with code 0.
- [ ] With 9:00–18:00 hours, automated tests confirm these overdue times: requested Monday 9:00, overdue Monday 17:00; requested Monday 14:00, overdue Tuesday 13:00; requested Friday 16:00, overdue Monday 15:00; requested Saturday 12:00, overdue Monday 17:00.
- [ ] A request at 7.9 working hours is reported as not overdue, and one at 8.0 as overdue.
- [ ] `npm run check` lists a test PR with a requested reviewer, and no longer lists that reviewer after they submit a review.
- [ ] `npm run check` does not list draft PRs, closed PRs or PRs without a requested reviewer.
- [ ] Starting without a timezone setting exits with a non-zero code and an error naming that setting.
- [ ] Restarting the bot and polling again creates no duplicate PR or review request rows.
- [ ] After the manifests are applied, the pod reaches `Ready` and `/healthz` returns HTTP 200.

### Phase 2: Reviewer DM (requires Phase 1's detection and storage)

**Goal:** Each reviewer receives one Slack DM when a review request becomes overdue.

**Requirements:**

1. Connect to Slack with Bolt in Socket Mode. (assumption)
2. After each poll, send a DM for every overdue request that has not had one.
3. Include the PR title as a link, repository, PR number, author and working hours waited in the DM. (assumption)
4. Send at most one DM per review request, enforced by a unique constraint in Postgres. (assumption)
5. Send DMs only during working hours. If an outage delays a DM past the end of the day, send it when working hours resume, provided the request is still waiting. (assumption)
6. If Slack returns an error or a rate limit, record the failure and retry on the next poll, respecting Slack's `Retry-After` value. (assumption)
7. If a reviewer has no Slack mapping, skip the DM and log a warning with their GitHub username. (assumption)
8. For a review requested from a GitHub team, send no DM; the request appears only in the channel summary. (assumption)

**Acceptance criteria:**

- [ ] A mapped reviewer whose request reaches 8 working hours receives a DM within 10 minutes. (assumption)
- [ ] The DM contains the PR title, repository, number, author and hours waited, and its link opens the PR.
- [ ] After 3 more polls and a bot restart, the same request has produced exactly 1 DM.
- [ ] A PR with 2 overdue reviewers produces exactly 1 DM to each.
- [ ] A reviewer who submits a review before 8 working hours receives no DM for that request.
- [ ] With the clock mocked to Saturday 12:00 or Tuesday 22:00, an overdue request produces 0 DMs; at the next 9:00 weekday poll it produces 1.
- [ ] With a mocked Slack error on the first attempt, the DM is delivered on the next poll.
- [ ] An overdue request for an unmapped reviewer produces 0 DMs and a warning containing the GitHub username, and other reviewers' DMs are still sent.

### Phase 3: Morning channel summary (requires Phase 1's detection and Phase 2's Slack connection)

**Goal:** The team channel receives one summary of waiting PRs each weekday morning, and the team can measure its review wait.

**Requirements:**

1. Post the summary to the configured channel at 9:00 on weekdays in the configured timezone. (assumption)
2. List every PR waiting for review, longest wait first, and label the overdue ones. (assumption)
3. Show the PR title as a link, repository, author, pending reviewers or teams and working hours waited for each entry. (assumption)
4. Show reviewers by GitHub username without Slack mentions, so the summary does not act as a repeat ping. (assumption)
5. If no PRs are waiting, post one line saying so. (assumption)
6. Post at most one summary per date. If the bot was down at 9:00, post when it recovers, provided it is still within that day's working hours. (assumption)
7. If the list exceeds Slack's message size limit, continue it in thread replies so no PR is dropped. (assumption)
8. Provide `npm run metrics -- --days 30`, which prints the median review wait and the number of PRs measured, as defined in section 7. (assumption)

**Acceptance criteria:**

- [ ] With the clock mocked to a weekday at 9:00, the channel receives exactly 1 summary within 5 minutes. (assumption)
- [ ] With the clock mocked to Saturday or Sunday at 9:00, the channel receives 0 summaries.
- [ ] With 3 waiting PRs of which 1 is overdue, the summary lists all 3 in descending order of wait and labels only 1 as overdue.
- [ ] With 0 waiting PRs, the summary is a single line stating that none are waiting.
- [ ] Restarting the bot at 9:10 after a successful post produces no second summary that day.
- [ ] Starting the bot at 10:00 after an outage since 8:00 produces exactly 1 summary.
- [ ] With 100 waiting PRs, all 100 appear across the summary message and its thread.
- [ ] Given stored review waits of 10, 20 and 40 hours, `npm run metrics -- --days 30` prints a median of 20 hours and a count of 3.

## 7. Success Metrics

- One month after launch, the median review wait is below 24 hours. The user's estimate of the current wait is two days on average.
- Review wait is measured per PR from its first review request to its first review by someone other than the author, excluding bots. (assumption)
- The 24-hour target counts all clock hours, including nights and weekends, unlike the 8-working-hour DM threshold. (assumption)
- The measurement covers PRs first reviewed in the last 30 days. (assumption)

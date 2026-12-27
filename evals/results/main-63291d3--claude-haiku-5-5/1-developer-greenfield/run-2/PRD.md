# PR Review Reminder Bot PRD

> **For AI agents:** This document is your implementation instruction. Where it is unclear, do not guess — ask the user. When a decision changes during implementation, update this document so it remains the source of truth (living document). Items marked (assumption) were not confirmed by the user — verify them before relying on them.
>
> **Decision records (ADRs):** From the first implementation step on, record each significant decision yourself; never ask the user to. Write one short numbered markdown file per decision in `docs/adr/` (or the project's existing ADR folder): context, decision, alternatives considered, consequences. A decision is significant if it overturns an (assumption) item, fills a gap here that would be costly to reverse (stack, data model, auth, hosting, external services), or departs from this document. Smaller choices get no ADR. An (assumption) confirmed as written gets none either; just remove its mark. If a decision changes this document, update it and link the ADR from the changed line.

## 1. Overview

Code review requests often sit unanswered for days, which slows delivery and leaves authors blocked. This bot sends a Slack direct message to each GitHub reviewer whose review request has been waiting 8 working hours, and posts a channel digest of all stale requests. Success means the median time from review request to first review drops below 24 hours.

## 2. Target Users & JTBD

- **Reviewers** (engineers in one GitHub organization and one Slack workspace): when a review is requested from them and they have not acted on it, they want a timely, direct nudge with a link to the PR so they can review it without searching.
- **Team members and leads** (same workspace): they want a shared view of stale review requests in a channel so they can see bottlenecks without asking around.

Out of scope for v1: multiple teams, a web dashboard, GitLab.

## 3. Core Features (Scope)

1. **Reviewer DM reminder** — When a review request has been pending for 8 working hours with no review from that reviewer, the bot sends that reviewer one Slack DM containing the PR title, repository, PR link, and hours waiting. Each (PR, reviewer) pair gets at most one DM. Working hours are defined in section 5.
2. **Channel digest** — Once per day, the bot posts one message to a configured Slack channel listing every PR with a pending review request that is past the 8-working-hour threshold, with the reviewer(s) and hours waiting.

## 4. Non-Goals

- In v1, the bot does not assign or change reviewers on any PR.
- In v1, the bot does not send escalation messages to managers or team leads.
- In v1, the bot does not provide approve, merge, or other review actions in Slack; it only links to the PR.
- In v1, the bot does not send repeat reminders. Each (PR, reviewer) pair gets at most one DM.
- In v1, the bot does not support multiple teams, team-level configuration, or per-team channels.
- In v1, the bot does not provide a web dashboard or any UI other than Slack messages.
- In v1, the bot does not support GitLab or any Git host other than GitHub.
- In v1, the bot does not notify on draft PRs or on closed or merged PRs ((assumption)).

## 5. Technical Constraints & Prior Decisions

- Language: TypeScript — user-specified. [DO NOT CHANGE]
- Slack integration: Slack Bolt for JavaScript/TypeScript — user-specified. [DO NOT CHANGE]
- Database: PostgreSQL — user-specified. [DO NOT CHANGE]
- Hosting: deployed to the company's in-house Kubernetes cluster, as a single Deployment with one replica ((assumption) — one replica avoids duplicate DMs because the bot polls on a schedule; the agent must not run two replicas that both send messages). Configuration via environment variables; secrets via Kubernetes Secrets ((assumption)).
- Slack connection: Socket Mode, so the cluster needs no public ingress ((assumption) — no public ingress was specified; the agent may switch to the HTTP receiver if the cluster requires it, and must record that as an ADR).
- Slack scopes ((assumption)): `users:read.email`, `chat:write`, `im:write`, `channels:read`, `commands`.
- GitHub access ((assumption)): a GitHub App installed on the organization, with read-only access to pull requests, members, and user email addresses. No write access.
- Runtime ((assumption)): Node.js 20 LTS or newer; PostgreSQL 15 or newer; the `pg` driver for database access.
- Working hours ((assumption)): Monday–Friday, 09:00–18:00, in one configurable team timezone (`TEAM_TIMEZONE`, IANA name). Weekends are excluded (user-confirmed). Public holidays are not handled in v1 ((assumption)). The working-hours counter only advances during those windows.
- Stale threshold: 8 working hours from the review request timestamp. This value is configurable (`STALE_WORKING_HOURS`, default 8).
- GitHub → Slack user mapping ((assumption), user undecided): match by the GitHub user's verified email via Slack `users.lookupByEmail`. If no match, a user can link their account with the slash command `/pr-reminder link <github-login>`. Reviewers with no match are skipped and logged with their GitHub login; they are never guessed.
- Polling ((assumption)): the bot polls GitHub every 15 minutes. Webhooks are not used in v1.
- Review request timestamp ((assumption)): taken from the GitHub `review_requested` event on the PR timeline. If the event is unavailable, the first time the bot sees the request is used and recorded.
- Stop conditions: a reviewer's request stops counting when the reviewer submits any review, when the request is removed, or when the PR is closed, merged, or converted to draft.
- Data handled (`[DO NOT CHANGE]`):
  - `review_requests`: repository, PR number, PR title, PR URL, PR author login, reviewer GitHub login, requested_at, resolved_at (nullable), last_reminded_at (nullable). Unique on (repository, PR number, reviewer login).
  - `user_links`: GitHub login (unique), Slack user ID, link source (`email` or `command`), created_at.
  - `digest_runs`: run date (unique), posted_at.
  - No message bodies, review content, or source code are stored.
- Migrations: versioned SQL migration files, applied by a `migrate` command before the bot starts ((assumption)).

## 6. Phased Requirements

### Phase 1: Reviewer DM reminders

**Goal:** A reviewer whose review request has been pending for 8 working hours receives exactly one Slack DM with the PR link.

**Requirements:**
1. Create the Postgres tables `review_requests` and `user_links` (section 5) through the migration command.
2. Poll GitHub every 15 minutes for open, non-draft pull requests that have at least one pending requested reviewer.
3. For each pending review request, record requested_at from the GitHub `review_requested` timeline event; if the event is missing, use the first-seen time and record that.
4. Compute working hours elapsed between requested_at and now, counting only Monday–Friday 09:00–18:00 in `TEAM_TIMEZONE`.
5. When working hours elapsed reach `STALE_WORKING_HOURS`, look up the reviewer's Slack user ID in `user_links`; if none, call `users.lookupByEmail` with the GitHub user's verified email.
6. If a Slack user ID is found and last_reminded_at is null, send one DM via `chat.postMessage` to that user ID containing the PR title, repository, PR URL, and working hours waited.
7. Set last_reminded_at after a successful send. Do not send again for the same (repository, PR number, reviewer login).
8. If the Slack user ID is not found, skip the DM and log the GitHub login, repository, and PR number at warn level.
9. Implement `/pr-reminder link <github-login>`: verify through the GitHub API that the login is a member of the configured GitHub organization, then insert into `user_links` with source `command`. Reject with an ephemeral error message if the login is unknown or already linked to a different Slack user.
10. Set resolved_at when the reviewer submits any review, the request is removed, or the PR is closed, merged, or converted to draft.
11. Do not send DMs for resolved requests.
12. Make the polling job idempotent: running it twice in a row sends no additional DMs.
13. Log each DM send with the PR, reviewer, and timestamp; do not log message bodies.
14. Expose `GET /healthz` returning HTTP 200 when the process is running and the database is reachable.
15. Read all configuration from environment variables: `TEAM_TIMEZONE`, `STALE_WORKING_HOURS`, `DATABASE_URL`, Slack tokens, GitHub App ID and private key.

**Acceptance criteria:**
- [ ] A test with a fake clock and a review request 8 working hours old sends exactly 1 DM, to the expected Slack user ID, via `chat.postMessage`.
- [ ] A test with a review request 7 hours 59 minutes old sends 0 DMs.
- [ ] A review request created Friday 17:00 and checked Monday 09:00 (`TEAM_TIMEZONE`) has 0 working hours elapsed.
- [ ] Running the polling job twice in a row with no state change sends exactly 1 DM total for that (PR, reviewer) pair.
- [ ] After the reviewer submits a review, the next polling run sends 0 DMs and sets resolved_at to a non-null value.
- [ ] A draft PR with a stale review request produces 0 DMs.
- [ ] A reviewer with no matching Slack user produces 0 DMs and one warn log line containing the GitHub login.
- [ ] `/pr-reminder link alice` from a Slack user, where `alice` is an organization member not yet linked, inserts exactly 1 row in `user_links` with source `command`; `/pr-reminder link bob` where `bob` is not an organization member returns an ephemeral error and inserts 0 rows; `/pr-reminder link alice` from a second Slack user when `alice` is already linked returns an ephemeral error and inserts 0 rows.
- [ ] `npm run migrate` on an empty database creates both tables; running it a second time exits with code 0 and changes nothing.
- [ ] `GET /healthz` returns HTTP 200 when the database is reachable and HTTP 503 when it is not.
- [ ] `npm test` passes with 0 failures.

### Phase 2: Channel digest (requires Phase 1's `review_requests` table)

**Goal:** Once per day, one channel message lists every stale review request so the team sees bottlenecks in one place.

**Requirements:**
1. Add configuration `DIGEST_CHANNEL_ID` (Slack channel ID) and `DIGEST_TIME` (default `10:00`, in `TEAM_TIMEZONE`) to the environment variables.
2. Once per day at `DIGEST_TIME` on Monday–Friday, query `review_requests` for rows with resolved_at null whose working hours elapsed are at least `STALE_WORKING_HOURS`.
3. Post one message per day to `DIGEST_CHANNEL_ID` with one line per stale (PR, reviewer) pair: repository, PR number, PR title, reviewer, working hours waited.
4. Sort lines by working hours waited, longest first.
5. If there are no stale requests, post the message "No stale review requests." ((assumption) — a silent channel is ambiguous).
6. Record each successful digest in `digest_runs`; a second run for the same date must not post again.
7. Do not include the PR author's Slack identity or any reviewer not in the stale list.
8. If the digest post fails, retry up to 3 times with 1-minute backoff, then log an error. Do not post partial messages.
9. The digest does not send DMs.

**Acceptance criteria:**
- [ ] With 3 stale pairs in the database, the digest posts exactly 1 message containing 3 lines, sorted by hours waited descending.
- [ ] With 0 stale pairs, the digest posts exactly 1 message reading "No stale review requests."
- [ ] Running the digest job twice for the same date posts 1 message total.
- [ ] A review request at 7 hours 59 minutes waited does not appear in the digest.
- [ ] When `chat.postMessage` returns an error on every attempt, the job makes exactly 3 attempts and records no `digest_runs` row.
- [ ] `npm test` passes with 0 failures.

## 7. Success Metrics

- Median time from review request to first review is below 24 hours, measured in calendar hours from `review_requests` (requested_at to first review timestamp) over the 4 weeks after launch. (assumption) — the measurement window and the calendar-hours unit are derived from the user's goal; the user confirmed the goal, not the window.
- Zero duplicate DMs per (PR, reviewer) pair in production logs over the same window (assumption).

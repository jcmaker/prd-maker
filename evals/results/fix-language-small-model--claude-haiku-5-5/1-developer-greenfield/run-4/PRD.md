# PR Nudge PRD

> **For AI agents:** This document is your implementation instruction. Where it is unclear, do not guess — ask the user. When a decision changes during implementation, update this document so it remains the source of truth (living document). Items marked `(assumption)` were not confirmed by the user — verify them before relying on them.
>
> **Decision records (ADRs):** From the first implementation step on, record each significant decision yourself; never ask the user to. Write one short numbered markdown file per decision in `docs/adr/` (or the project's existing ADR folder): context, decision, alternatives considered, consequences. A decision is significant if it overturns an `(assumption)` item, fills a gap here that would be costly to reverse (stack, data model, auth, hosting, external services), or departs from this document. Smaller choices get no ADR. An `(assumption)` confirmed as written gets none either; just remove its mark. If a decision changes this document, update it and link the ADR from the changed line.

## 1. Overview
PR Nudge is a Slack bot that keeps code reviews from going stale. When a GitHub pull request has waited 8 working hours for review, the bot sends a direct message to each requested reviewer with the PR link. Each working morning it also posts a summary of all stale PRs to a team channel. Pull requests currently wait too long for review; the goal is to bring the median wait from PR open to first review below 24 hours. Working name `PR Nudge` (assumption).

## 2. Target Users & JTBD
- **Requested reviewers** (team members who review code). Job: "When a PR has been waiting on me, I want a timely nudge so I review it before it goes stale."
- **PR authors** (team members who open PRs). Job: "I want my PR reviewed without having to chase people." (assumption)
- **Team channel readers** (team members who read the morning summary). Job: "I want to see at a glance which PRs need review today." (assumption)

## 3. Core Features (Scope)
1. **Stale PR detection** — Poll the watched repositories every 15 minutes (assumption) for open, non-draft PRs that have at least one requested reviewer and no submitted review. Measure waiting time in working hours (Section 5). A PR is stale once it has accumulated 8 working hours of waiting.
2. **Reviewer linking** — Each person links their GitHub login to their Slack account once with `/pr-nudge link <github-login>` and removes it with `/pr-nudge unlink` (assumption: self-link was suggested and not yet decided by the user).
3. **Reviewer DM reminder** — For each stale PR, send one direct message to each requested reviewer who has linked an account. The message includes the PR title, the PR link, and the waiting time.
4. **Daily morning channel summary** — At 09:00 on each working day, post one message to a configured channel listing every currently stale PR, its requested reviewers, and its waiting time. Window and timezone are assumptions (Section 5).

Priority order: 1 → 2 → 3 → 4. Phase 1 covers features 1–3; Phase 2 covers feature 4.

## 4. Non-Goals
- This version does not perform any GitHub write action: no comments, no reviews, no labels, and no review-request changes.
- This version does not implement Slack or GitHub OAuth login. Reviewer identity comes only from the self-link command (assumption).
- This version does not send repeat reminders. Each (PR, reviewer) pair gets at most one DM (assumption).
- This version does not post per-PR messages to channels. The only channel message is the daily summary.
- This version does not support per-reviewer timezones or per-reviewer working hours.
- This version does not support GitLab, Bitbucket, or any code host other than GitHub.
- This version does not provide a web dashboard or an admin UI. Configuration is through environment variables (assumption).

## 5. Technical Constraints & Prior Decisions
- **Language and runtime:** TypeScript on the current Node.js LTS release, pinned in `package.json` `engines` (LTS version: assumption) [DO NOT CHANGE] for TypeScript.
- **Slack:** Slack Bolt for JavaScript/TypeScript [DO NOT CHANGE]. Use HTTP mode for slash commands and interactions, not Socket Mode (assumption).
- **Database:** PostgreSQL [DO NOT CHANGE]. Use `pg` with plain SQL migrations and no ORM (assumption).
- **GitHub access:** REST API polling with a fine-grained, read-only token (Pull requests and Metadata permissions) for the watched repositories (assumption). Rationale: polling needs no public webhook endpoint, which is the simplest option for v1. A GitHub App is a later option.
- **Scheduling:** An in-process scheduler. Each job run takes a Postgres advisory lock so that two instances never send duplicate messages (assumption).
- **Hosting:** One container or VM with outbound internet access and a public HTTPS URL for Slack requests (assumption: the hosting provider is not decided).
- **Stale threshold [DO NOT CHANGE]:** A PR becomes stale after 8 working hours of waiting. Weekends (Saturday and Sunday) do not count toward the wait.
- **Working-hours window:** Monday–Friday, 09:00–18:00, in the timezone set by `TEAM_TIMEZONE` (assumption: the user has not decided the window or the timezone). `TEAM_TIMEZONE` is an IANA timezone name. If it is unset, use `UTC` (assumption).
- **Waiting clock start:** The later of the PR's `created_at` and the first time the bot observed the PR as non-draft (assumption). This keeps a long draft period from counting as waiting.
- **Exclusions:** Draft PRs; PRs whose author login ends in `[bot]`; PRs with any submitted review (APPROVED, COMMENTED, or CHANGES_REQUESTED) from anyone (assumption). Closed and merged PRs stop being tracked.
- **Reviewer identity:** Only requested individual users count. Requested teams are ignored (assumption). A requested user who has not linked an account gets no DM.
- **Unlinked reviewers in the summary:** Shown by GitHub login with the label "(not linked)" (assumption).
- **Link validation:** `/pr-nudge link` checks the login against the GitHub users API and rejects unknown logins (assumption).
- **Data to store:**
  - `slack_user_links`: Slack user ID ↔ GitHub login (unique on each side).
  - `tracked_prs`: repo, PR number (unique together), PR title, URL, `created_at`, `first_non_draft_seen_at`, `first_review_at`, `closed_at`.
  - `reminders`: PR, reviewer GitHub login, Slack user ID, `sent_at` (unique on PR + reviewer login).
  - `summaries`: summary date (unique).
  - Do not store any token in the database.
- **Configuration (environment variables, names are assumptions):** `SLACK_BOT_TOKEN`, `SLACK_SIGNING_SECRET`, `GITHUB_TOKEN`, `DATABASE_URL`, `WATCHED_REPOS` (comma-separated `owner/repo`), `TEAM_TIMEZONE`, `SUMMARY_CHANNEL_ID`, `PORT`.
- **Idempotency:** Restarting the process at any time must not produce duplicate DMs or duplicate summaries.

## 6. Phased Requirements

### Phase 1: Stale detection and reviewer DMs
**Goal:** A stale PR on a watched repository produces exactly one DM to each linked, requested reviewer.
**Dependencies:** None.
**Requirements:**
1. Create the project with TypeScript, the Slack Bolt app, the `pg` client, and SQL migrations. Provide `npm run build` and `npm test` scripts.
2. Load configuration from the environment variables in Section 5. On startup, if a required variable is missing, exit with a non-zero code and print the missing variable name.
3. Run migrations that create `slack_user_links`, `tracked_prs`, and `reminders` with the unique constraints in Section 5.
4. Implement `/pr-nudge link <github-login>`: check the login against the GitHub users API. On an unknown login, reply with an error and store nothing. On success, store the link and reply with a confirmation visible only to the caller.
5. Implement `/pr-nudge unlink`: delete the caller's link and confirm.
6. Implement the poller: every 15 minutes, list open PRs for each entry in `WATCHED_REPOS`, following pagination.
7. For each open non-draft PR, set `first_non_draft_seen_at` if it is not yet set.
8. Skip PRs whose author login ends in `[bot]` and PRs that have any submitted review. Record `first_review_at` when the first review is seen.
9. Compute waiting working hours from the waiting clock start to now, using `TEAM_TIMEZONE` and the Monday–Friday 09:00–18:00 window.
10. Mark a PR stale when its waiting working hours reach 8 and it has at least one requested user reviewer.
11. For each stale PR and each requested reviewer who has a link, insert a `reminders` row and then send the DM. If the row already exists, skip the DM.
12. The DM contains the PR title, the PR URL, and the waiting working hours.
13. If the Slack send fails, delete the `reminders` row so the next poll retries the DM.
14. Requested reviewers without a link are skipped and logged, with no DM.
15. When a PR is closed or merged, set `closed_at` and stop evaluating it.
16. Take a Postgres advisory lock before each poll so that concurrent instances never run the same poll at once.
17. On a GitHub 403 or 429 response, wait until the reset time given in the response headers before the next request.
18. Log each DM with the repository, PR number, and reviewer login. Never log any token.

**Acceptance criteria:**
- [ ] `npm test` exits 0, including tests for working-hours calculation that cover: weekend spans excluded, the 09:00 and 18:00 boundaries, and a DST transition day.
- [ ] In a fake-clock test, a PR opened Monday 09:00 in `TEAM_TIMEZONE` with a linked, requested reviewer receives exactly one DM at Monday 17:00.
- [ ] Running the poll twice in a row leaves exactly one `reminders` row per (PR, reviewer) pair.
- [ ] `/pr-nudge link` with a login that the mocked GitHub API returns 404 for replies with an error and creates no `slack_user_links` row.
- [ ] In a test, a PR with one submitted review produces zero DMs.
- [ ] Restarting the process after a DM was sent produces no second DM for the same pair.
- [ ] Starting the process with `DATABASE_URL` unset exits with a non-zero code and prints `DATABASE_URL`.

### Phase 2: Daily morning channel summary
**Goal:** Each working day at 09:00 in `TEAM_TIMEZONE`, exactly one message in `SUMMARY_CHANNEL_ID` lists every currently stale PR.
**Dependencies:** Phase 1 (`tracked_prs`, the stale-PR computation, and the Slack client).
**Requirements:**
1. Schedule the summary job at 09:00 on each Monday–Friday in `TEAM_TIMEZONE` (time and weekday rule: assumption).
2. Before posting, check the `summaries` table. If a row exists for today's date, skip the post.
3. Build the message: a header with today's date and the number of stale PRs, then one line per stale PR with its title, URL, requested reviewers, and waiting working hours.
4. Show requested reviewers without a link by their GitHub login followed by "(not linked)".
5. If there are no stale PRs, post the text "No stale PRs today." (assumption: post even when empty).
6. Post with `chat.postMessage` to `SUMMARY_CHANNEL_ID`. On success, insert the `summaries` row for today.
7. If the post fails, log the error and retry at the next scheduler tick on the same day.
8. If there are more than 50 stale PRs, list the first 50 and add a final line "and N more".

**Acceptance criteria:**
- [ ] In a fake-clock test, the summary job posts exactly once on a Monday at 09:00 and does not post on a Saturday.
- [ ] Running the job twice on the same day posts only one message.
- [ ] With zero stale PRs, the posted text contains "No stale PRs today.".
- [ ] With 60 stale PRs, the message lists 50 PRs and ends with the line "and 10 more".
- [ ] A requested reviewer with no link appears as "(not linked)" in the message.

### Phase 3: Operations hardening
**Goal:** The bot runs unattended for one week without manual intervention.
**Dependencies:** Phases 1 and 2.
**Requirements:**
1. Expose `GET /healthz`, which returns HTTP 200 and JSON with `lastPollAt`.
2. Write structured JSON logs with fields `level`, `event`, `repo`, and `prNumber`.
3. Retry Slack API calls that return HTTP 429, waiting for the `Retry-After` value, up to 3 attempts.
4. Retry GitHub API calls that return a 5xx status, with exponential backoff of 1 s, 2 s, and 4 s, up to 3 attempts.
5. Run a retention job that deletes `tracked_prs` rows whose `closed_at` is more than 30 days old (30 days: assumption).
6. Run migrations at startup. Re-running them must change nothing.
7. Provide a `Dockerfile` that builds on the pinned Node.js LTS image.
8. Provide a README that lists the Slack app scopes required (`commands`, `chat:write`) and the setup steps.

**Acceptance criteria:**
- [ ] While the process is running, `GET /healthz` returns HTTP 200 and `lastPollAt` is within 20 minutes of the current time.
- [ ] A mocked Slack response of 429 with `Retry-After: 2` causes exactly one retry after at least 2 seconds.
- [ ] A test with a `tracked_prs` row whose `closed_at` is 31 days old deletes that row, and a row closed 29 days ago is kept.
- [ ] `docker build .` exits 0.
- [ ] Running migrations twice in a row both exit 0 and the second run changes no rows.

## 7. Success Metrics
- The median review wait, measured as elapsed clock time from PR open to first submitted review (weekends included), is below 24 hours. Measurement window: the 4 weeks after launch (assumption: definition and window).

# PR Review Nudge Bot PRD

> **For AI agents:** This document is your implementation instruction. Where it is unclear, do not guess — ask the user. When a decision changes during implementation, update this document so it remains the source of truth (living document). Items marked `(assumption)` were not confirmed by the user — verify them before relying on them.
>
> **Decision records (ADRs):** From the first implementation step on, record each significant decision yourself; never ask the user to. Write one short numbered markdown file per decision in `docs/adr/` (or the project's existing ADR folder): context, decision, alternatives considered, consequences. A decision is significant if it overturns an `(assumption)` item, fills a gap here that would be costly to reverse (stack, data model, auth, hosting, external services), or departs from this document. Smaller choices get no ADR. An `(assumption)` confirmed as written gets none either; just remove its mark. If a decision changes this document, update it and link the ADR from the changed line.

## 1. Overview

A Slack bot that reminds GitHub PR reviewers. When a review has been requested on a pull request and no review has been submitted within 8 working hours, the bot sends a Slack direct message to each still-pending reviewer with a link to the PR. Review requests often sit unanswered for days, which delays merges and forces authors to chase reviewers by hand. The team's goal is to bring the median time to first review below 24 hours, and automatic reminders are the lever for that.

## 2. Target Users & JTBD

- **Requested reviewers** (engineers on one team): When a review is requested of me and I forget about it, I want a timely DM with a link, so I can review the PR before it goes stale.
- **PR authors** (same team): When I open a PR and nobody has looked at it, I want reviewers nudged automatically, so I don't have to chase them.

## 3. Core Features (Scope)

Ordered by priority. The phases in section 6 follow this order.

1. **Review-request tracking** — Receive GitHub webhook events for review requests, review submissions, PR closure, and draft conversion. Store each pending review request in Postgres with its start time. Draft PRs are not tracked; only review requests on non-draft PRs count (assumption).
2. **Working-hours clock** — The clock starts when the review was requested [DO NOT CHANGE]. Elapsed working time excludes Saturday, Sunday, and any time outside 09:00–18:00 in the configured timezone (assumption). Public holidays are not excluded (assumption). The reminder threshold is 8 working hours [DO NOT CHANGE].
3. **Reviewer reminder** — When a pending review request reaches the threshold, send a Slack DM to that reviewer [DO NOT CHANGE]. The message contains the repository name, PR number, PR title, PR URL, and how many working hours the request has waited. Each review request triggers at most one reminder (assumption).
4. **GitHub-to-Slack identity mapping** — Find the Slack user for a GitHub login by matching the GitHub account's verified email to the Slack profile email (assumption). A manual mapping table overrides the automatic match (assumption). A reviewer who cannot be mapped is logged as a warning and skipped; the bot does not post to a channel as a fallback in v1 (assumption).
5. **Cancellation** — A pending reminder stops once the reviewer submits a review, is removed as a requested reviewer, or the PR is closed or merged.

## 4. Non-Goals

- In v1, no web dashboard or reporting UI is built.
- In v1, the bot serves only one team.
- In v1, GitLab and other Git hosts are not supported.
- In v1, the bot does not assign reviewers (assumption).
- In v1, the bot does not escalate to managers or to anyone other than the requested reviewers (assumption).
- In v1, the bot does not expose slash commands or interactive Slack buttons (assumption).

## 5. Technical Constraints & Prior Decisions

- **Language:** TypeScript on the current Node.js LTS release, pinned in `package.json` `engines` (assumption).
- **Slack framework:** Slack Bolt for JavaScript/TypeScript [DO NOT CHANGE]. The bot only sends messages; v1 uses no Slack event subscriptions and no slash commands (assumption).
- **Database:** PostgreSQL [DO NOT CHANGE]. Schema changes are versioned migrations. The migration tool is chosen by the implementer and recorded as an ADR (assumption).
- **Hosting:** In-house Kubernetes cluster [DO NOT CHANGE]. Run one replica so the scheduler runs in a single process. Postgres advisory locks guard against overlapping scheduler runs if the replica count is raised later (assumption).
- **GitHub connection:** A GitHub App installed on the organization (assumption; the user has not chosen between a GitHub App and a personal access token). Required permissions: Pull requests (read) and Metadata (read). Subscribed events: `pull_request` and `pull_request_review`. Webhook payloads are verified with HMAC SHA-256 against the webhook secret (assumption on the GitHub App choice; signature verification is required).
- **Repository scope:** All repositories in one GitHub organization (assumption).
- **Slack connection:** Bot token with scopes `chat:write`, `im:write`, `users:read`, and `users:read.email` (assumption on exact scopes, derived from the actions needed).
- **Time handling:** Store all timestamps as UTC `timestamptz`. Compute working time in the IANA timezone from configuration. The timezone has no default; startup fails if it is missing (assumption).
- **Working hours:** Monday–Friday 09:00–18:00 in the configured timezone (assumption).
- **Configuration:** All secrets and settings come from environment variables: Slack bot token, Slack signing secret, GitHub App ID, GitHub App private key, GitHub webhook secret, `DATABASE_URL`, `TIMEZONE`, `SCHEDULER_INTERVAL_SECONDS` (default 300) (assumption). Secrets never go into the repository.
- **Data stored:**
  - `pull_requests`: repository full name, PR number, title, URL, author login, draft flag, state.
  - `review_requests`: PR reference, reviewer GitHub login, `requested_at`, `resolved_at` (null while pending), `resolution` (`reviewed`, `removed`, `closed`, `draft`), and the originating webhook `delivery_id` (unique).
  - `reminders`: review request reference (unique), `sent_at`, Slack message timestamp.
  - `identity_mappings`: GitHub login (unique), Slack user ID, source (`auto` or `manual`).

## 6. Phased Requirements

Phase order: Phase 1 produces a verifiable working state with no Slack traffic. Phase 2 adds the reminders. Phase 3 adds deployment and operations.

### Phase 1: Review-request tracking (dry run)

**Goal:** The bot records every review request from GitHub webhooks and lists which requests have reached the threshold, without sending any Slack message.

**Requirements:**
1. Create a TypeScript project with Slack Bolt and a Postgres client. `package.json` defines the scripts `build`, `test`, `start`, `migrate`, and `dry-run`.
2. Create the tables `pull_requests`, `review_requests`, `reminders`, and `identity_mappings` as described in section 5.
3. Expose `POST /webhooks/github`. Verify the `X-Hub-Signature-256` header with HMAC SHA-256 against the webhook secret, and reject mismatches with HTTP 401 without writing to the database.
4. On `pull_request` with action `review_requested` for an individual reviewer, insert a `review_requests` row with `requested_at` set to the event time. Team review requests are ignored in v1 (assumption).
5. On `pull_request` with action `review_request_removed`, set `resolved_at` and `resolution = 'removed'` on the matching pending row.
6. On `pull_request_review` with action `submitted` from a requested reviewer, set `resolution = 'reviewed'` on that reviewer's pending row.
7. On `pull_request` with action `closed`, resolve all pending rows for that PR with `resolution = 'closed'`.
8. On `pull_request` with action `converted_to_draft`, resolve all pending rows for that PR with `resolution = 'draft'`.
9. Store the `X-GitHub-Delivery` header as `delivery_id`. A repeated delivery creates no new row.
10. Implement the working-time calculation as a pure function that excludes Saturday, Sunday, and times outside 09:00–18:00 in `TIMEZONE`. Cover it with unit tests.
11. Startup exits with a non-zero status and an error message containing `TIMEZONE` when that variable is missing.
12. `npm run dry-run` prints each pending review request whose working-time age is at least 480 minutes. Each line shows the PR URL, reviewer login, and age in working minutes. It sends no Slack messages.

**Acceptance criteria:**
- [ ] `npm test` exits 0, including a test that a request from Friday 17:00 to Monday 10:00 (same timezone) has 120 working minutes.
- [ ] Posting a signed `review_requested` fixture to `/webhooks/github` returns HTTP 200 and creates exactly 1 row in `review_requests`.
- [ ] Posting the same fixture twice with the same `X-GitHub-Delivery` value leaves exactly 1 row in `review_requests`.
- [ ] Posting the fixture with a wrong signature returns HTTP 401 and leaves 0 rows.
- [ ] With a fixed clock, a request 479 working minutes old is absent from `npm run dry-run` output, and a request 480 working minutes old is present. The command exits 0.
- [ ] Starting the app without `TIMEZONE` exits with a non-zero status and prints a message containing `TIMEZONE`.

### Phase 2: Slack reminders (requires Phase 1 tables and working-time function)

**Goal:** Each pending reviewer who reaches the threshold receives exactly one Slack DM per review request.

**Requirements:**
1. Implement a scheduler that evaluates pending review requests every `SCHEDULER_INTERVAL_SECONDS` seconds.
2. Acquire a Postgres advisory lock at the start of each scheduler run. If the lock is held, skip that run.
3. For each pending request whose working-time age is at least 480 minutes and that has no `reminders` row, resolve the reviewer's Slack user ID. Check `identity_mappings` first.
4. If no mapping exists, look up the Slack user by the GitHub account's verified email with `users.lookupByEmail`. Save a hit to `identity_mappings` with source `auto` (assumption).
5. If resolution fails, log one warning per run containing the repository, PR number, and GitHub login. Skip the request and write no `reminders` row (assumption).
6. Before sending, re-read the review request. If it is no longer pending, skip it.
7. Send the DM with `chat.postMessage` to the resolved Slack user ID. The text includes the repository, PR number, PR title, PR URL, and working hours waited (rounded down).
8. After a successful send, insert a `reminders` row with `sent_at` and the Slack message timestamp. The unique constraint on `review_request_id` prevents a second reminder.
9. If the Slack API returns an error, write no `reminders` row, log the error, and retry on the next run.
10. Keep the Slack WebClient's default rate-limit retry behavior. Do not disable it.
11. Provide `npm run map-user -- <github_login> <slack_user_id>`. It upserts `identity_mappings` with source `manual`, and a manual row overrides an automatic one.
12. Document the Slack scopes in the README (`chat:write`, `im:write`, `users:read`, `users:read.email`).

**Acceptance criteria:**
- [ ] With a mocked Slack client, a request at 480 working minutes with a mapped Slack ID gets exactly 1 `chat.postMessage` call across 2 scheduler runs.
- [ ] A request at 479 working minutes gets 0 `chat.postMessage` calls.
- [ ] A request whose review was submitted before the scheduler runs gets 0 `chat.postMessage` calls.
- [ ] When the mocked Slack client returns an error, no `reminders` row exists after that run; the next run sends 1 message and writes 1 row.
- [ ] A reviewer with no mapping and no email match gets 0 messages and produces 1 warning log line containing the GitHub login.
- [ ] After `npm run map-user -- alice U123`, the next scheduler run sends its message to `U123`.
- [ ] Two scheduler runs started at the same moment produce exactly 1 `chat.postMessage` call per request in an integration test.

### Phase 3: Deployment and operations (requires Phase 2)

**Goal:** The bot runs in the in-house Kubernetes cluster, shuts down cleanly, and can be observed from its logs.

**Requirements:**
1. Provide a multi-stage `Dockerfile` that runs as a non-root user and listens on port 3000 (assumption).
2. Provide Kubernetes manifests in `deploy/k8s/`: a Deployment with `replicas: 1`, a Service, a ConfigMap for non-secret settings, and a reference to a Secret for tokens.
3. Run migrations in a Kubernetes Job that completes before the Deployment rolls out (assumption).
4. Expose `GET /healthz`. It returns 200 when the database query succeeds and 503 when it fails.
5. Write structured JSON logs with the fields `level`, `event`, and, where applicable, `repo`, `pr_number`, `github_login`, `delivery_id`.
6. Logs never contain tokens, the webhook secret, or email addresses.
7. On SIGTERM, stop accepting webhooks and finish in-flight Slack sends within 10 seconds, then exit 0.
8. Run a daily cleanup that deletes resolved `review_requests` rows and their `reminders` rows older than 90 days (assumption).
9. The README lists the required environment variables, the GitHub App permissions and events, the Slack scopes, and how to run locally against a Postgres container.

**Acceptance criteria:**
- [ ] `docker build` exits 0, and `docker run` with test environment variables serves `GET /healthz` with HTTP 200.
- [ ] `kubectl apply --dry-run=client -f deploy/k8s/` exits 0.
- [ ] The Deployment manifest sets `replicas: 1`.
- [ ] Sending SIGTERM to the running process exits with status 0 within 10 seconds.
- [ ] After a test run that uses a known fake token, `grep` over the captured logs finds 0 matches for that token.
- [ ] The cleanup job deletes a request resolved 91 days ago and keeps one resolved 89 days ago.

## 7. Success Metrics

- **Median review wait:** The median of (`resolved_at` − `requested_at`) over `review_requests` with `resolution = 'reviewed'`, in calendar hours, is below 24 hours. Target from the user's stated goal.
- **Measurement window:** 30 days after go-live, compared with the 30 days before go-live as the baseline (assumption).
- **Duplicate reminders:** 0 reviewers receive more than one reminder for the same review request (assumption).

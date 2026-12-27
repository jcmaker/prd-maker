# PR Review Reminder Bot PRD

> **For AI agents:** This document is your implementation instruction. Where it is unclear, do not guess — ask the user. When a decision changes during implementation, update this document so it remains the source of truth (living document). Items marked (assumption) were not confirmed by the user — verify them before relying on them.
>
> **Decision records (ADRs):** From the first implementation step on, record each significant decision yourself; never ask the user to. Write one short numbered markdown file per decision in `docs/adr/` (or the project's existing ADR folder): context, decision, alternatives considered, consequences. A decision is significant if it overturns an (assumption) item, fills a gap here that would be costly to reverse (stack, data model, auth, hosting, external services), or departs from this document. Smaller choices get no ADR. An (assumption) confirmed as written gets none either; just remove its mark. If a decision changes this document, update it and link the ADR from the changed line.

## 1. Overview
A Slack bot that DMs a GitHub PR's requested reviewer once the review has been waiting longer than 8 working hours. Our team of 8 engineers waits too long for first reviews, which slows merges and leaves work sitting idle. The bot reduces that wait by putting a single, timely nudge in front of the reviewer who was asked, without requiring anyone to check a dashboard or chat channel.

## 2. Target Users & JTBD
- **Users:** One engineering team of 8 people in a single GitHub organization, all of whom have Slack accounts (assumption).
- **Recipients:** Requested reviewers of open, non-draft PRs in that organization.
- **Job to be done:** When I've been asked to review a PR, I want a timely reminder so that the PR does not sit unreviewed while the author waits.
- **Operator:** A team member who installs and maintains the bot on the in-house Kubernetes cluster.

## 3. Core Features (Scope)
Ordered by priority. Phase 1 contains features 1–4; feature 5 belongs to Phase 2.

1. **Receive review requests** — The service receives GitHub `pull_request` events (review requested, review removed, closed, merged) through a webhook and records the PR and its requested reviewers in Postgres.
2. **Detect stale reviews** — On a fixed schedule, the service finds requested reviews that have been waiting for at least 8 working hours and that have not yet been answered or reminded.
3. **DM the requested reviewer** — For each stale request, the service sends one Slack direct message to the matching Slack user, containing the PR title, the PR URL, and how long the review has been waiting.
4. **Map GitHub users to Slack users** — Each GitHub login is matched to a Slack user by email address. Unmatched users are logged and skipped.
5. **Operate on Kubernetes** — The service runs as a containerized deployment on the in-house cluster with health checks, externalized configuration, and secrets from Kubernetes.

## 4. Non-Goals (What We Will Not Do)
- In this version, the bot does not support multiple teams or multiple GitHub organizations.
- In this version, the bot does not provide a web dashboard.
- In this version, the bot does not support GitLab or any other code host.
- In this version, the bot does not escalate reminders to managers (assumption).
- In this version, the bot does not send reminders for draft PRs (assumption).
- In this version, the bot does not provide a Slack command to snooze or dismiss reminders (assumption).
- In this version, the bot does not support GitHub Enterprise Server (assumption).
- In this version, the bot does not ping anyone who was not formally requested as a reviewer; it does not infer reviewers from past activity or team membership.

## 5. Technical Constraints & Prior Decisions
- Language: TypeScript [DO NOT CHANGE].
- Slack integration: Slack Bolt framework [DO NOT CHANGE].
- Database: PostgreSQL [DO NOT CHANGE].
- Hosting: deployed to the team's in-house Kubernetes cluster [DO NOT CHANGE].
- Reviewer rule: only GitHub-requested reviewers are pinged, and only by direct message [DO NOT CHANGE].
- Waiting threshold: 8 working hours (not 24 hours) [DO NOT CHANGE].
- Event intake: GitHub webhooks, with the signature verified on every request (assumption). Rationale: real-time events; the cluster must accept inbound HTTPS from GitHub. If the cluster cannot accept inbound traffic, switch to scheduled polling of the GitHub API and record an ADR.
- Waiting clock: starts when the review request is recorded (assumption). The clock stops when the requested reviewer submits a review, the request is removed, or the PR is closed or merged (assumption).
- Working hours: Monday–Friday, 09:00–18:00, in the team's timezone, configurable through environment variables (assumption). Rationale: the team's timezone and hours were not specified; the defaults must be confirmed.
- Scheduler: the stale-review check runs every 15 minutes (assumption).
- Reminder limit: at most one DM per PR per reviewer, ever (assumption). Rationale: this is how we meet the "no duplicate pings" success criterion.
- User matching: GitHub login ↔ Slack user matched by email address (assumption). Rationale: requires no setup from the team. If emails differ across systems, switch to a manual `/link-github` command and record an ADR.
- Slack permissions: `chat:write`, `users:read`, `users:read.email` (assumption). Rationale: minimum needed to look up users by email and send DMs.
- Container image: built for the in-house Kubernetes cluster; the exact registry and manifest format are not specified (assumption).
- Data handled:
  - Pull requests: repository, PR number, title, URL, state, opened time, and review-request time (assumption).
  - Review requests: PR ID, requested reviewer GitHub login, status (pending, answered, cancelled), and time of each change (assumption).
  - User mapping: GitHub login, Slack user ID, email (assumption).
  - Reminder log: PR ID, reviewer, time sent, Slack message timestamp (assumption).

## 6. Phased Requirements

### Phase 1: Core reminder loop
**Goal:** A requested reviewer receives exactly one Slack DM after their review has waited 8 working hours, and nothing else is sent.

**Requirements:**
1. Expose `POST /webhooks/github` to receive GitHub `pull_request` events.
2. Verify the `X-Hub-Signature-256` header against the webhook secret; reject mismatches without storing anything.
3. On `review_requested`, insert the PR (if new) and a pending review request for each requested reviewer.
4. On `review_request_removed`, mark that reviewer's pending request as cancelled.
5. On `pull_request` `closed` (merged or not), cancel all pending requests for that PR.
6. When a `pull_request_review` event with state `submitted` arrives from a requested reviewer, mark that reviewer's pending request as answered.
7. Ignore events for draft PRs.
8. Create Postgres tables: `pull_requests`, `review_requests`, `user_mappings`, `reminders`.
9. Create a unique constraint on `reminders(review_request_id)` so a second reminder for the same request cannot be stored.
10. Compute working hours using the configured schedule (Mon–Fri 09:00–18:00 by default), skipping non-working time.
11. Run the stale-review check every 15 minutes.
12. For each pending request whose working-hour age is at least the threshold (8 by default), look up the reviewer's Slack user ID in `user_mappings`.
13. If a Slack user is found, send one DM via Slack Bolt and store a row in `reminders`.
14. If no Slack user is found, write a warning log containing the GitHub login and skip; do not throw.
15. Build the DM text from a template containing PR title, PR URL, and waiting time in working hours.
16. Populate `user_mappings` by matching GitHub user emails to Slack user emails at startup and on each run of the matching job (assumption).
17. Read the threshold, working hours, timezone, and webhook/Slack/database secrets from environment variables.

**Acceptance criteria:**
- [ ] A valid signed `review_requested` payload to `POST /webhooks/github` returns HTTP 200 and creates one `review_requests` row with status `pending`.
- [ ] A payload with an invalid `X-Hub-Signature-256` returns HTTP 401 and creates no rows.
- [ ] A request made Friday 17:00 is due at Monday 16:00 under the default schedule (1 working hour Friday + 7 working hours Monday).
- [ ] With the clock set to 7 working hours 59 minutes after the request, the stale-review check sends zero DMs.
- [ ] With the clock set to exactly 8 working hours after the request, the stale-review check sends exactly one DM to the reviewer's Slack user ID.
- [ ] Running the stale-review check twice after the threshold sends exactly one DM in total (verified by a test that asserts one `reminders` row and one Slack API call).
- [ ] A reviewer with no matching Slack user produces a warning log containing the GitHub login, sends no DM, and the process keeps running (exit code 0 in the test).
- [ ] After a `submitted` review from the requested reviewer, the stale-review check sends no DM for that request.
- [ ] After a PR is closed, the stale-review check sends no DM for that PR.
- [ ] A PR marked as draft produces no `review_requests` rows.
- [ ] The DM text contains the PR title, the PR URL, and a waiting time expressed in working hours.
- [ ] `npm test` exits with code 0.

**Phase 1 is runnable on its own:** start the service with a local Postgres and a test Slack workspace, send a signed sample webhook, advance the clock, and observe exactly one DM.

### Phase 2: Kubernetes deployment and operations (requires Phase 1's running service)
**Goal:** The Phase 1 service runs reliably on the in-house Kubernetes cluster and survives restarts without duplicate pings.

**Requirements:**
1. Provide Kubernetes manifests for a Deployment, a Service, and a ConfigMap for non-secret configuration.
2. Read the GitHub webhook secret, Slack bot token, and database URL from a Kubernetes Secret, never from the image or repository.
3. Expose `GET /healthz` returning HTTP 200 when the process and database connection are healthy.
4. Run database migrations through an `npm run migrate` script, invoked by a Kubernetes Job before rollout.
5. Write structured JSON logs to stdout, including the event type, PR ID, and reviewer login for each DM.
6. Preserve scheduler state in Postgres so a pod restart does not resend DMs (already covered by the unique constraint in Phase 1; verify it here).
7. Provide a README section describing how to create the GitHub webhook and the Slack app with the scopes listed in Section 5.

**Acceptance criteria:**
- [ ] `kubectl apply -f deploy/k8s/` creates a Deployment whose pod reaches `Ready` within 60 seconds.
- [ ] `GET /healthz` returns HTTP 200 on the deployed service and HTTP 503 when the database is unreachable.
- [ ] `npm run migrate` exits with code 0 against an empty database and is idempotent when run twice.
- [ ] Deleting the pod after a DM has been sent results in zero additional DMs for that request when the new pod runs.
- [ ] A repository-wide secret scan finds no GitHub, Slack, or database credentials in committed files.
- [ ] Every log line emitted during a DM send is valid JSON and contains `event`, `pr_id`, and `reviewer_login` fields.
- [ ] Changing `REMINDER_THRESHOLD_WORKING_HOURS` in the ConfigMap and restarting the pod changes the threshold used by the stale-review check.

## 7. Success Metrics
- The median time from review request to first review is below 24 hours, measured across the team. (assumption: the measurement window and data source were not defined; use GitHub review timestamps for the 4 weeks after launch)
- Zero duplicate reminders: no reviewer receives more than one DM for the same PR request. Verified by the database unique constraint and the acceptance tests in Phase 1.

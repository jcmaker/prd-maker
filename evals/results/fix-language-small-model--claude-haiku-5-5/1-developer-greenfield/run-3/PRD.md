# PR Review Reminder Slack Bot PRD

> **For AI agents:** This document is your implementation instruction. Where it is unclear, do not guess — ask the user. When a decision changes during implementation, update this document so it remains the source of truth (living document). Items marked `(assumption)` were not confirmed by the user — verify them before relying on them.
>
> **Decision records (ADRs):** From the first implementation step on, record each significant decision yourself; never ask the user to. Write one short numbered markdown file per decision in `docs/adr/` (or the project's existing ADR folder): context, decision, alternatives considered, consequences. A decision is significant if it overturns an `(assumption)` item, fills a gap here that would be costly to reverse (stack, data model, auth, hosting, external services), or departs from this document. Smaller choices get no ADR. An `(assumption)` confirmed as written gets none either; just remove its mark. If a decision changes this document, update it and link the ADR from the changed line.

## 1. Overview
GitHub pull requests often wait days for a first review because nobody notices them. This Slack bot watches open PRs in the team's GitHub organization and sends a Slack DM to each requested reviewer once their review request has waited 8 working hours. The goal is to bring the median wait for a first review below 24 hours, so authors are not blocked by PRs that sit idle.

## 2. Target Users & JTBD
- **Reviewers (primary):** the 8 engineers on one team. Situation: a PR has been requested from me and I have not looked at it yet. Job: be nudged in Slack so I review it without someone chasing me.
- **PR authors (indirect):** Situation: I open a PR and it is waiting. Job: have it reviewed within a day without manually pinging people.
- **Administrator (assumption):** one team member who deploys and maintains the bot on the Kubernetes cluster and fixes reviewer mappings.

## 3. Core Features (Scope)
1. **PR polling** — Every 15 minutes `(assumption)`, query GitHub for open PRs in the organization `(assumption)` and record each pending review request with its requested time.
2. **Working-hours wait timer** — Measure how long each review request has been pending, counting only working hours: Mon–Fri 09:00–18:00 in the configured team timezone `(assumption)`. Weekends do not count. A request becomes overdue at 8 working hours.
3. **Reviewer ping** — For each overdue request that has not been reviewed, send that reviewer one Slack DM with the PR title, repository, and link `(assumption: DM, not a channel post)`. Each reviewer receives at most one ping per PR `(assumption)`.
4. **Automatic reviewer mapping** — Map each GitHub login to a Slack user by matching email addresses `(assumption)`. Store the result in Postgres. Reviewers with no match are logged and skipped.
5. **Manual mapping override** (Phase 2) — Admins fix mappings in Slack with a slash command.

Features 1–4 form Phase 1. Feature 5 forms Phase 2 along with the Kubernetes deployment.

## 4. Non-Goals
- This version does not include a web dashboard.
- This version does not distribute the app through the Slack app directory and does not support multiple Slack workspaces.
- This version does not auto-assign reviewers. `(assumption)`
- This version does not approve or merge PRs from Slack. `(assumption)`
- This version does not send reminders for draft PRs. `(assumption)`
- This version does not provide quiet-hours or snooze settings. `(assumption)`
- This version does not provide analytics or reporting beyond logs. `(assumption)`

## 5. Technical Constraints & Prior Decisions
- **Language: TypeScript.** `[DO NOT CHANGE]` Stated by the user.
- **Slack framework: Slack Bolt.** `[DO NOT CHANGE]` Stated by the user.
- **Database: PostgreSQL.** `[DO NOT CHANGE]` Stated by the user.
- **Deployment target: the team's in-house Kubernetes cluster.** `[DO NOT CHANGE]` Stated by the user. Cluster details (namespace, ingress, registry) are not specified `(assumption: to be provided by the team during implementation)`.
- **Single Slack workspace, single GitHub organization.** Scope stated by the user for the workspace; the single organization is `(assumption)`.
- **Polling, not webhooks.** `(assumption)` Rationale: no public inbound endpoint is needed, and 8 engineers stay far below GitHub API rate limits at a 15-minute interval.
- **Slack Socket Mode, single process.** `(assumption)` Rationale: Slack Bolt in Socket Mode needs no public URL, which keeps the cluster ingress simple. The polling scheduler runs in the same process.
- **GitHub authentication via a GitHub App installation** with read access to pull requests and reviews `(assumption)`. Rationale: scoped, rotatable credentials for an organization bot.
- **Team timezone** is read from the `TEAM_TIMEZONE` environment variable as an IANA name (for example, `Asia/Seoul`). The value is not yet chosen `(assumption: must be set before deployment; the process refuses to start without it)`.
- **Data handled by the bot:**
  - PR records: repository, PR number, title, URL, author, opened time, state (open, merged, closed).
  - Review requests: PR, reviewer GitHub login, requested time, status (pending, reviewed, removed).
  - User mappings: GitHub login, Slack user ID, source (auto or manual).
  - Reminder log: PR, reviewer, sent time. Used to guarantee one ping per PR per reviewer.

## 6. Phased Requirements

### Phase 1: Detect waiting reviews and ping reviewers
**Goal:** Each reviewer whose review request has been pending 8 working hours receives exactly one Slack DM about that PR.

**Requirements:**
1. Create Postgres tables for PRs, review requests, user mappings, and reminders, applied by a single migration command.
2. Poll the GitHub API every 15 minutes `(assumption)` for open PRs in the configured organization.
3. Store or update each PR's title, URL, author, opened time, and state on every poll.
4. Store each pending review request with the reviewer's GitHub login and the time it was requested.
5. Mark a review request as reviewed when that reviewer submits any review on the PR.
6. Mark a review request as removed when GitHub reports that the reviewer was removed.
7. Mark a PR as closed when it is merged or closed, and send no further pings for it.
8. Compute elapsed working time from the requested time, counting only Mon–Fri 09:00–18:00 in `TEAM_TIMEZONE` `(assumption)`.
9. Treat a review request as overdue when its elapsed working time is 8 hours or more.
10. Count no time on Saturday or Sunday.
11. Refuse to start if `TEAM_TIMEZONE` is missing or is not a valid IANA timezone name.
12. For each GitHub login, look up the user's public email through the GitHub API and find the Slack user with that email `(assumption)`.
13. Store each successful match in user mappings with source = `auto`.
14. Log and skip reviewers with no Slack match. A missing match must not fail the poll.
15. For each overdue, unreviewed request with a Slack mapping, send one Slack DM containing the PR title, repository name, and link `(assumption: DM content)`.
16. Record every sent reminder in the reminders table with PR, reviewer, and sent time.
17. Never send a second reminder for the same PR and reviewer.
18. If a Slack send fails, retry up to 3 times with exponential backoff. If all retries fail, do not record a reminder so the next poll retries.
19. Log each poll run with the number of PRs scanned, reminders sent, and errors.
20. Run Slack Bolt in Socket Mode `(assumption)` in the same process as the polling scheduler.
21. Provide a dry-run mode, enabled by the `DRY_RUN=true` environment variable, that logs would-be reminders and sends nothing `(assumption)`.
22. Read credentials only from environment variables: Slack bot token, Slack app-level token, GitHub App ID, GitHub App private key, and `DATABASE_URL`.

**Acceptance criteria:**
- [ ] A unit test passes for a request made Friday 17:00 that becomes overdue Monday 16:00 in the configured timezone (1 working hour on Friday plus 7 on Monday).
- [ ] A unit test passes for a request made Saturday 10:00 that becomes overdue Monday 17:00 in the configured timezone.
- [ ] Starting the process with `TEAM_TIMEZONE` unset exits with a non-zero code and a message naming the variable.
- [ ] A fixture with a request pending 9 working hours and a mapped reviewer produces exactly one row in the reminders table after two consecutive poll runs.
- [ ] A fixture with a request reviewed by the reviewer produces zero reminders.
- [ ] A fixture with a merged or closed PR produces zero reminders.
- [ ] A reviewer with no Slack match produces a log entry, and the poll exits with code 0.
- [ ] When the Slack API fails 3 times for one reminder, the reminders table has zero rows for it; on the next successful poll it has exactly one row.
- [ ] `DRY_RUN=true` on the same fixture logs the reminder and leaves the reminders table empty.
- [ ] The migration command applied to an empty database exits with code 0 and creates the four tables.

### Phase 2: Manual mapping override and Kubernetes deployment
**Goal:** Admins can correct reviewer mappings from Slack, and the bot runs unattended on the in-house cluster.

**Requires:** Phase 1's tables, mapping logic, and reminder log.

**Requirements:**
1. Add the slash command `/reviewer-map <github-login> <@slack-user>` that sets a mapping with source = `manual`.
2. Add `/reviewer-map <github-login> --clear` that removes a manual mapping, so the next poll runs automatic matching again.
3. Automatic matching must never overwrite a manual mapping.
4. Any workspace member may use `/reviewer-map` `(assumption)`.
5. Reply to the command with an ephemeral message that confirms the result.
6. For an unknown GitHub login or Slack user, reply with a usage error within 3 seconds.
7. Build a container image from a Dockerfile using a current Node.js LTS base image `(assumption)`.
8. Deploy one replica as a Kubernetes Deployment, with manifests in `deploy/k8s/` `(assumption)`.
9. Supply all secrets through a Kubernetes Secret. No tokens or keys in the image or the repository.
10. Expose `GET /healthz` on port 3000 that returns 200 when the database is reachable and 503 otherwise `(assumption)`.
11. Read `DATABASE_URL` from the Kubernetes Secret.
12. Write logs to stdout as one JSON object per line.
13. After a pod restart, send no duplicate reminders, relying on the reminder log from Phase 1.

**Acceptance criteria:**
- [ ] `/reviewer-map alice @alice` replies with a confirmation, and the matching user mapping row has source = `manual`.
- [ ] After a manual mapping is set, a poll run leaves that row unchanged, verified by a test.
- [ ] `/reviewer-map` with an unknown Slack user replies with a usage error in under 3 seconds.
- [ ] `docker build .` exits with code 0.
- [ ] `kubectl apply --dry-run=server -f deploy/k8s/` exits with code 0.
- [ ] `curl -f http://<pod-ip>:3000/healthz` returns HTTP 200 while the database is up.
- [ ] After `kubectl delete pod` restarts the pod, the reminders table has zero duplicate rows for any PR and reviewer pair.

## 7. Success Metrics
- The median time from review request to first review, across the team's PRs, is below 24 hours. Measured from the review request and review tables over the 4 weeks after deployment `(assumption: measurement window)`.
- Zero PRs have a review request pending more than 8 working hours without a reminder row for that reviewer, checked weekly `(assumption: measures reminder coverage)`.

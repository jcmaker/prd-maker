# PR Review Reminder Bot PRD

> **For AI agents:** This document is your implementation instruction. Where it is unclear, do not guess — ask the user. When a decision changes during implementation, update this document so it remains the source of truth (living document). Items marked (assumption) were not confirmed by the user — verify them before relying on them.
>
> **Decision records (ADRs):** From the first implementation step on, record each significant decision yourself; never ask the user to. Write one short numbered markdown file per decision in `docs/adr/` (or the project's existing ADR folder): context, decision, alternatives considered, consequences. A decision is significant if it overturns an (assumption) item, fills a gap here that would be costly to reverse (stack, data model, auth, hosting, external services), or departs from this document. Smaller choices get no ADR. An (assumption) confirmed as written gets none either; just remove its mark. If a decision changes this document, update it and link the ADR from the changed line.

## 1. Overview

A Slack bot that watches GitHub pull requests and sends a direct message to each requested reviewer once a PR has waited more than 8 working hours without a review. Our 8-person engineering team currently lets review requests sit unnoticed, which slows merges. The goal is to cut the median time from review request to first review below 24 hours. Phase 2 adds a daily morning summary of waiting PRs to a team channel.

## 2. Target Users & JTBD

- **Users:** One engineering team of 8 people in one Slack workspace and one GitHub organization.
- **Reviewers (primary):** Engineers who have been requested as reviewers on a PR and want to know when a review is overdue, without checking GitHub manually.
- **PR authors:** Engineers who want their PRs reviewed within a working day.
- **Jobs to be done:** "When I am asked to review a PR, I want a reminder if I have not looked at it, so that no PR is forgotten." / "When a PR is waiting, I want the team to see it each morning, so that someone picks it up."

## 3. Core Features (Scope)

Ordered by priority. Phase 1 is built and shipped before Phase 2 starts.

1. **Reviewer DM reminders** — When a PR has an open review request that has waited more than 8 working hours, the bot sends a Slack DM to each requested reviewer who has not yet submitted a review. Reminders repeat every 24 hours, up to 3 reminders per request (assumption). Reminders stop when the reviewer reviews, the request is removed, the PR is merged, or the PR is closed.
2. **Morning channel summary** — Each working day at 09:00 in the team timezone (assumption), the bot posts to a configured Slack channel a list of open PRs that are waiting for review longer than 8 working hours, with the PR title, link, author, and requested reviewers.

## 4. Non-Goals (What We Are Not Building)

- In this version, we do not build a web dashboard for PR wait times.
- In this version, we do not support more than one Slack workspace or GitHub organization, and we do not support multiple teams with separate settings.
- In this version, we do not support GitLab, Bitbucket, or any code host other than GitHub.
- In this version, we do not provide Slack slash commands for changing settings or snoozing reminders (assumption).
- In this version, we do not auto-assign reviewers to PRs that have none (assumption).
- In this version, we do not escalate stale PRs to a manager or a second person (assumption).
- In this version, we do not send reminders for draft PRs (assumption).

## 5. Technical Constraints & Prior Decisions

- Language: TypeScript — [DO NOT CHANGE] (stated by the user).
- Slack integration: Slack Bolt for JavaScript/TypeScript — [DO NOT CHANGE] (stated by the user).
- Database: PostgreSQL — [DO NOT CHANGE] (stated by the user).
- Deployment: the team's in-house Kubernetes cluster — [DO NOT CHANGE] (stated by the user). Ship the app as a container image with Kubernetes manifests. Use a single replica unless a later decision says otherwise (assumption); scheduled jobs must not run twice when more than one replica exists.
- GitHub integration: a GitHub App that receives `pull_request` and `pull_request_review` webhooks, so the bot does not need to poll GitHub (assumption). A periodic reconciliation job may also run to catch missed webhooks (assumption).
- Working hours: Monday–Friday, 09:00–18:00 in the team's timezone. Holidays are not excluded (assumption).
- Slack connection mode: HTTP Events API endpoint or Socket Mode, decided by the implementer for the in-house cluster (assumption).
- Mapping users: GitHub login to Slack user ID. Use a mapping table that an admin can edit; automatic lookup by email is acceptable if the GitHub and Slack emails match (assumption).
- Data handled (data model constraints):
  - PR identifiers: GitHub repository, PR number, PR title, PR URL, author login, state (open, merged, closed), draft flag.
  - Review requests: requested reviewer GitHub login, request timestamp, whether a review was submitted.
  - Slack mapping: GitHub login to Slack user ID.
  - Reminder log: reviewer, PR, sent-at timestamp, reminder count.
  - Do not store PR code, diffs, or comment bodies (assumption).
- Secrets (GitHub App private key, Slack bot token, signing secrets, database credentials) are provided through Kubernetes Secrets and are never committed (assumption).

## 6. Phased Requirements

### Phase 1: Reviewer DM Reminders

**Goal:** A reviewer who has not reviewed a PR within 8 working hours receives a Slack DM, and the reminders stop once the review is done.

**Requirements:**
1. Create a Postgres schema with tables for pull requests, review requests, Slack user mappings, and reminders. Schema migrations are versioned and run at startup or as a separate step.
2. Receive GitHub `pull_request` and `pull_request_review` webhooks, verify the `X-Hub-Signature-256` header, and reject invalid signatures with HTTP 401.
3. When a review is requested, record the PR and the requested reviewer with the request timestamp.
4. When a review is submitted by a requested reviewer, mark that reviewer's request as reviewed.
5. When a PR is closed or merged, mark all its open requests as closed.
6. Ignore draft PRs (assumption).
7. Compute waiting time in working hours using the working-hours definition in section 5.
8. Every 15 minutes, find open review requests that have waited more than 8 working hours and have no reminder sent yet, and send one Slack DM to each such reviewer.
9. Send follow-up reminders every 24 working hours (assumption), up to 3 reminders per request (assumption).
10. Stop reminders for a request when the reviewer reviews, the request is removed, the PR is closed, or the PR is merged.
11. Map the GitHub login to a Slack user ID. If no mapping exists, log a warning and skip the DM without crashing.
12. The DM text includes the PR title, the PR URL, and how long it has been waiting.
13. Record every sent reminder in the reminder log with a timestamp.
14. Expose a `/healthz` endpoint that returns HTTP 200 when a test query to the database succeeds.
15. Provide a Dockerfile and Kubernetes manifests (Deployment, Service, and configuration via Secrets) for the in-house cluster.
16. Load the Slack and GitHub credentials, the database URL, and the working-hours timezone from environment variables.

**Acceptance criteria:**
- [ ] A test PR with a requested reviewer produces zero DMs before 8 working hours have passed, and exactly one DM after 8 working hours (verified with a fake clock in an automated test).
- [ ] The DM contains the PR title and the PR URL (verified by a test that inspects the Slack API call payload).
- [ ] A reviewer who submits a review before the 8-hour mark receives no DM (automated test).
- [ ] With the 24-working-hour interval, the reviewer receives reminders at 8, 32, and 56 working hours and none after that (automated test).
- [ ] Closing or merging the PR stops all reminders for that PR (automated test).
- [ ] A webhook request with an invalid `X-Hub-Signature-256` header returns HTTP 401 (automated test).
- [ ] A reviewer without a Slack mapping does not cause the process to exit, and a warning is logged (automated test).
- [ ] `GET /healthz` returns HTTP 200 when the database is reachable and HTTP 503 when it is not (automated test).
- [ ] The Docker image builds with `docker build .` and the Kubernetes manifests apply with `kubectl apply --dry-run=server` without errors.
- [ ] Deployed to the in-house cluster, one test PR's reviewer receives a DM within 15 minutes after the 8-working-hour mark (manual check).

### Phase 2: Morning Channel Summary (requires Phase 1's storage and PR data)

**Goal:** Every working morning, the team channel shows which PRs are still waiting for review.

**Requirements:**
1. Read the target channel ID from an environment variable.
2. Every working day at 09:00 in the team timezone, post one message to the target channel (assumption).
3. The message lists every open, non-draft PR with at least one unreviewed request that has waited more than 8 working hours.
4. Each list item shows the PR title (linked to the PR URL), the author, the requested reviewers who have not reviewed yet, and the waiting time in working hours.
5. Sort the list by waiting time, longest first.
6. If no PR is waiting, post a single message saying there are no PRs waiting for review (assumption).
7. Do not post the summary on weekends or on days when the bot has no working-hours schedule (assumption).
8. Record each posted summary in the database with its timestamp so that a restart does not post the same summary twice.
9. The summary job runs as part of the same process, and the replica rule in section 5 applies to it.

**Acceptance criteria:**
- [ ] With three waiting PRs, the summary lists all three sorted by waiting time, longest first (automated test).
- [ ] A PR that has been reviewed by all requested reviewers does not appear in the summary (automated test).
- [ ] Running the job twice for the same date posts only one message (automated test).
- [ ] No summary is posted on Saturday or Sunday (automated test with a fake clock).
- [ ] With no waiting PRs, the bot posts the "no PRs waiting" message (automated test).
- [ ] Deployed to the in-house cluster, the summary appears in the configured channel at 09:00 on the next working day (manual check).

## 7. Success Metrics

- The median time from review request to first review is below 24 hours, measured across the team's PRs over the first 4 weeks after Phase 1 launch (assumption) for the measurement window.
- The number of review requests that receive no review for more than 3 working days goes down (assumption); the baseline is measured during the 4 weeks before launch.

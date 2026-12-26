# PRD: PR Review Reminder Bot

## 1. Summary

A Slack bot that messages a reviewer when a GitHub pull request has been waiting for their review for more than 24 hours.

**Stack:** TypeScript (strict), Node.js 24, Slack Bolt, Postgres.

**Goal:** no review request sits unnoticed for more than a day, and nobody gets a reminder for a review they have already done.

### How it works

A single long-running process scans GitHub every 10 minutes. On each scan it:

1. Lists open, non-draft PRs and their outstanding review requests.
2. Works out how long each request has been waiting.
3. Sends one Slack message per recipient, covering all their newly overdue requests.
4. Records what it sent in Postgres, so each request is pinged only once.

GitHub is the source of truth for PR state. Postgres stores only what GitHub cannot tell us: account links and sent pings.

### Out of scope for v1

- GitHub webhooks, a public HTTP endpoint, or a web UI
- Repeat reminders, escalation, snoozing, or business-hours logic
- Per-repo or per-user settings
- More than one Slack workspace or GitHub App installation
- Suggesting or assigning reviewers

## 2. Decisions

The first four are product defaults that the owner may change. Implement them as written unless told otherwise.

| # | Decision | Reason |
|---|---|---|
| D1 | 24 hours is elapsed time, including nights and weekends. | Matches the request literally. The cost is that a Friday request can ping on Saturday. |
| D2 | One ping per review request, with no repeats. | Avoids nagging. A re-request starts a new clock and can ping again. |
| D3 | Pings are DMs. Team requests and unlinked reviewers go to one shared fallback channel. | Reaches the person directly, without silently dropping anyone. |
| D4 | Users link their own GitHub account with a slash command. | GitHub emails are often private, so automatic matching is unreliable. |
| D5 | Poll GitHub instead of receiving webhooks. | A 10-minute delay is negligible against 24 hours, and polling recovers from downtime by itself. |
| D6 | Use Slack Socket Mode. | With D5, the service needs no inbound network access. |

## 3. Behavior

### 3.1 Which requests are overdue

A review request is **outstanding** when all of these hold:

- The PR is open and not a draft.
- The repo is accessible to the GitHub App installation and is not archived.
- The reviewer is in the PR's current `reviewRequests`. GitHub removes a reviewer from this list when they submit a review or the request is withdrawn, so do not inspect reviews separately.
- The reviewer is a user or a team. Skip bots and mannequins.

`waiting_since` is the **latest** of:

- The most recent `ReviewRequestedEvent` for that specific reviewer. If none is found, use the PR's `createdAt`.
- The most recent `ReadyForReviewEvent`, if any.
- The most recent `ReopenedEvent`, if any.

A request is **overdue** when `now - waiting_since > REVIEW_THRESHOLD_HOURS`. Exactly 24 hours is not overdue.

New commits, comments, and reviews by other people do not reset the clock.

### 3.2 Where the ping goes

| Reviewer | Destination |
|---|---|
| User with a linked Slack account | DM to that user |
| User with no link | Fallback channel, naming their GitHub login |
| Team | Fallback channel, naming the team |

### 3.3 Message format

Group everything newly overdue for the same destination into one message, longest-waiting first. If there are more than 20 items, split into messages of at most 20.

DM:

> **2 pull requests are waiting for your review**
> • <link|acme/api #412: Add rate limiting> by octocat, waiting 1d 3h
> • <link|acme/web #98: Fix login redirect> by hubot, waiting 1d 0h

Fallback channel:

> **1 pull request is waiting for review**
> • <link|acme/api #415: Rotate keys> by octocat, waiting 1d 2h. Reviewer: `monalisa` (not linked; run `/pr-reminder link monalisa` to get DMs)

For teams, the suffix is `Reviewer: team acme/platform`, with no link hint.

- Escape `&`, `<`, and `>` in all GitHub-supplied text, so that a PR title cannot trigger `<!channel>` or inject a link.
- Truncate PR titles to 150 characters before escaping.
- Always set the top-level `text` field, which Slack uses for notifications.
- Disable link unfurling.

### 3.4 Slash command

All replies are ephemeral.

| Command | Result |
|---|---|
| `/pr-reminder link <github-login>` | Looks the login up on GitHub and stores the link. Accepts a leading `@`. Replaces the caller's previous link. |
| `/pr-reminder unlink` | Removes the caller's link. Succeeds even if there was none. |
| `/pr-reminder status` | Shows the caller's linked GitHub login, or says there is none. |
| Anything else | Shows usage. |

Errors for `link`:

- **Login not found, or not a user account:** say so and change nothing.
- **Login already linked to another Slack user:** refuse and change nothing. The current holder must unlink first.
- **GitHub or database failure:** ask the user to try again, and log the error.

Links are self-declared and ownership is not verified. This is accepted for an internal workspace: a false claim could expose PR titles and links, but not repo access.

## 4. Data model

```sql
CREATE TABLE user_links (
  slack_user_id  text PRIMARY KEY,
  github_user_id text NOT NULL UNIQUE,  -- GraphQL node ID; survives login renames
  github_login   text NOT NULL,         -- for display only
  created_at     timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE sent_pings (
  pr_id         text NOT NULL,          -- GraphQL node ID
  reviewer_id   text NOT NULL,          -- GraphQL node ID of the user or team
  waiting_since timestamptz NOT NULL,
  slack_channel text NOT NULL,          -- conversation the message was posted to
  sent_at       timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (pr_id, reviewer_id, waiting_since)
);
```

The `sent_pings` primary key implements D2: a re-request produces a new `waiting_since`, and therefore a new ping.

Use the same GraphQL node ID format everywhere. If the link command uses a REST lookup, store `node_id`, not the numeric `id`.

## 5. Integrations

### 5.1 GitHub

Authenticate as a GitHub App installation using `octokit`. The repos the bot watches are the ones the App is installed on; there is no separate repo list.

Permissions, all read-only: **Pull requests**, **Metadata**, and organization **Members** (needed to read team reviewers).

List repos with `GET /installation/repositories`, then run a query like this for each repo:

```graphql
query ($owner: String!, $name: String!, $cursor: String) {
  repository(owner: $owner, name: $name) {
    pullRequests(states: OPEN, first: 50, after: $cursor) {
      pageInfo { hasNextPage endCursor }
      nodes {
        id number title url isDraft createdAt
        author { login }
        reviewRequests(first: 100) {
          nodes {
            requestedReviewer {
              __typename
              ... on User { id login }
              ... on Team { id combinedSlug }
            }
          }
        }
        timelineItems(
          last: 100
          itemTypes: [REVIEW_REQUESTED_EVENT, READY_FOR_REVIEW_EVENT, REOPENED_EVENT]
        ) {
          nodes {
            __typename
            ... on ReviewRequestedEvent {
              createdAt
              requestedReviewer {
                ... on User { id }
                ... on Team { id }
              }
            }
            ... on ReadyForReviewEvent { createdAt }
            ... on ReopenedEvent { createdAt }
          }
        }
      }
    }
  }
}
```

- Paginate both repos and PRs.
- `author` is null for deleted accounts; display `ghost`.
- `requestedReviewer` can be null when the App cannot see it; log a warning and skip it.

### 5.2 Slack

Use Bolt in Socket Mode.

- **Bot scopes:** `chat:write`, `im:write`, `commands`
- **App-level token scope:** `connections:write`
- **DMs:** call `conversations.open` with the user ID, then `chat.postMessage` to the returned channel.
- The bot must be invited to the fallback channel.

Include a `slack-manifest.yml` so the Slack app can be created in one step.

### 5.3 Configuration

Validate all variables at startup. If any are missing or invalid, exit non-zero and name each one without printing its value.

| Variable | Required | Notes |
|---|---|---|
| `DATABASE_URL` | yes | |
| `SLACK_BOT_TOKEN` | yes | `xoxb-…` |
| `SLACK_APP_TOKEN` | yes | `xapp-…` |
| `SLACK_FALLBACK_CHANNEL_ID` | yes | Channel ID, not name |
| `GITHUB_APP_ID` | yes | |
| `GITHUB_APP_PRIVATE_KEY` | yes | PEM; accept literal `\n` as newlines |
| `GITHUB_INSTALLATION_ID` | yes | |
| `REVIEW_THRESHOLD_HOURS` | no | Default `24`; positive number |
| `SCAN_INTERVAL_MINUTES` | no | Default `10`; positive number |

## 6. Reliability

- **Scheduling:** scan at startup, then wait `SCAN_INTERVAL_MINUTES` after each scan finishes. Scans never overlap within a process.
- **Multiple instances:** hold a Postgres advisory lock for the whole scan, on a dedicated connection. If it is already taken, skip the scan.
- **Recording:** insert `sent_pings` rows only after Slack accepts the message containing them. A crash between the two can cause one duplicate message. This is accepted, because a duplicate is better than a missed reminder.
- **GitHub failure on one repo:** log it and continue with the others. If a repo fails partway through pagination, the pages already read may still be used.
- **Slack failure for one destination:** log it, record nothing for that message, and continue. The next scan retries it.
- **Rate limits:** respect `Retry-After` from both services. Use the retry support in the official clients rather than writing your own.
- **Scan failure:** a failed scan never crashes the process.
- **Shutdown:** on `SIGTERM` or `SIGINT`, stop scheduling, let the current scan finish for up to 30 seconds, then close Slack and Postgres.
- **Logging:** structured JSON to stdout. Log one summary per scan with repos scanned, repos failed, overdue requests found, messages sent, messages failed, and duration. Never log tokens, keys, or PR titles.

On first run, every request that is already overdue gets pinged. Grouping keeps this to roughly one message per person.

## 7. Implementation guidance

Suggested layout:

```
src/
  index.ts      startup, scheduling, shutdown
  config.ts     environment validation
  github.ts     GitHub client: fetch open PRs, look up a user
  overdue.ts    pure logic: PRs + now + threshold -> overdue requests
  messages.ts   pure logic: overdue requests -> Slack messages
  scan.ts       orchestrates one scan
  commands.ts   /pr-reminder handlers
  db.ts         queries
migrations/     SQL migrations
test/
```

- Keep `overdue.ts` and `messages.ts` free of I/O, and pass `now` in rather than reading the clock.
- Pass the GitHub client, Slack client, and database into `scan.ts` so that tests can use fakes.
- Use `pg` with plain parameterized SQL and no ORM. Use `node-pg-migrate` for migrations, `zod` for config, and `vitest` for tests.
- Provide npm scripts: `dev`, `build`, `start`, `migrate`, `test`, `typecheck`, `lint`.
- Check library APIs against the installed versions instead of relying on memory.

### Build order

Each step should end with `typecheck`, `lint`, and `test` passing.

1. **Foundation:** project setup, config validation, migrations, `docker-compose.yml` with Postgres, database queries.
2. **Core logic:** `overdue.ts` and `messages.ts`, with unit tests.
3. **GitHub:** the client, with pagination and response mapping tested against fixtures.
4. **Scan:** orchestration, deduplication, locking, and failure isolation, with integration tests.
5. **Slack:** slash command, Socket Mode startup, scheduling, and shutdown.
6. **Delivery:** `Dockerfile`, `slack-manifest.yml`, `.env.example`, and a README covering GitHub App setup, Slack app setup, and local running.

## 8. Acceptance criteria

Automate all of these. Use fakes for GitHub and Slack, and a real Postgres for anything that touches the database. Tests must not need real credentials.

**Overdue logic**

- [ ] AC1: A request waiting 24h 1m is overdue; one waiting exactly 24h is not.
- [ ] AC2: Draft PRs, bot reviewers, and null reviewers produce nothing.
- [ ] AC3: A PR opened 3 days ago whose reviewer was requested 2 hours ago is not overdue.
- [ ] AC4: A PR marked ready, or reopened, 2 hours ago is not overdue, even if review was requested 3 days ago.
- [ ] AC5: With two reviewers requested at different times, each has their own clock.
- [ ] AC6: If no matching request event exists, the PR's `createdAt` is used.

**Pinging**

- [ ] AC7: A linked reviewer with three newly overdue PRs gets one DM listing all three, longest-waiting first.
- [ ] AC8: An unlinked reviewer and a team both appear in the fallback channel, correctly labelled.
- [ ] AC9: A second scan with unchanged data sends nothing.
- [ ] AC10: A reviewer who is re-requested after being pinged is pinged again once the new request passes the threshold.
- [ ] AC11: 45 overdue items for one destination produce three messages, and every item appears exactly once.
- [ ] AC12: A PR titled `<!channel> & <https://evil.test|click>` renders as plain text.

**Failures**

- [ ] AC13: If one repo's fetch fails, overdue PRs in other repos are still pinged.
- [ ] AC14: If Slack rejects one destination, others still receive messages, and the failed one is retried on the next scan.
- [ ] AC15: While another connection holds the scan lock, a scan sends nothing and exits cleanly.
- [ ] AC16: Starting with missing config exits non-zero and names every missing variable.

**Slash command**

- [ ] AC17: `link`, `status`, and `unlink` work in sequence, and `link` accepts `@octocat`.
- [ ] AC18: Linking a nonexistent login, or one claimed by another Slack user, returns a clear error and changes nothing.
- [ ] AC19: Linking a second login replaces the caller's first.

**Manual check with real credentials (owner)**

- [ ] AC20: With `REVIEW_THRESHOLD_HOURS=0.01`, requesting a review on a test PR produces a DM within one scan interval of the threshold passing, and no second DM afterwards.

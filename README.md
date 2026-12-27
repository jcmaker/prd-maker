<div align="center">

[한국어](README.ko.md) · **English**

![prd-maker — say your idea, get a PRD any AI coding agent can execute](assets/banner-en.svg)

<br/>

[![CI](https://github.com/jcmaker/prd-maker/actions/workflows/ci.yml/badge.svg)](https://github.com/jcmaker/prd-maker/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-5ed6c4.svg?style=flat-square)](LICENSE)
![Version](https://img.shields.io/badge/version-0.3.1-8b7cf6.svg?style=flat-square)
![Works with](https://img.shields.io/badge/works%20with-Claude%20Code%20%C2%B7%20Codex-d97757.svg?style=flat-square)
![No dependencies](https://img.shields.io/badge/deps-stdlib%20only-3d4488.svg?style=flat-square)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](https://github.com/jcmaker/prd-maker/pulls)
[![Stars](https://img.shields.io/github/stars/jcmaker/prd-maker?style=flat-square)](https://github.com/jcmaker/prd-maker)

**Describe your idea and get a `PRD.md` that an AI coding agent can execute. A plugin for Claude Code and Codex.**

<br/>

![prd-maker demo as one chat: a bakery owner asks for something to keep track of regulars, prd-maker asks what the biggest problem is, the owner picks paper stamp cards, says &quot;I haven't decided that yet&quot; to one stamp for each purchase, prd-maker writes it down as (assumption), and the finished PRD.md appears as a card with a non-goal, a core feature marked (assumption), and a Phase 1 checkbox](assets/demo.gif)

</div>

prd-maker interviews you, then writes a PRD (product requirements document) from a template. **You do not need to know how to code.**

## Quick start

Install the plugin in Claude Code:

```
/plugin marketplace add jcmaker/prd-maker
/plugin install prd-maker@prd-maker
```

Then start Claude Code in an empty project directory and describe your idea:

```
/prd-maker I run a bakery. I want something to keep track of my regulars.
```

prd-maker asks you questions one at a time. Then it saves `PRD.md` in the current directory. To see the result, open [a full example](docs/examples/consumer-app.md).

For Codex, see [Install](#codex). For Cursor and other tools, see [Using it in other agents](#using-it-in-other-agents-codex--cursor).

---

## Table of contents

- [Quick start](#quick-start)
- [What is a PRD?](#what-is-a-prd)
- [Why it exists](#why-it-exists)
- [What makes an agent PRD different](#what-makes-an-agent-prd-different)
- [How it works](#how-it-works)
- [The adaptive interview](#the-adaptive-interview)
- [The PRD it produces](#the-prd-it-produces)
- [The structure linter](#the-structure-linter)
- [Reading the PRD as a human](#reading-the-prd-as-a-human)
- [Install](#install)
- [Usage](#usage)
- [Using it in other agents (Codex · Cursor)](#using-it-in-other-agents-codex--cursor)
- [A real example](#a-real-example)
- [Design philosophy](#design-philosophy)
- [FAQ](#faq)
- [Roadmap](#roadmap)
- [Contributors](#contributors)
- [License](#license)

---

## What is a PRD?

A PRD (product requirements document) is a short document that says what to build. It gives the answers before the work starts:

- **Why:** the problem you want to solve
- **Who:** the people who will use it
- **What:** the features, and how to check that they are done
- **What not:** the things this version does not include

A team uses a PRD so that everyone builds the same thing. An AI coding agent uses it for the same reason. It reads the PRD to learn what to build, so it has less to guess.

You do not need to know how to write a PRD. prd-maker asks you questions and writes it for you. To see one, open [a full example](docs/examples/consumer-app.md).

## Why it exists

**When an instruction is vague, a coding agent guesses.** Tell an agent "build a bookmark app". It then decides if the app has a login, where the data goes, and what to leave out. These guesses can be different from what you want.

A good PRD prevents these guesses. But a good PRD is hard to write:

- People who do not code cannot answer "what is your tech stack?" or "what is your data schema?"
- People who code can forget **explicit non-goals**, **machine-verifiable acceptance criteria**, or **phased scope**.
- You must first know *what to ask*.

prd-maker knows what to ask. You bring the idea.

## What makes an agent PRD different

A human reader can fill the gaps in a PRD. An agent can fill them incorrectly. An agent PRD thus needs three things:

| Principle | Why |
|---|---|
| **Explicit non-goals** | An agent does not read "not mentioned" as "excluded". **Write** "auth is out of scope". |
| **Machine-verifiable acceptance criteria** | You cannot test "fast". You can test "first screen within 3s". |
| **Phased scope** | An LLM follows instructions less reliably when it gets many at once. Phases keep each set of requirements small. |

The template requires all three. The linter checks that non-goals, phases, and criteria checkboxes are present. It cannot prove that a criterion is verifiable.

Each PRD starts with an **instruction header for agents**. The header tells the agent to do these things:

- Ask, and do not guess.
- Update the PRD when a decision changes.
- Record each significant decision as an ADR (architecture decision record) in `docs/adr/`.

## How it works

![How prd-maker works: 0 Listen to your idea, 1 Interview you about 8 elements in 10 questions or fewer, 2 Confirm a short summary with you, 3 Draft the 7-section PRD, and 4 Verify it, then you give PRD.md to any AI coding agent](assets/how-it-works-en.svg)

`SKILL.md` (45 lines) controls the steps. It loads each reference file only when a step needs it:

```
prd-maker/
├── skills/prd-maker/
│   ├── SKILL.md                  # controls steps 0 to 4 + edge cases
│   ├── references/
│   │   ├── interview-guide.md     # (step 1) level detection + 8-element coverage
│   │   ├── prd-template.md        # (step 3) 7-section structure + rules + skeleton
│   │   └── quality-rules.md       # (step 4) semantic review before delivery
│   └── scripts/
│       ├── validate_prd.py        # (step 4) structure linter
│       ├── prd_to_html.py         # PRD.md → one self-contained HTML file
│       └── test_*.py              # unit tests for the linter and the converter
├── skills/prd-to-html/
│   └── SKILL.md                  # runs the converter above
├── .claude-plugin/                # Claude Code plugin + marketplace
├── .codex-plugin/                 # Codex plugin manifest
└── .agents/plugins/               # Codex marketplace
```

There is one copy of each skill, in `skills/`. Each tool has only a small manifest. The references are separate because too many instructions at once make the result worse.

## The adaptive interview

The skill finds your **technical level** from your first message and changes its questions. If the level is not clear, it asks if you usually write code.

- **Developer track:** You name technologies, such as "in React" or "store in Postgres". The skill asks about the stack, the deployment, and existing code.
- **Non-developer track:** You use only product words, such as "an app kind of thing". The skill asks **no** stack or deployment questions. It asks questions such as "phone or computer?" It then selects technical defaults, and records them **with a reason** as `(assumption)`.

The track changes only *what the skill asks*. It does not change *what the PRD must contain*.

The interview covers **8 required elements**. The skill skips each element that your first message answers. It asks about the others in this order:

| # | Element | What it tells the agent |
|---|---|---|
| 1 | Problem | why you want to build it |
| 2 | Target user | who uses it, and in what situation |
| 3 | Core features (3–7) | what it does |
| 4 | Non-goals | what this version **excludes** (the skill proposes candidates) |
| 5 | Success criteria | what "done" means to you |
| 6 | Technical constraints | stack, deployment, data (the detail depends on the track) |
| 7 | Priority | what must work first (this sets the phase order) |
| 8 | Data/content | what information the product uses |

The interview has these rules:

- **One question per message.**
- **Multiple choice** when the options can be listed.
- **A limit of 10 questions.** The skill fills the other gaps with defaults marked `(assumption)`.
- **If you say "I don't know"**, the skill recommends one option with a reason. You answer yes or no.
- **No repeated questions** about what you already said.

## The PRD it produces

The output is **one `PRD.md`** with seven sections. It is **pure markdown** with no tool-specific syntax. You can give it to Claude Code, Cursor, Codex, or a different agent.

| Section | Content | Key rule |
|---|---|---|
| **1. Overview** | problem and goal in 2–3 sentences | must include the "why" |
| **2. Target users & JTBD** | who, when, and what they want to do | — |
| **3. Core features (scope)** | one paragraph per feature | in priority order |
| **4. Non-goals** | what this version does not do | written as statements, minimum 3 |
| **5. Technical constraints & prior decisions** | stack, deployment, data | non-developer defaults have a reason; fixed decisions have the tag `[DO NOT CHANGE]` |
| **6. Phased requirements** | goal, numbered requirements, acceptance criteria as checkboxes | each phase ends with something that runs |
| **7. Success metrics** | measurable form | `(assumption)` if you did not define one |

This header is at the top:

> **For AI agents:** This document is your implementation instruction. Where it is unclear, do not guess — ask the user. When a decision changes during implementation, update this document so it remains the source of truth (living document). Items marked `(assumption)` were not confirmed by the user — verify them before relying on them.
>
> **Decision records (ADRs):** From the first implementation step on, record each significant decision yourself; never ask the user to. Write one short numbered markdown file per decision in `docs/adr/` (or the project's existing ADR folder): context, decision, alternatives considered, consequences. A decision is significant if it overturns an `(assumption)` item, fills a gap here that would be costly to reverse (stack, data model, auth, hosting, external services), or departs from this document. Smaller choices get no ADR. An `(assumption)` confirmed as written gets none either; just remove its mark. If a decision changes this document, update it and link the ADR from the changed line.

## The structure linter

A script checks the structure, because a script gives the same result each time. The skill runs `validate_prd.py` on the saved draft before delivery. The linter does six checks:

1. The agent header (a blockquote) is present.
2. Sections `## 1.` to `## 7.` are present, once each, in order, and none is empty.
3. There are at least 3 non-goals.
4. Each phase has acceptance criteria as checkboxes.
5. Each phase has 1 to 50 requirements.
6. No template slot is unfilled in its template position (`# [Product Name] PRD`).

The linter also lists each `(가정)`/`(assumption)` item with its line number. It prints an `ADVISORY` for each of these:

- a phase with more than 30 requirements
- an acceptance criterion with a vague word ("fast") and nothing measurable
- a short slot word in a different position (`Hi [Name],`)
- a `TODO`, `TBD`, or `???` that stands alone

The last two can be text that you want. If so, keep them. An advisory does not change the exit code.

The structure checks work in any language. The slot and vague-word lists cover only Korean and English. The linter ignores text in code fences.

If a check fails, the skill corrects the draft and runs the linter again. After 3 failed attempts, it shows you the report and asks what to do. You and the LLM must still decide if a criterion is really verifiable.

You can also run the linter yourself, from the root of a clone:

```bash
python3 skills/prd-maker/scripts/validate_prd.py PRD.md
```

## Reading the PRD as a human

`PRD.md` is written for coding agents, but the project owner must understand it too. `/prd-to-html` converts it into one self-contained HTML file:

```
/prd-to-html
```

You can also run the converter on any UTF-8 markdown file, from the root of a clone:

```bash
python3 skills/prd-maker/scripts/prd_to_html.py PRD.md
```

The HTML shows the same facts in an order for human readers:

- a summary dashboard
- a panel of `(assumption)` items with their source lines
- the non-goals in a highlighted block
- one card for each phase
- a requirement index with anchors (`#p2-r4`) that you can link to

The HTML loads no external resources, so it works offline. It has print styles, so you can print it to PDF from a browser.

- **The HTML is a derived view.** The converter is a script, not an LLM. It does not add facts that are not in your markdown.
- **The markdown is the source of truth.** Edit `PRD.md`, not the HTML. The converter overwrites the HTML each time.

Other markdown files also convert. The dashboard shows only the parts that have data.

## Install

The linter and the HTML converter need Python 3.10 or later, and nothing else. On Windows, if `python3` is not found, type `python` instead.

### Claude Code

Add the marketplace and install the plugin:

```
/plugin marketplace add jcmaker/prd-maker
/plugin install prd-maker@prd-maker
```

Or use the terminal:

```bash
claude plugin marketplace add jcmaker/prd-maker
claude plugin install prd-maker@prd-maker
```

To develop with a local clone, add its directory as a marketplace. Your edits apply at the next session start or after `/reload-plugins`:

```bash
git clone https://github.com/jcmaker/prd-maker.git
claude plugin marketplace add ./prd-maker
claude plugin install prd-maker@prd-maker
```

The plugin is ready when `/prd-maker` is in your slash-command list. The full name, `/prd-maker:prd-maker`, also works.

### Codex

Add the marketplace and install the plugin:

```bash
codex plugin marketplace add jcmaker/prd-maker
codex plugin add prd-maker@prd-maker
```

Then type `$` or `/skills` in Codex and select `prd-maker`.

## Usage

Run the command in an empty project directory:

```
/prd-maker
```

To skip step 0, add your idea:

```
/prd-maker I want to build a bookmark-organizing app for my neighborhood running crew
```

You can also start with a problem you have:

```
/prd-maker I run a piano school. I want to see who has paid for lessons this month.
```

The skill saves `PRD.md` in the current directory. Review the `(assumption)` items first. Then give the PRD to an agent:

```
# in a fresh Claude Code session (or any other AI coding tool)
build this PRD
```

The PRD tells the agent to ask when something is unclear, and to verify `(assumption)` items.

To read the PRD as a web page, or to send it to a different person:

```
/prd-to-html
```

This writes `PRD.html` next to `PRD.md`. See [Reading the PRD as a human](#reading-the-prd-as-a-human).

## Using it in other agents (Codex · Cursor)

Both skills follow the **open Agent Skills standard**, so you can use them outside Claude Code. `prd-maker` writes a PRD. `prd-to-html` converts an existing PRD.

**Codex:** [Install the plugin](#codex). Codex then uses the same skill files and the same linter. You can select a skill, or describe what you want.

**Tools that support Agent Skills (Gemini CLI, Copilot, …):** Copy both folders in `skills/` into the skills directory of the tool. Keep them next to each other, because `prd-to-html` uses a script in `prd-maker`.

**Cursor and others:** You can also point an agent at the skill file:

1. Clone or download this repository.
2. Open your project in Cursor.
3. Give Cursor this prompt: **"Read `<path-to-this-repo>/skills/prd-maker/SKILL.md` and follow it to interview me, then produce `PRD.md` in this project."**
4. Answer the interview questions.

To convert an existing PRD, use this prompt: **"Read `<path-to-this-repo>/skills/prd-to-html/SKILL.md` and follow it on `PRD.md`."** You can also run the converter without an agent:

```bash
python3 <path-to-this-repo>/skills/prd-maker/scripts/prd_to_html.py PRD.md
```

## A real example

This interview started with: "I want to build a bookmark-organizing SaaS with Next.js and Supabase — save via a Chrome extension, manage tags on the web."

**Interview flow (developer track, 8 questions):**

```
Q1. What's driving this? What's the pain in organizing bookmarks today?
Q2. Any features to add? (folders, auto-tagging, thumbnails …)
Q3. Let's confirm what's out of scope. (payments / team sharing / other browsers …)
Q4. What would make you feel it's "done"?
Q5. How about auth? (given you may open it up, I'd suggest login from the start)
Q6. Where will it deploy? (Next.js → Vercel, extension → Chrome Web Store?)
Q7. If you build one thing first, which? (save pipeline vs web UI)
Q8. Let's confirm what to store per bookmark. (URL, title, description, favicon …)
```

**Excerpt from the produced PRD:**

```markdown
## 4. Non-Goals

- AI-based auto-tagging suggestions are not implemented in this version. (future candidate)
- Payments/paid plans are not implemented in this version.
- Team sharing/collaboration is not implemented in this version.
- Browsers other than Chrome are not supported in this version.
- Folder/collection-based classification is not implemented (tags cover it).

## 6. Phased Requirements

### Phase 1: Save pipeline (extension → DB)
**Goal:** bookmarks saved from the Chrome extension land correctly in Supabase.
**Acceptance criteria:**
- [ ] After login, extension icon → save button is reachable in 2 clicks.
- [ ] On save, one record with url, title, description, favicon_url appears in the bookmarks table.
- [ ] Re-saving the same URL updates the existing record instead of duplicating.
```

If a non-developer describes the same idea, the skill does not ask about the stack. It selects the technical defaults and marks them `(assumption)`.

### Full example PRD files

These files are complete examples. Their text is different from the excerpt above.

- [Bookmark Manager SaaS PRD (Developer Track)](docs/examples/bookmark-saas.md)
- [Habit Tracker Consumer App PRD (Non-Developer Track)](docs/examples/consumer-app.md)

## Design philosophy

prd-maker stays small, because a prompt with too many instructions gives worse results.

- **Judgment in markdown, determinism in code.** The interview, the writing, and the semantic review are instructions. The structure checks are a script.
- **It follows your language.** If you answer in Korean, you get a Korean PRD. A small model can mix some Korean into an English interview. The skill instructions are in English, with Korean examples.
- **It starts small.** prd-maker writes the PRD and converts it to HTML. It does not do research or write the code.

These articles give the reasons for this design:

- [Addy Osmani — How to write a good spec for AI agents](https://addyosmani.com/blog/good-spec/)
- [How to write PRDs for AI Coding Agents](https://medium.com/@haberlah/how-to-write-prds-for-ai-coding-agents-d60d72efb797)
- [Writing PRDs for AI Code Generation Tools in 2026](https://www.chatprd.ai/learn/prd-for-ai-codegen)
- [Anthropic — Equipping agents with Agent Skills](https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills)

## FAQ

**Can non-developers use it?**
Yes. Non-developers get product questions, not stack questions. The skill selects the technical defaults, gives a reason, and marks them `(assumption)`. You can review them later.

**Is it Claude Code only?**
No. It is also a Codex plugin, and other tools can use the skill files. See [Using it in other agents](#using-it-in-other-agents-codex--cursor). The PRD is pure markdown, so any AI coding tool can read it.

**Why the `(assumption)` marks?**
They separate what you confirmed from what the skill assumed. They show you and the agent what to check. The skill can miss a mark, so read the requirements and the acceptance criteria too. The skill marks each decision once, usually where it first appears. It does not mark details that you cannot see and that are cheap to change.

**What if there are too many or too few questions?**
The limit is 10 questions, but a model can sometimes ask one more. If your answers are short or you seem tired, the skill fills the gaps with defaults marked `(assumption)`. It then tells you that the PRD has many assumptions and needs a review.

**What if the idea is too big?**
An idea can have three or more independent subsystems, such as chat, payments, and analytics. The skill then proposes to build only the most important one first. If you want them all, it lists the others in Non-goals as "future version".

**Will it overwrite an existing `PRD.md`?**
No. It asks if you want a new file or an update of the existing file.

**Where can I get help?**
Ask your question or report a problem on [GitHub Issues](https://github.com/jcmaker/prd-maker/issues).

## Roadmap

These are candidates, not promises. User feedback decides what comes next:

- **Research before writing:** check similar products and technical feasibility with web search.
- **Implementation handoff:** make task lists and implementation prompts for each phase.
- **PRD update mode:** help to keep the PRD current during implementation.

## Contributors

<a href="https://github.com/jcmaker/prd-maker/graphs/contributors"><img src="https://contrib.rocks/image?repo=jcmaker/prd-maker" alt="Profile pictures of the prd-maker contributors"></a>

Thank you to everyone who contributes to prd-maker.

## License

MIT. You can use, change, and distribute it freely.

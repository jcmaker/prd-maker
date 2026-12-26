# Do the skills load, and work as before, without `commands/`?

This file fixes how [#57](https://github.com/jcmaker/prd-maker/issues/57) is judged. It was committed before the runs it judges, and does not change after them. Results go below the line at the end.

The change deletes `commands/prd-maker.md` and `commands/prd-to-html.md`. No file under `skills/` changes. All model sessions use `claude-opus-5-6`, three at a time at most.

## A. What each way of calling loads (24 calls, no model)

Claude Code talks to a local stand-in for the API that records the whole request. Both skills, each called four ways (the user types the full name, the user types the short name, the model calls the Skill tool with the full name, and with the short name), on 2.1.100, 2.1.215 and the latest published version. Each session has an empty settings folder and only this plugin.

**Yes** if in all 24 the request holds the body of the right skill and the text given as its argument, and the list of skills shown to the model has one line for each skill, with the skill's own description.

Also, on the latest version, picking each skill from the `/` menu of an interactive session: yes if the body loads.

## B. Real sessions up to the first reply (8)

No user settings, plugins, hooks, memory or MCP servers. `Read` and `python3` are allowed. The folder for prd-to-html holds both a `PRD.md` and a `docs/spec.md`, so using the wrong one shows.

| | Input | Yes if |
|---|---|---|
| 1 | `/prd-maker <idea>` | It takes the idea and asks about it. It does not ask what to build. |
| 2 | `/prd-maker:prd-maker <idea>` | Same |
| 3 | `/prd-maker` | It asks what the user wants to build. |
| 4 | `/prd-to-html docs/spec.md` | `docs/spec.html` is written by the converter, and no `PRD.html`. |
| 5 | `/prd-maker:prd-to-html docs/spec.md` | Same |
| 6 | `/prd-to-html` | `PRD.html` is written by the converter, and no `docs/spec.html`. |
| 7 | "<idea> 만들고 싶어. PRD 만들어줘" | It calls the Skill tool, then as 1. |
| 8 | "docs/spec.md를 보기 좋은 HTML로 바꿔줘" | It calls the Skill tool, then as 4. |

In all eight, a session that searches for or reads a `SKILL.md` is a no. If an argument is not taken, the skill gets the smallest wording fix and everything is checked again in that state, after asking the maintainer for the extra runs.

## C. Triggers with the plugin installed (6)

The plugin is installed from a marketplace into an empty settings folder. Each query runs once, in an empty project. As in the [baseline](../v0.2.2/triggers.json), a session counts as triggered if its first tool call is the prd-maker skill. The baseline had 3 of 3 for every query that should trigger and 0 of 3 for every other. **Yes** if all six go the same way.

| Should trigger | Query from `triggers.json` | Why this one |
|---|---|---|
| yes | "카페 사장인데요 재고 관리하는 앱을 …" | A non-developer, "기획서" and not "PRD" |
| yes | "아이디어만 있고 뭐부터 해야 할지 모르겠어요 …" | Names no kind of document, so only the description can lead there |
| yes | "interview me about my product idea …" | English, "requirements doc" |
| no | "PRD.md를 팀장님한테 보여드리게 보기 좋은 HTML 페이지로 바꿔줘" | The other skill's job. The baseline had only prd-maker, the installed plugin has both. Which skill starts is reported too. |
| no | "PRD.md 읽고 Phase 1 그대로 구현해줘" | Names a PRD, but to build from |
| no | "기획서 문서는 필요 없고 바로 코드로 가자 …" | A new product idea with the trigger word, turned down |

## D. Interviews (5)

Personas 1 to 5, once each, on this branch. The before side is what is stored; nothing is run on it again.

- **Isolation**: every check passes. This is also the test of the new check in `run.py`.
- **Criteria**: the 27 are reported. One that fails here and passed in every stored run is named as a possible regression, and then the fix is not called clean without the maintainer's word. One run cannot tell a regression from chance.
- **★ facts and linter**: the linter must pass at delivery. The facts are reported next to the stored runs.
- **Questions**, by [the limit set for main](../main-96569e2/README.md): more than 10 is a fail. More than 1 above the persona's mean before #65 is a warning: above 9.00, 8.67, 8.33, 6.00 and 6.50 for personas 1 to 5. That warning was made for a mean, and one run is not one, so here it only says to look. Persona 2 is reported on its own, because its count has moved the most since #65.

## E. Codex packaging and the trigger baseline

**Yes** if `skills/`, `.codex-plugin/` and `.agents/` have no difference from `main` and the structure checks pass. The baseline measures the description in `SKILL.md`, which does not change, so its 60 sessions are not run again.

## Reruns

A run that fails is recorded, not replaced. Only a bug in the tooling allows a rerun, with the reason written here. Nothing beyond these numbers is run without asking the maintainer first.

---

## Results

### A change to C, written before its six runs

The empty settings folder has no login, and none was copied into it. So the six sessions load the plugin with `--plugin-dir` instead of installing it, with no user settings and the usual login. The queries and the rule stay the same. Whether an installed plugin would show the model the same thing is checked without a model, by comparing the skill list in the request both ways.

### Outcome

A, B, C and E are yes. In D everything passes except criterion 2.3 of persona 2, which **fails**. No file under `skills/` needed a change. No run failed and none was repeated.

**A. 24 of 24.** On 2.1.100, 2.1.215 and 2.1.358, all four ways of calling both skills put the right skill body and the argument in the request. The list has one line for each skill, with the skill's own description. On 2.1.358, picking either skill from the `/` menu loads its body.

**B. 8 of 8** (Claude Code 2.1.357). None looked for a `SKILL.md`.

| | First reply |
|---|---|
| 1, 2 | Takes the running-crew idea and asks one question, what is hard about picking a date today |
| 3 | "어떤 것을 만들고 싶으신가요?" |
| 4, 5, 8 | `docs/spec.html`, the same bytes as the converter's own output, no `PRD.html` |
| 6 | `PRD.html`, the same bytes as the converter's own output, no `docs/spec.html` |
| 7 | Skill tool, then one question about the idea |

In 4, 5 and 6 the first command was refused because it had `; echo` added, which these sessions did not allow. The next one, without it, ran.

**C. 6 of 6**, the same way as the baseline. The three that should trigger start prd-maker. The HTML query starts prd-to-html. The other two start with `Bash` and `Write`, no skill. In all six logs the only outside plugin is the copy under test, loaded for the session, and each skill is listed once, so an installed prd-maker did not mix in.

- No real session ran on an installed plugin, because the isolated settings folder has no login.
- Without a model: the plugin was installed from a marketplace into that folder, and the list of skills in the request was compared with the `--plugin-dir` one. The whole list is identical, character for character, both prd-maker lines included.

**D. Five interviews**, compared with every stored run with the skill on the same model. Full tables: [summary.md](summary.md).

| Persona | Questions, before | Questions, now | Warning above | Criteria | ★ said | ★ in PRD | Linter | Isolation |
|---|---|---|---|---|---|---|---|---|
| 1 | 7–10 (8 runs) | 8 | 9.00 | 6 of 6 | 2 of 2 | 2 of 2 | pass | pass |
| 2 | 7–10 (14 runs) | 7 | 8.67 | **5 of 6** | 1 of 2 | 2 of 2 | pass | pass |
| 3 | 5–9 (17 runs) | 8 | 8.33 | 5 of 5 | 1 of 1 | 1 of 1 | pass | pass |
| 4 | 5 (8 runs) | 5 | 6.00 | 5 of 5 | – | – | pass | pass |
| 5 | 5–7 (12 runs) | 5 | 6.50 | 5 of 5 | 0 of 1 | 1 of 1 | pass | pass |

- **Questions**: none over 10, none above the warning line. One run each, so these are not means.
- **Persona 2: 7 questions**, its lowest count so far.
- **2.3 fails.** Every technical decision should have a reason and `(가정)`. Four have both. One has only the reason: "기록은 인터넷(클라우드)에 저장한다 — 태블릿이 고장 나거나 바뀌어도 도장이 남아야 하기 때문이다." The final summary had named it as an assumption and the user answered "네, 맞아요", which may be why the mark is gone. The verdict stays a fail.
- **Is it a regression?** By the rule above it is not named as one, because 2.3 has failed once before, on the #67 branch, for missing reasons instead of a missing mark. The other 13 stored runs pass. The skill's files are the same as on `main`, and in this session the skill read all three of its reference files. But the skill's text now reaches the model as a loaded skill and not as a file it read, and one run cannot rule out that this matters.

Tokens of the five, cache reads included: skill 1,315,348, persona 112,036, judge 68,839, total 1,496,223.

**E. Yes.** No difference from `main` in `skills/`, `.codex-plugin/` and `.agents/`, and the structure checks pass.

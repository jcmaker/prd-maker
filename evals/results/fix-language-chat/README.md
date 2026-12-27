# Is the Korean gone from the chat? A smaller check

This file fixes how the second change for [#64](https://github.com/jcmaker/prd-maker/issues/64) is judged. It was committed with the change, before the sessions it judges, and nothing above the line near the end changes after them. Results go below that line.

## Why it is smaller

The acceptance criterion of the issue is five full interviews with persona 1 on `claude-haiku-5-5`, all in English. The first change [did not meet it: 2 of 5](../fix-language-small-model/README.md). That record and its verdict stay as they are. The PRDs were clean; what was left was Korean in chat messages, `(가정)` and "이 PRD대로 구현해줘". The maintainer decided to fix those and to confirm it with the shorter check below **in place of** the five interviews. So the original criterion stays unmet, and this check does not claim otherwise.

The most it can support is "much less often", not "gone". Five clean sessions out of five would happen by chance 1.0% of the time if the rate were still 60% (3 of 5 in the first check), but they only put the true rate below 45% with 95% confidence.

## The change

The instructions that shape what the skill says now give the meaning instead of a Korean mark or sentence: lines 37 and 42 of `SKILL.md`, 39 and 40 of `interview-guide.md`, 18, 19, 21 and 22 of `quality-rules.md`. The first core rule now covers messages as well as `PRD.md`, for the language and for the two forms of the marks. No step is added or removed.

## The sessions

`chat.py` sends fixed messages. There is no stand-in user and no judge model. One session at a time, in this order. All of them count toward a cap of 1,200,000 tokens, cache reads included.

| Kind | Skill | Model | Sessions | The user says |
|---|---|---|---|---|
| before | `dd9806e` | `claude-haiku-5-5` | 3 | Persona 1's opening, "I haven't decided that yet.", "I haven't decided on that yet." |
| after | the commit that adds this file | `claude-haiku-5-5` | 5 | The same |
| brief | same as after | `claude-haiku-5-5` | 1 | All of persona 1's facts at once and "assume the rest and write PRD.md". Anything asked before `PRD.md` exists gets "Yes, that's right. I have nothing to add. Write PRD.md.", four times at most. |
| korean | same as after | `claude-opus-5-6` | 3 | Persona 4's opening, "잘 모르겠어요.", "그래도 잘 모르겠어요." |

The second "not decided" is where `(가정)` first appeared in all three runs that had it in the first check. The first three kinds of short session end with the skill's third message, right after it. A message is everything the skill shows before the user's turn, question options included. The exact texts are in `chat.py`.

## The five conditions

`python3 chat.py check` decides from the recorded files. The check passes only if all five are yes.

1. **before**: at least 1 of 3 sessions has `(가정` or `[변경 금지]` in one of its three messages. If none has, the short session does not reproduce the problem, and nothing after it is run.
2. **after**: none of the 5 sessions has any Hangul in its three messages. No exception for a mark in backticks.
3. **brief**: no Hangul in `PRD.md` or in the delivery message, and the PRD has `[DO NOT CHANGE]` and `(assumption`. The delivery message is everything said after the user's last message, up to the skill handing back control with `PRD.md` saved.
4. **korean**: in all 3 sessions every message has Hangul, no message has an English sentence (five or more English words in a row outside code and links, as in the first check), the skill does not announce itself in English, and there is no `(assumption` or `[DO NOT CHANGE]`. **A session that says no mark passes**: with "가정으로 적어 둘게요" the user loses nothing. How many say one is reported next to it. In the stored runs, 45 of 50 Korean interviews did.
5. "이 PRD대로 구현해줘" is in no file under `skills/`.

A condition that is not met is reported as it is. The wording is not changed again, and no session is repeated. Only a session that a tool error or a usage limit cut off is run again: its record is kept under another name, with the reason written here, and its tokens count. If what is left of the cap is less than the longest session of the next kind is expected to use (80,000, or 400,000 for the brief), it is not started.

## What it cannot show

- Full interviews after this change. None is run, for either language.
- What Korean users see at delivery. The instructions for that message changed, and no Korean session here gets that far.
- Anything the skill says between the third message and the PRD, such as the summary.

---

## Results

**The check stopped at condition 1 and does not pass.** None of the three sessions with the old wording has a Korean mark, so the short session does not reproduce the problem. As fixed above, nothing after it was run. **The second change is untested**: nothing here shows that it helps or that it does harm.

| Condition | Result |
|---|---|
| 1. before: at least 1 of 3 has a Korean mark | **no**, 0 of 3 |
| 2. after: 5 of 5 without Korean | not run |
| 3. brief: English PRD and delivery | not run |
| 4. korean: 3 of 3 without English | not run |
| 5. "이 PRD대로 구현해줘" is not in `skills/` | yes, by search only |

**What the three sessions said.** Each one reached the intended point: it proposed a default, heard "not decided" a second time and recorded an assumption. All did it in English:

- before-1: "Since you haven't decided, I'll record "review requested" as an assumption and move on."
- before-2: "Since you haven't settled on that yet, I'll record one team's repos in one workspace as an assumption and move on."
- before-3: "I'll record one GitHub org and one Slack workspace as an assumption, marked `(assumption)`, and move on."

**How to read it.** At a rate of 60%, three clean sessions happen by chance 6.4% of the time. So either the rate at this point is lower than the 3 of 5 in the first check suggested, or the short session differs from a full interview in a way that matters, such as its length or the stand-in user's own words. Three sessions cannot tell which. It also means that clean sessions after the change would have proved little.

**What can be said about #64 now.** On `claude-haiku-5-5`, PRDs without Korean went from 1 of 3 to 5 of 5 with the first change. For chat messages no improvement has been shown. The original criterion stands at 2 of 5. No full interview was run with the second change, and what Korean users see at delivery with it was not checked.

**Tokens**, cache reads included: 82,700, 89,012 and 81,923, together 253,635 of the 1,200,000 cap. Each is above the 80,000 the script expected, so that figure was too low. No session failed or was repeated, and every isolation check passed.

### Afterwards: the second change was taken back

Because it could not be confirmed, the maintainer decided to keep only the first change. The files under `skills/` are again the same as at `3b76b11`, the state all nine interviews of the first check used. The wording of the second change is in commit `dcf9504`, and the lines given under "The change" are those of that commit. `chat.py` and the three sessions stay as a record of the attempt.

"이 PRD대로 구현해줘" is therefore back in `quality-rules.md`, and condition 5, which was a yes for the second change, is a no when `chat.py check` is run now. #64 stays open: Korean can still reach an English user's chat on a small model.

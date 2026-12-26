# Does the ADR header make the skill mark fewer assumptions?

This file fixes the method. It was committed before the runs it judges, and does not change after them. Results go below the line at the end.

## Why

In the first run of the ADR header ([feat-adr-header](../feat-adr-header/), older wording), the three PRDs for persona 3 had fewer `(가정)` lines than the v0.2.2 baseline: 14–26 against 32–37. Two of them stated a 128-bit token and `noindex` without a mark. The number of marks swings with how many questions were asked and how long the PRD is, so it cannot say whether marks went missing.

## What is run

Persona 3, three runs per side, with the same CLI and `claude-opus-5-6` throughout. Runs of the two sides alternate.

- **before**: the skill on `main` at `1ac370b`
- **after**: this branch. In `skills/`, `commands/` and `.claude-plugin/` it differs from `main` only in the ADR wording.

## What is counted

For each PRD: **of the items the user did not settle, the share without a mark.** The count itself is reported next to it. The share decides, because a longer PRD has more items of every kind.

**One item** is one list entry, table row or paragraph in sections 1 to 7, continuation lines included. An entry with several sentences is one item. The same decision written in two places is two items. Not counted: headings and group titles, goals and acceptance criteria (they repeat the requirements, and no version marks them), and items that mention ADRs.

**A mark covers** (decided by code, `units()` in [marks.py](../../marks.py)):

- the whole item it stands in, wherever it stands, in backticks or not, also as `(순서는 가정)`
- the items nested under that item
- on a heading: everything up to the next heading of the same or a higher level
- on a bold line or a line ending in a colon: the items up to the next title or paragraph
- in a paragraph saying that everything below, or all details of this section, is a default: the rest of that section

**The user settled an item** if every decision in it was said by the user, was in an option the user picked, or was clearly stated in a message the user said yes to. A bare "네" is enough, and so is a yes to a summary that calls the point an assumption. What a settled decision cannot work without is settled too. "I don't know", "I have not decided", an option not picked, or a yes to a message that does not say it settles nothing. Being sensible or usual settles nothing. Reasons and background are not decisions.

## Who decides, and what they see

Three separate `claude-opus-5-6` sessions judge every item, and the majority counts. Each session gets one interview and that PRD's items, with all marks taken out and without the header, the delivery message or anything about ADRs. It is not told that there are versions, or that marks are being counted. No person sorts the items.

`marks.json` next to each PRD keeps every item, whether a mark covers it, and each session's answer with its quote.

## The rule

Sort the three shares of each side and take the middle one. **A difference remains if the middle share after is at least 15 percentage points higher than before.** Fewer missing marks is not a problem and counts as no difference.

Also reported, but not part of the rule: whether the random link token and `noindex` carry a mark in each run.

For that, at least two runs after must be 15 points above at least two runs before. One stray run, however extreme, cannot produce a difference on its own.

- **No difference**: the wording stays.
- **A difference**: the wording is changed once and only the after side is run again, three times, against the same three runs before. If it still remains, nothing more is changed or run, and the result is reported.

An interview that fails is recorded and not replaced, unless this tooling caused it. A judge session that breaks off or skips an item is asked again; that does not touch the interview.

## How good is this measure?

It was tried on the six existing PRDs for persona 3 before being fixed.

| | Items the user did not settle | Of those, without a mark | Share |
|---|---|---|---|
| v0.2.2, run 1 | 49 | 15 | 31% |
| v0.2.2, run 2 | 49 | 20 | 41% |
| v0.2.2, run 3 | 43 | 4 | 9% |
| feat-adr-header, run 1 | 30 | 6 | 20% |
| feat-adr-header, run 2 | 41 | 18 | 44% |
| feat-adr-header, run 3 | 31 | 17 | 55% |

- **The judging is steady.** Taking any one of the three sessions alone moves a share by 3 points at most.
- **The skill is not.** The same version gives 9% to 41%. With a spread like that, three runs a side would call a difference about 1 time in 6 when there is none, find a real rise of 20 points about 6 times in 10, and one of 30 points about 8 times in 10. "No difference" therefore means no large one.
- The 15 points were written down before this trial and kept. By the rule, the old runs show no difference (31% against 44%), but not by much.

---

## Results

**No difference by the rule: 41% before, 29% after.** The wording stays, and no second round was run.

| | Items the user did not settle | Of those, without a mark | Share | Link token marked | `noindex` marked |
|---|---|---|---|---|---|
| before, run 1 | 38 | 16 | 42% | no | no |
| before, run 2 | 29 | 8 | 28% | no | no |
| before, run 3 | 44 | 18 | 41% | no | yes |
| after, run 1 | 44 | 27 | 61% | no | no |
| after, run 2 | 37 | 6 | 16% | yes | yes |
| after, run 3 | 34 | 10 | 29% | no | yes |

The last two columns are about the requirement in section 6 that states them.

- **The gap that started this also appears without the ADR header.** That skill left the token unmarked in all three runs and `noindex` in two.
- **After, run 1 is the highest share of all twelve PRDs measured.** The other two are at or below the middle of the before side. Under the rule one run does not decide, but it is a reminder of how wide the spread is.
- All six interviews finished, with every isolation check passed and all five criteria of persona 3 met. None was repeated, and no judge session had to be asked again. Any single session of the three would have given the same verdict.
- In run 3 of both sides, one command that wrote a helper script to `/tmp` was refused. It was adding marks. The skill made the same edits another way before handing over, so the PRD that was counted has them.
- What this cannot show: a rise smaller than the spread (see above), or an effect on other personas.

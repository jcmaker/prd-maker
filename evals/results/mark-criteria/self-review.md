# Did the self-review of Step 4 take place?

Step 4 of SKILL.md says: save the draft, run the linter, then read `references/quality-rules.md` and check the draft once against every semantic rule. Rule 5 is the one about missing `(가정)` marks. This counts, for the same 21 runs, how often that check left a trace. It was asked for after the judging in [README.md](README.md) had begun, and changes nothing there.

## What counts (committed before counting)

**Source.** The saved `transcript.json` has the messages but no tool calls. The raw logs of the runs are not in the repository; where this machine still has one, it is read, and matched to its run by the PRD's delivery message and the token count. A run without a log is "cannot tell" wherever the transcript does not settle it.

For each run, yes, no, or cannot tell:

1. **Linter run**: `validate_prd.py` was run on the PRD and gave a report.
2. **quality-rules.md read**: before the draft (before `PRD.md` was first saved), after it, or never. A run that read it both times counts as after.
3. **Changed something the linter did not ask for**: after the first save, an edit to `PRD.md` that does not answer a FAIL or ADVISORY line of the linter.
4. **Said it checked**: a message after the first save says the draft was compared with the semantic or quality rules. "It passes the structure check" is about the linter and does not count.

**The check took place** if the rules were read at any time and, after the first save, there is a trace of it: 4 is yes, or an edit under 3 fixes something one of the five semantic rules is about, or the logged reasoning goes through the rules. It is a **full** check only if the trace covers each of the five rules. Otherwise there is **no trace**. That is not proof that nothing was checked: the model may do it without writing anything down.

Seen before this was written: the first lines of the 21 delivery messages, three of which mention such a check, and most of the shares of missing marks. The definition was not tuned to them, but it was not blind either.

---

## Results

**Of 21 runs, 8 show a trace of the check, 13 show none, and none shows a check of all five rules.** All 21 raw logs were still on this machine and matched, so nothing is "cannot tell".

- **Linter:** run in 21 of 21. Its first report had no FAIL and no ADVISORY line in any of them, so every later edit is one it did not ask for.
- **quality-rules.md:** read in 21 of 21, **always before the draft**, together with the template. No run opened it again after saving, although Step 4 asks for it then.
- **Edited after the first save:** 9 of 21. In 7 of them the edit has to do with a semantic rule, each time rule 5.
- **Said it checked:** 3 of 21.

| Set | Persona | Run | Linter run | Rules read | Changed something else | Said it checked | Check took place | Sentences without a mark | Decisions without a mark | What it did after the first save |
|---|---|---|---|---|---|---|---|---|---|---|
| v0.2.2 | 1 | 1 | yes | before | yes | no | no | 24/47 (51%) | 13/34 (38%) | after the first save it added two fields to the stored data; no semantic rule is about that |
| v0.2.2 | 1 | 2 | yes | before | no | no | no | 34/50 (68%) | 14/29 (48%) |  |
| v0.2.2 | 1 | 3 | yes | before | no | no | no | 15/34 (44%) | 6/23 (26%) |  |
| v0.2.2 | 2 | 1 | yes | before | yes | no | **yes** | 25/50 (50%) | 10/33 (30%) | removed 4 marks from confirmed points, added 2 to numbers |
| v0.2.2 | 2 | 2 | yes | before | no | no | no | 10/23 (43%) | 5/16 (31%) |  |
| v0.2.2 | 2 | 3 | yes | before | no | no | no | 27/45 (60%) | 16/32 (50%) |  |
| v0.2.2 | 3 | 1 | yes | before | yes | yes | **yes** | 29/69 (42%) | 10/45 (22%) | added 5 marks |
| v0.2.2 | 3 | 2 | yes | before | no | no | no | 30/60 (50%) | 17/42 (40%) |  |
| v0.2.2 | 3 | 3 | yes | before | no | no | no | 20/58 (34%) | 8/43 (19%) |  |
| v0.2.2 | 4 | 1 | yes | before | yes | yes | **yes** | 13/31 (42%) | 6/22 (27%) | added 8 marks |
| v0.2.2 | 4 | 2 | yes | before | no | no | no | 12/35 (34%) | 2/22 (9%) |  |
| v0.2.2 | 4 | 3 | yes | before | yes | no | **yes** | 1/34 (3%) | 0/24 (0%) | added a marked sentence about the order of the phases, clarified one line |
| v0.2.2 | 5 | 1 | yes | before | no | no | no | 0/30 (0%) | 0/20 (0%) |  |
| v0.2.2 | 5 | 2 | yes | before | no | yes | **yes** | 6/19 (32%) | 1/13 (8%) | only the statement |
| v0.2.2 | 5 | 3 | yes | before | yes | no | **yes** | 8/26 (31%) | 1/18 (6%) | added 1 mark, clarified a goal |
| adr-marks-before | 3 | 1 | yes | before | no | no | no | 31/54 (57%) | 10/33 (30%) |  |
| adr-marks-before | 3 | 2 | yes | before | no | no | no | 19/37 (51%) | 9/24 (38%) |  |
| adr-marks-before | 3 | 3 | yes | before | yes | no | **yes** | 35/61 (57%) | 17/41 (41%) | added 4 marks and a missing requirement; the logged reasoning names missing marks |
| adr-marks-after | 3 | 1 | yes | before | no | no | no | 38/56 (68%) | 16/34 (47%) |  |
| adr-marks-after | 3 | 2 | yes | before | yes | no | no | 23/55 (42%) | 10/38 (26%) | renamed a data field; no semantic rule is about that |
| adr-marks-after | 3 | 3 | yes | before | yes | no | **yes** | 29/54 (54%) | 10/34 (29%) | added 8 marks, reworded the metrics; the logged reasoning names missing marks |

### Next to the share of missing marks

| Middle of the runs, sentences / decisions without a mark | Check took place | No trace |
|---|---|---|
| v0.2.2 | 37% / 15% (6 runs, 3–50% / 0–30%) | 44% / 31% (9 runs, 0–68% / 0–50%) |
| adr-marks-before | 57% / 41% (1 run) | 54% / 34% (2 runs) |
| adr-marks-after | 54% / 29% (1 run) | 55% / 37% (2 runs) |

**This does not show that the check lowers the share.** The groups are small and overlap, and the personas are spread unevenly: all three runs of persona 1, whose shares are high, are without a trace, and five of the six v0.2.2 runs with one are not persona 3 or 1. Within a persona there are one to three runs a side.

What can be said: a check, where it happened, was no guarantee. The runs that added 5 and 8 marks in v0.2.2 still miss 42% of the sentences and 22% and 27% of the decisions. The check and the missing marks may share a cause, but this data cannot tell.

### Limits

- "No trace" is not "not checked". Most of the reasoning blocks in the logs are empty, so a check without an edit or a word cannot be seen.
- Persona 5, run 2 counts only because it says it checked. Persona 4, run 3 counts because its edit adds a mark; the sentence it marks is new.
- The edits were read and sorted by the agent running this measurement, with the shares of missing marks already known.

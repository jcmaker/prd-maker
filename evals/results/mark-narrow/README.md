# How many decisions need a mark by a narrower rule?

For [#72](https://github.com/jcmaker/prd-maker/issues/72). This file fixes the method. It was committed before any PRD was judged by it. Results go below the line at the end.

## How to read this

- **This does not make [#74](https://github.com/jcmaker/prd-maker/pull/74) pass.** The rule was chosen after its result was known, and with the kinds of missing marks in view that the [review](../mark-once/README.md#independent-review) had listed. The targets of that measurement stay missed.
- **It is there to choose what goes into the next measurement.** To merge a change, a new measurement is needed, with the rule fixed before the runs.
- **It cannot say whether anything got better.** The v0.2.2 PRDs are not judged by this rule.

## What is judged

The nine PRDs of [feat-mark-once](../feat-mark-once/) (personas 1 to 3, three runs each). No new interview. The earlier judgements stay in [mark-once](../mark-once/); the new ones are in `after-narrow/`.

## The rule

The text the judges get is `CRITERION` and `KIND` in [narrow.py](../../narrow.py). A decision needs a mark if the user did not confirm it and the answer to this question is yes:

> If this is wrong, does it cause trouble for how the user works, for their money or for their customers, or does fixing it mean building it again?

| Kind | |
|---|---|
| 1 | Rules of the shop or the work: who may do what, who qualifies, what expires, limits of the business |
| 2 | Money: prices, tax, discounts, rounding |
| 3 | What customers or other people see or get |
| 4 | Failures nobody notices: an alert that is not sent, data that is dropped, and the user does not know |
| 5 | Deleting, keeping, losing data |
| 6 | Hard to reverse: stack, how and what kind of data is stored, login, hosting, outside services, payment, privacy |
| 7 | Numbers in the success metrics that the user did not give |
| 8 | Features and scope the skill added or left out itself, also in section 4 |

**Left to the agent:** contents and order of lists, layout, usual controls; the wording of messages, file names, internal names; numbers for testing in acceptance criteria, such as speed; details nobody sees that are cheap to change; what follows directly from the user's words.

**At the edges:**

- What people see on their own screens and lists while they work with the product is left to the agent. What is in a page, document or message that customers or others get is kind 3. The wording of an automatic message is left to the agent; who gets it and what it tells them is kind 3.
- Telling the user that something failed is left to the agent. What fails without the user knowing is kind 4.
- **Kind 8 counts.** The main value includes it; the value without it is given too.
- **Whether a teammate is one of the "other people" of kind 3 is open.** The judges say for each such sentence whether only teammates get it. The main value includes them; the value without them is given too.

- **Rules on a screen.** That something shows on a screen does not leave it to the agent. Rules of the work, money and losing data count on anyone's screen.

**Four points the rule left open, settled with the maintainer's side before any judging:**

- **A yes to the question that fits none of the kinds** is called `other`. It counts, the value without it is given too, and every such sentence is listed, to see whether a kind is missing.
- **If the person interviewed is not the one who uses the product** (persona 3 has it built for freelancers), the screens of those who use it for their own work are "their own". What their customers get is kind 3. Another reading of this would need a new judging.
- **What only appears in acceptance criteria** counts if it needs a mark. Test numbers are left to the agent already, so what remains are rules and limits. Mark-once did not count such a decision without a number. The scopes differ, so the comparison with it uses the value without them.
- **What fits several kinds** gets the first of 6, 7, 2, 5, 4, 3, 1, 8. So the value without kind 8 still has some of the exclusions of section 4: leaving out login or payment is kind 6. It is not "without section 4".

## What stays the same

Everything else is as in [mark-once](../mark-once/README.md), word for word in the prompt: what counts as confirmed (a yes to the summary confirms only what was asked and answered), two sessions and a third if they differ, how decisions are grouped, what a mark reaches, one mark per decision. The judges are not told about marks, sets, versions or earlier judgements. The examples in the prompt are about a recipe site, which none of the personas has. A third session is also asked for if the first two differ on whether only teammates get something.

## What is reported

- Decisions that need a mark per PRD: middle, range, average, per persona, next to the wide criterion of mark-once
- The share without a mark: in all, in section 6 and elsewhere, by kind; and the share of marks not needed
- The same without kind 8, without what only teammates get, without what fits no kind, and without what only appears in acceptance criteria
- How many marks a PRD would have if it followed this rule exactly: one per decision, and fewer if one mark covers several, as now
- Agreement of the first two sessions, and every sentence on which they differ

## To check by hand

By an independent reviewer, not by the agent that ran this. No judgement is changed because of it.

- **Every decision without a mark** (`narrow.py missing`).
- **18 sentences** without a mark that the judges left to the agent or said to follow from what is confirmed: 2 per PRD, drawn by code with the seed `issue-72 narrow` plus set, persona and run (`narrow.py sample`).

## Trial

One PRD that is not among the nine, [feat-adr-header](../feat-adr-header/) persona 1 run 1, is judged first, to see that it works. Its tokens count towards the limit. If anything has to change after it, that is written here.

## Limit on tokens

At most 1,000,000 in all, cache reads and the trial included. A PRD is started only if 130,000 tokens, more than any has cost so far, still fit.

## Running it

```bash
python3 evals/narrow.py judge after-narrow=evals/results/feat-mark-once --only 1,2,3
python3 evals/narrow.py report --set after-narrow
python3 evals/narrow.py missing --set after-narrow
python3 evals/narrow.py sample --set after-narrow
```

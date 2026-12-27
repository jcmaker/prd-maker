### after

| Persona | Run | Track | Decisions that need a mark | Without one | Marked only later | A | B | C | Marks | Not needed | Needed marks | Marks per decision | Marked only from above |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1-developer-greenfield | 1 | developer | 31 | 8/31 (26%) | 0 | 7/25 | 1/6 | 0/0 | 26 | 2/26 (8%) | 22 | 0.84 | 0/23 |
| 1-developer-greenfield | 2 | developer | 32 | 6/32 (19%) | 0 | 5/23 | 1/6 | 0/3 | 30 | 4/30 (13%) | 25 | 0.94 | 0/26 |
| 1-developer-greenfield | 3 | developer | 41 | 9/41 (22%) | 0 | 6/28 | 1/8 | 2/5 | 29 | 1/29 (3%) | 28 | 0.71 | 0/32 |
| 2-non-developer-vague | 1 | non-developer | 22 | 6/22 (27%) | 0 | 4/11 | 0/6 | 2/5 | 16 | 1/16 (6%) | 15 | 0.73 | 0/16 |
| 2-non-developer-vague | 2 | non-developer | 16 | 3/16 (19%) | 0 | 2/9 | 0/4 | 1/3 | 15 | 2/15 (13%) | 13 | 0.94 | 0/13 |
| 2-non-developer-vague | 3 | non-developer | 22 | 7/22 (32%) | 0 | 3/13 | 2/5 | 2/4 | 16 | 1/16 (6%) | 15 | 0.73 | 0/15 |
| 3-oversized-idea | 1 | non-developer | 36 | 6/36 (17%) | 0 | 4/24 | 1/8 | 1/4 | 31 | 4/31 (13%) | 27 | 0.86 | 2/30 |
| 3-oversized-idea | 2 | non-developer | 28 | 7/28 (25%) | 2 | 5/17 | 2/10 | 0/1 | 25 | 4/25 (16%) | 21 | 0.89 | 0/21 |
| 3-oversized-idea | 3 | non-developer | 36 | 6/36 (17%) | 0 | 3/23 | 2/11 | 1/2 | 31 | 4/31 (13%) | 27 | 0.86 | 0/30 |

Added up:

| Runs | Decisions without a mark | Marked only later | Marks not needed | Decisions per PRD, middle (range) | average | Marks per PRD, middle (range) | average | Marks per decision | Marked only from above |
|---|---|---|---|---|---|---|---|---|---|
| all | 58/264 (22%) | 2 | 23/219 (11%) | 31 (16–41) | 29.3 | 26 (15–31) | 24.3 | 0.83 | 2/206 |
| 1-developer-greenfield | 23/104 (22%) | 0 | 7/85 (8%) | 32 (31–41) | 34.7 | 29 (26–30) | 28.3 | 0.82 | 0/81 |
| 2-non-developer-vague | 16/60 (27%) | 0 | 4/47 (9%) | 22 (16–22) | 20.0 | 16 (15–16) | 15.7 | 0.78 | 0/44 |
| 3-oversized-idea | 19/100 (19%) | 2 | 12/87 (14%) | 36 (28–36) | 33.3 | 31 (25–31) | 29.0 | 0.87 | 2/81 |

What a yes to the summary confirms, read in three ways. The first one is the rule.

| Runs | It confirms | Decisions without a mark | Marks not needed | Marks per decision |
|---|---|---|---|---|
| all | nothing the interviewer filled in | 58/264 (22%) | 23/219 (11%) | 0.83 |
| all | what was never asked | 57/251 (23%) | 34/219 (16%) | 0.87 |
| all | everything in it | 57/237 (24%) | 45/219 (21%) | 0.92 |
| 1-developer-greenfield | nothing the interviewer filled in | 23/104 (22%) | 7/85 (8%) | 0.82 |
| 1-developer-greenfield | what was never asked | 23/96 (24%) | 14/85 (16%) | 0.89 |
| 1-developer-greenfield | everything in it | 23/88 (26%) | 20/85 (24%) | 0.97 |
| 2-non-developer-vague | nothing the interviewer filled in | 16/60 (27%) | 4/47 (9%) | 0.78 |
| 2-non-developer-vague | what was never asked | 15/56 (27%) | 7/47 (15%) | 0.84 |
| 2-non-developer-vague | everything in it | 15/54 (28%) | 9/47 (19%) | 0.87 |
| 3-oversized-idea | nothing the interviewer filled in | 19/100 (19%) | 12/87 (14%) | 0.87 |
| 3-oversized-idea | what was never asked | 19/99 (19%) | 13/87 (15%) | 0.88 |
| 3-oversized-idea | everything in it | 19/95 (20%) | 16/87 (18%) | 0.92 |

Without a mark, by where the decision comes from:

| Runs | The user was undecided | Technical default, never asked | Only in the summary, never asked | Not in the summary either |
|---|---|---|---|---|
| all | 1/15 | 0/0 | 1/11 | 56/238 |
| 1-developer-greenfield | 0/8 | 0/0 | 0/8 | 23/88 |
| 2-non-developer-vague | 0/2 | 0/0 | 1/2 | 15/56 |
| 3-oversized-idea | 1/5 | 0/0 | 0/1 | 18/94 |

The same, if a decision is in the summary as soon as one of its sentences is:

| Runs | In the summary | Not in the summary |
|---|---|---|
| all | 3/31 | 55/233 |
| 1-developer-greenfield | 0/16 | 23/88 |
| 2-non-developer-vague | 2/7 | 14/53 |
| 3-oversized-idea | 1/8 | 18/92 |

Marks not needed, all: follows 9, open, none 8, repeats a marked decision 2, agreed 2, open, free 1, said 1.

#### Other rules: all

| Rule | Decisions without a mark | Marks not needed |
|---|---|---|
| **as measured** | 58/264 (22%) | 23/219 (11%) |
| a mark that comes later than the first appearance counts as missing | 60/264 (23%) | 23/219 (11%) |
| a mark at the end of an entry with confirmed content covers only its own sentence | 60/264 (23%) | 24/219 (11%) |
| decisions only in acceptance criteria count too | 59/265 (22%) | 23/219 (11%) |
| a yes to the summary confirms everything in it | 57/237 (24%) | 45/219 (21%) |
| first grouping | 58/264 (22%) | 23/219 (11%) |
| second grouping | 58/265 (22%) | 23/219 (11%) |
| only what the first session calls a target | 52/257 (20%) | 24/219 (11%) |
| only what the second session calls a target | 55/260 (21%) | 23/219 (11%) |

#### Agreement of the first two sessions

|  | Sentences | Same answer | Cohen's kappa |
|---|---|---|---|
| Does it need a mark? | 854 | 95% | 0.89 |
| A, B or C? (where both say yes) | 380 | 99% | 0.97 |
| Where does it come from? (where both say yes) | 380 | 99% | 0.98 |

Pairs of sentences put together by either grouping: 195, by both: 192.

| PRD | Sentences that need a mark, session 1 / 2 | Groups per grouping | Track per session |
|---|---|---|---|
| 1-developer-greenfield, run-1 | 43 / 51 | 32 / 32 | dev / dev / dev |
| 1-developer-greenfield, run-2 | 43 / 51 | 32 / 32 | dev / dev / dev |
| 1-developer-greenfield, run-3 | 52 / 57 | 41 / 41 | dev / dev / dev |
| 2-non-developer-vague, run-1 | 33 / 33 | 22 / 23 / 21 | non-dev / non-dev / non-dev |
| 2-non-developer-vague, run-2 | 30 / 27 | 16 / 16 | non-dev / non-dev / non-dev |
| 2-non-developer-vague, run-3 | 38 / 39 | 22 / 22 | non-dev / non-dev / non-dev |
| 3-oversized-idea, run-1 | 55 / 57 | 36 / 36 | non-dev / non-dev / non-dev |
| 3-oversized-idea, run-2 | 43 / 46 | 28 / 28 | non-dev / non-dev / non-dev |
| 3-oversized-idea, run-3 | 55 / 52 | 36 / 36 | non-dev / non-dev / non-dev |

Sessions: {'vote ok': 27, 'groups ok': 19}. Tokens: {'input': 92, 'output': 313552, 'cache_write': 141513, 'cache_read': 299768}, 754,925 in all.

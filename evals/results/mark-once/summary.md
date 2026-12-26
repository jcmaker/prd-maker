### v0.2.2-answered

| Persona | Run | Track | Decisions that need a mark | Without one | Marked only later | A | B | C | Marks | Not needed | Needed marks | Marks per decision | Marked only from above |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1-developer-greenfield | 1 | developer | 34 | 10/34 (29%) | 0 | 7/25 | 1/5 | 2/4 | 25 | 1/25 (4%) | 24 | 0.74 | 0/24 |
| 1-developer-greenfield | 2 | developer | 30 | 10/30 (33%) | 0 | 7/21 | 0/4 | 3/5 | 21 | 3/21 (14%) | 18 | 0.70 | 0/20 |
| 1-developer-greenfield | 3 | developer | 23 | 7/23 (30%) | 0 | 4/19 | 2/2 | 1/2 | 23 | 7/23 (30%) | 16 | 1.00 | 0/16 |
| 2-non-developer-vague | 1 | non-developer | 24 | 6/24 (25%) | 0 | 5/13 | 0/6 | 1/5 | 24 | 7/24 (29%) | 17 | 1.00 | 0/18 |
| 2-non-developer-vague | 2 | non-developer | 20 | 1/20 (5%) | 2 | 0/10 | 0/8 | 1/2 | 23 | 5/23 (22%) | 18 | 1.15 | 0/19 |
| 2-non-developer-vague | 3 | non-developer | 26 | 9/26 (35%) | 0 | 5/13 | 0/7 | 4/6 | 15 | 0/15 (0%) | 15 | 0.58 | 0/17 |
| 3-oversized-idea | 1 | non-developer | 41 | 8/41 (20%) | 0 | 3/23 | 5/14 | 0/4 | 36 | 6/36 (17%) | 30 | 0.88 | 0/33 |
| 3-oversized-idea | 2 | non-developer | 37 | 7/37 (19%) | 0 | 3/22 | 2/12 | 2/3 | 32 | 6/32 (19%) | 26 | 0.86 | 0/30 |
| 3-oversized-idea | 3 | non-developer | 39 | 6/39 (15%) | 1 | 3/24 | 1/12 | 2/3 | 37 | 8/37 (22%) | 29 | 0.95 | 3/33 |
| 4-terse-fatigued | 1 | non-developer | 23 | 2/23 (9%) | 0 | 1/13 | 0/6 | 1/4 | 26 | 5/26 (19%) | 21 | 1.13 | 0/21 |
| 4-terse-fatigued | 2 | non-developer | 25 | 1/25 (4%) | 0 | 0/18 | 0/4 | 1/3 | 23 | 5/23 (22%) | 18 | 0.92 | 7/24 |
| 4-terse-fatigued | 3 | non-developer | 27 | 0/27 (0%) | 0 | 0/18 | 0/5 | 0/4 | 44 | 17/44 (39%) | 27 | 1.63 | 1/27 |
| 5-existing-codebase | 1 | developer | 31 | 1/31 (3%) | 0 | 0/23 | 1/5 | 0/3 | 19 | 3/19 (16%) | 16 | 0.61 | 15/30 |
| 5-existing-codebase | 2 | developer | 20 | 0/20 (0%) | 1 | 0/15 | 0/5 | 0/0 | 29 | 9/29 (31%) | 20 | 1.45 | 0/20 |
| 5-existing-codebase | 3 | developer | 17 | 1/17 (6%) | 0 | 0/11 | 1/6 | 0/0 | 30 | 14/30 (47%) | 16 | 1.76 | 0/16 |

Added up:

| Runs | Decisions without a mark | Marked only later | Marks not needed | Decisions per PRD, middle (range) | average | Marks per PRD, middle (range) | average | Marks per decision | Marked only from above |
|---|---|---|---|---|---|---|---|---|---|
| all | 69/417 (17%) | 4 | 96/407 (24%) | 26 (17–41) | 27.8 | 25 (15–44) | 27.1 | 0.98 | 26/348 |
| personas 1 to 3 | 64/274 (23%) | 3 | 43/236 (18%) | 30 (20–41) | 30.4 | 24 (15–37) | 26.2 | 0.86 | 3/210 |
| 1-developer-greenfield | 27/87 (31%) | 0 | 11/69 (16%) | 30 (23–34) | 29.0 | 23 (21–25) | 23.0 | 0.79 | 0/60 |
| 2-non-developer-vague | 16/70 (23%) | 2 | 12/62 (19%) | 24 (20–26) | 23.3 | 23 (15–24) | 20.7 | 0.89 | 0/54 |
| 3-oversized-idea | 21/117 (18%) | 1 | 20/105 (19%) | 39 (37–41) | 39.0 | 36 (32–37) | 35.0 | 0.90 | 3/96 |
| 4-terse-fatigued | 3/75 (4%) | 0 | 27/93 (29%) | 25 (23–27) | 25.0 | 26 (23–44) | 31.0 | 1.24 | 8/72 |
| 5-existing-codebase | 2/68 (3%) | 1 | 26/78 (33%) | 20 (17–31) | 22.7 | 29 (19–30) | 26.0 | 1.15 | 15/66 |

What a yes to the summary confirms, read in three ways. The first one is the rule.

| Runs | It confirms | Decisions without a mark | Marks not needed | Marks per decision |
|---|---|---|---|---|
| all | nothing the interviewer filled in | 69/417 (17%) | 96/407 (24%) | 0.98 |
| all | what was never asked | 53/378 (14%) | 118/407 (29%) | 1.08 |
| all | everything in it | 47/334 (14%) | 155/407 (38%) | 1.22 |
| personas 1 to 3 | nothing the interviewer filled in | 64/274 (23%) | 43/236 (18%) | 0.86 |
| personas 1 to 3 | what was never asked | 50/255 (20%) | 47/236 (20%) | 0.93 |
| personas 1 to 3 | everything in it | 44/233 (19%) | 62/236 (26%) | 1.01 |
| 1-developer-greenfield | nothing the interviewer filled in | 27/87 (31%) | 11/69 (16%) | 0.79 |
| 1-developer-greenfield | what was never asked | 22/79 (28%) | 14/69 (20%) | 0.87 |
| 1-developer-greenfield | everything in it | 21/72 (29%) | 20/69 (29%) | 0.96 |
| 2-non-developer-vague | nothing the interviewer filled in | 16/70 (23%) | 12/62 (19%) | 0.89 |
| 2-non-developer-vague | what was never asked | 13/66 (20%) | 13/62 (21%) | 0.94 |
| 2-non-developer-vague | everything in it | 10/55 (18%) | 21/62 (34%) | 1.13 |
| 3-oversized-idea | nothing the interviewer filled in | 21/117 (18%) | 20/105 (19%) | 0.90 |
| 3-oversized-idea | what was never asked | 15/110 (14%) | 20/105 (19%) | 0.95 |
| 3-oversized-idea | everything in it | 13/106 (12%) | 21/105 (20%) | 0.99 |
| 4-terse-fatigued | nothing the interviewer filled in | 3/75 (4%) | 27/93 (29%) | 1.24 |
| 4-terse-fatigued | what was never asked | 3/65 (5%) | 37/93 (40%) | 1.43 |
| 4-terse-fatigued | everything in it | 3/57 (5%) | 45/93 (48%) | 1.63 |
| 5-existing-codebase | nothing the interviewer filled in | 2/68 (3%) | 26/78 (33%) | 1.15 |
| 5-existing-codebase | what was never asked | 0/58 (0%) | 34/78 (44%) | 1.34 |
| 5-existing-codebase | everything in it | 0/44 (0%) | 48/78 (62%) | 1.77 |

Without a mark, by where the decision comes from:

| Runs | The user was undecided | Technical default, never asked | Only in the summary, never asked | Not in the summary either |
|---|---|---|---|---|
| all | 6/48 | 1/2 | 15/37 | 47/330 |
| personas 1 to 3 | 6/24 | 1/1 | 13/17 | 44/232 |
| 1-developer-greenfield | 1/8 | 0/0 | 5/8 | 21/71 |
| 2-non-developer-vague | 3/12 | 0/0 | 2/2 | 11/56 |
| 3-oversized-idea | 2/4 | 1/1 | 6/7 | 12/105 |
| 4-terse-fatigued | 0/8 | 0/1 | 0/10 | 3/56 |
| 5-existing-codebase | 0/16 | 0/0 | 2/10 | 0/42 |

The same, if a decision is in the summary as soon as one of its sentences is:

| Runs | In the summary | Not in the summary |
|---|---|---|
| all | 25/101 | 44/316 |
| personas 1 to 3 | 23/50 | 41/224 |
| 1-developer-greenfield | 6/17 | 21/70 |
| 2-non-developer-vague | 8/18 | 8/52 |
| 3-oversized-idea | 9/15 | 12/102 |
| 4-terse-fatigued | 0/23 | 3/52 |
| 5-existing-codebase | 2/28 | 0/40 |

Marks not needed, all: open, free 45, repeats a marked decision 28, follows 10, open, none 5, none 5, agreed 3.

Marks not needed, personas 1 to 3: open, free 24, repeats a marked decision 10, follows 4, none 2, agreed 2, open, none 1.

#### Other rules: all

| Rule | Decisions without a mark | Marks not needed |
|---|---|---|
| **as measured** | 69/417 (17%) | 96/407 (24%) |
| a mark that comes later than the first appearance counts as missing | 73/417 (18%) | 96/407 (24%) |
| a mark at the end of an entry with confirmed content covers only its own sentence | 75/417 (18%) | 101/407 (25%) |
| decisions only in acceptance criteria count too | 70/419 (17%) | 96/407 (24%) |
| a yes to the summary confirms everything in it | 47/334 (14%) | 155/407 (38%) |
| first grouping | 70/418 (17%) | 96/407 (24%) |
| second grouping | 69/415 (17%) | 95/407 (23%) |
| only what the first session calls a target | 68/413 (16%) | 98/407 (24%) |
| only what the second session calls a target | 69/414 (17%) | 98/407 (24%) |

#### Other rules: personas 1 to 3

| Rule | Decisions without a mark | Marks not needed |
|---|---|---|
| **as measured** | 64/274 (23%) | 43/236 (18%) |
| a mark that comes later than the first appearance counts as missing | 67/274 (24%) | 43/236 (18%) |
| a mark at the end of an entry with confirmed content covers only its own sentence | 69/274 (25%) | 47/236 (20%) |
| decisions only in acceptance criteria count too | 65/275 (24%) | 43/236 (18%) |
| a yes to the summary confirms everything in it | 44/233 (19%) | 62/236 (26%) |
| first grouping | 64/274 (23%) | 43/236 (18%) |
| second grouping | 64/272 (24%) | 43/236 (18%) |
| only what the first session calls a target | 63/272 (23%) | 43/236 (18%) |
| only what the second session calls a target | 64/272 (24%) | 45/236 (19%) |

#### Agreement of the first two sessions

|  | Sentences | Same answer | Cohen's kappa |
|---|---|---|---|
| Does it need a mark? | 1368 | 98% | 0.95 |
| A, B or C? (where both say yes) | 659 | 99% | 0.98 |
| Where does it come from? (where both say yes) | 659 | 98% | 0.95 |

Pairs of sentences put together by either grouping: 433, by both: 380.

| PRD | Sentences that need a mark, session 1 / 2 | Groups per grouping | Track per session |
|---|---|---|---|
| 1-developer-greenfield, run-1 | 50 / 51 | 34 / 34 | dev / dev / dev |
| 1-developer-greenfield, run-2 | 48 / 49 | 30 / 30 | dev / dev / dev |
| 1-developer-greenfield, run-3 | 44 / 42 | 23 / 23 | dev / dev / dev |
| 2-non-developer-vague, run-1 | 41 / 41 | 24 / 24 | non-dev / non-dev |
| 2-non-developer-vague, run-2 | 33 / 32 | 21 / 20 / 22 | non-dev / non-dev / non-dev |
| 2-non-developer-vague, run-3 | 39 / 39 | 25 / 26 / 25 | non-dev / non-dev |
| 3-oversized-idea, run-1 | 61 / 58 | 41 / 42 / 41 | non-dev / non-dev / non-dev |
| 3-oversized-idea, run-2 | 65 / 67 | 37 / 37 | non-dev / non-dev / non-dev |
| 3-oversized-idea, run-3 | 60 / 61 | 40 / 37 / 40 | non-dev / non-dev / non-dev |
| 4-terse-fatigued, run-1 | 38 / 39 | 24 / 23 / 23 | non-dev / non-dev / non-dev |
| 4-terse-fatigued, run-2 | 47 / 46 | 25 / 24 / 25 | non-dev / non-dev / non-dev |
| 4-terse-fatigued, run-3 | 49 / 49 | 27 / 27 | non-dev / non-dev / non-dev |
| 5-existing-codebase, run-1 | 43 / 42 | 32 / 32 | dev / dev / dev |
| 5-existing-codebase, run-2 | 30 / 32 | 20 / 21 / 20 | dev / dev / dev |
| 5-existing-codebase, run-3 | 28 / 25 | 17 / 17 | dev / dev / dev |

Sessions: {'vote ok': 43, 'groups ok': 37}. Tokens: {'input': 160, 'output': 483054, 'cache_write': 217865, 'cache_read': 476277}, 1,177,356 in all.

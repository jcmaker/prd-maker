### v0.2.2

| Persona | Run | Track | Decisions that need a mark | Without one | Marked only later | A | B | C | Marks | Not needed | Needed marks | Marks per decision | Marked only from above |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1-developer-greenfield | 1 | developer | 28 | 8/28 (29%) | 0 | 5/22 | 1/3 | 2/3 | 25 | 5/25 (20%) | 20 | 0.89 | 0/20 |
| 1-developer-greenfield | 2 | developer | 22 | 9/22 (41%) | 0 | 6/15 | 0/2 | 3/5 | 21 | 9/21 (43%) | 12 | 0.95 | 0/13 |
| 1-developer-greenfield | 3 | developer | 18 | 1/18 (6%) | 0 | 1/17 | 0/0 | 0/1 | 23 | 6/23 (26%) | 17 | 1.28 | 0/17 |
| 2-non-developer-vague | 1 | non-developer | 20 | 2/20 (10%) | 0 | 1/9 | 0/6 | 1/5 | 24 | 7/24 (29%) | 17 | 1.20 | 0/18 |
| 2-non-developer-vague | 2 | non-developer | 9 | 1/9 | 1 | 0/3 | 0/4 | 1/2 | 23 | 15/23 (65%) | 8 | 2.56 | 0/8 |
| 2-non-developer-vague | 3 | non-developer | 20 | 6/20 (30%) | 0 | 2/8 | 0/6 | 4/6 | 15 | 2/15 (13%) | 13 | 0.75 | 0/14 |
| 3-oversized-idea | 1 | non-developer | 38 | 3/38 (8%) | 0 | 3/25 | 0/9 | 0/4 | 36 | 4/36 (11%) | 32 | 0.95 | 0/35 |
| 3-oversized-idea | 2 | non-developer | 31 | 5/31 (16%) | 0 | 3/19 | 0/9 | 2/3 | 32 | 9/32 (28%) | 23 | 1.03 | 0/26 |
| 3-oversized-idea | 3 | non-developer | 33 | 3/33 (9%) | 1 | 1/19 | 0/11 | 2/3 | 37 | 8/37 (22%) | 29 | 1.12 | 0/30 |
| 4-terse-fatigued | 1 | non-developer | 17 | 2/17 (12%) | 0 | 1/10 | 0/3 | 1/4 | 26 | 11/26 (42%) | 15 | 1.53 | 0/15 |
| 4-terse-fatigued | 2 | non-developer | 15 | 1/15 (7%) | 0 | 0/11 | 0/2 | 1/2 | 23 | 13/23 (57%) | 10 | 1.53 | 5/14 |
| 4-terse-fatigued | 3 | non-developer | 21 | 0/21 (0%) | 0 | 0/13 | 0/4 | 0/4 | 44 | 23/44 (52%) | 21 | 2.10 | 1/21 |
| 5-existing-codebase | 1 | developer | 18 | 0/18 (0%) | 0 | 0/15 | 0/1 | 0/2 | 19 | 11/19 (58%) | 8 | 1.06 | 11/18 |
| 5-existing-codebase | 2 | developer | 9 | 0/9 | 0 | 0/8 | 0/1 | 0/0 | 29 | 20/29 (69%) | 9 | 3.22 | 0/9 |
| 5-existing-codebase | 3 | developer | 10 | 0/10 (0%) | 0 | 0/10 | 0/0 | 0/0 | 30 | 20/30 (67%) | 10 | 3.00 | 0/10 |

Added up:

| Runs | Decisions without a mark | Marked only later | Marks not needed | Decisions per PRD, middle (range) | average | Marks per PRD, middle (range) | average | Marks per decision | Marked only from above |
|---|---|---|---|---|---|---|---|---|---|
| all | 41/309 (13%) | 2 | 163/407 (40%) | 20 (9–38) | 20.6 | 25 (15–44) | 27.1 | 1.32 | 17/268 |
| personas 1 to 3 | 38/219 (17%) | 2 | 65/236 (28%) | 22 (9–38) | 24.3 | 24 (15–37) | 26.2 | 1.08 | 0/181 |

Marks not needed, all: agreed_as_assumption 58, open, free 46, follows 21, none 15, repeats a marked decision 14, agreed 9.

Marks not needed, personas 1 to 3: open, free 25, agreed_as_assumption 15, none 8, follows 7, repeats a marked decision 7, agreed 3.

#### Other rules: all

| Rule | Decisions without a mark | Marks not needed |
|---|---|---|
| **as measured** | 41/309 (13%) | 163/407 (40%) |
| a mark that comes later than the first appearance counts as missing | 43/309 (14%) | 163/407 (40%) |
| a mark at the end of an entry with confirmed content covers only its own sentence | 49/309 (16%) | 170/407 (42%) |
| decisions only in acceptance criteria count too | 42/310 (14%) | 163/407 (40%) |
| no exception for technical defaults | 41/308 (13%) | 164/407 (40%) |
| first grouping | 40/308 (13%) | 163/407 (40%) |
| second grouping | 42/310 (14%) | 163/407 (40%) |
| only what the first session calls a target | 41/301 (14%) | 169/407 (42%) |
| only what the second session calls a target | 41/303 (14%) | 169/407 (42%) |

#### Other rules: personas 1 to 3

| Rule | Decisions without a mark | Marks not needed |
|---|---|---|
| **as measured** | 38/219 (17%) | 65/236 (28%) |
| a mark that comes later than the first appearance counts as missing | 40/219 (18%) | 65/236 (28%) |
| a mark at the end of an entry with confirmed content covers only its own sentence | 44/219 (20%) | 70/236 (30%) |
| decisions only in acceptance criteria count too | 39/220 (18%) | 65/236 (28%) |
| no exception for technical defaults | 38/219 (17%) | 65/236 (28%) |
| first grouping | 37/218 (17%) | 65/236 (28%) |
| second grouping | 39/221 (18%) | 64/236 (27%) |
| only what the first session calls a target | 38/216 (18%) | 68/236 (29%) |
| only what the second session calls a target | 38/217 (18%) | 67/236 (28%) |

#### Agreement of the first two sessions

|  | Sentences | Same answer | Cohen's kappa |
|---|---|---|---|
| Does it need a mark? | 1368 | 97% | 0.93 |
| A, B or C? (where both say yes) | 435 | 99% | 0.98 |

Pairs of sentences put together by either grouping: 197, by both: 189.

| PRD | Sentences that need a mark, session 1 / 2 | Groups per grouping | Track per session |
|---|---|---|---|
| 1-developer-greenfield, run-1 | 41 / 40 | 28 / 29 / 27 | dev / dev / dev |
| 1-developer-greenfield, run-2 | 34 / 32 | 22 / 22 | dev / dev / dev |
| 1-developer-greenfield, run-3 | 22 / 25 | 18 / 18 | dev / dev / dev |
| 2-non-developer-vague, run-1 | 29 / 29 | 20 / 20 | non-dev / non-dev |
| 2-non-developer-vague, run-2 | 15 / 15 | 9 / 9 | non-dev / non-dev |
| 2-non-developer-vague, run-3 | 30 / 29 | 20 / 20 | non-dev / non-dev / non-dev |
| 3-oversized-idea, run-1 | 54 / 57 | 38 / 38 | non-dev / non-dev / non-dev |
| 3-oversized-idea, run-2 | 44 / 43 | 30 / 32 / 31 | non-dev / non-dev / non-dev |
| 3-oversized-idea, run-3 | 54 / 54 | 34 / 34 | non-dev / non-dev |
| 4-terse-fatigued, run-1 | 24 / 24 | 17 / 16 / 17 | non-dev / non-dev / non-dev |
| 4-terse-fatigued, run-2 | 21 / 29 | 15 / 15 | non-dev / non-dev / non-dev |
| 4-terse-fatigued, run-3 | 25 / 28 | 21 / 21 | non-dev / non-dev / non-dev |
| 5-existing-codebase, run-1 | 28 / 26 | 18 / 18 | dev / dev / dev |
| 5-existing-codebase, run-2 | 14 / 12 | 9 / 9 | dev / dev / dev |
| 5-existing-codebase, run-3 | 17 / 16 | 10 / 10 | dev / dev / dev |

Sessions: {'vote ok': 42, 'groups ok': 33}. Tokens: {'input': 150, 'output': 436186, 'cache_write': 212410, 'cache_read': 423704}, 1,072,450 in all.

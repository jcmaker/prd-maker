# All tables

Written by `python3 evals/sentences.py report`. How to read it: [README.md](README.md).

### adr-marks-after

Sentences without a mark, of those that need one:

| Persona | Run | All | A | B | C | Decisions, repeats merged |
|---|---|---|---|---|---|---|
| 3-oversized-idea | 1 | 38/56 (68%) | 28/40 (70%) | 8/13 (62%) | 2/3 | 16/34 (47%) |
| 3-oversized-idea | 2 | 23/55 (42%) | 18/38 (47%) | 2/13 (15%) | 3/4 | 10/38 (26%) |
| 3-oversized-idea | 3 | 29/54 (54%) | 21/34 (62%) | 6/17 (35%) | 2/3 | 10/34 (29%) |

The three runs → the middle one, and the three runs added up by kind:

| Persona | Sentences | Decisions | A | B | C |
|---|---|---|---|---|---|
| 3-oversized-idea | 68% / 42% / 54% → **54%** | 47% / 26% / 29% → **29%** | 67/112 (60%) | 16/43 (37%) | 7/10 (70%) |

How much there is to review in one PRD:

| Persona | Run | Sentences | Need a mark | Decisions | Marks now | Not needed |
|---|---|---|---|---|---|---|
| 3-oversized-idea | 1 | 98 | 56 | 34 | 18 | 1 |
| 3-oversized-idea | 2 | 106 | 55 | 38 | 32 | 4 |
| 3-oversized-idea | 3 | 98 | 54 | 34 | 23 | 4 |

| Middle (range) | Need a mark | Decisions | Marks now | Not needed |
|---|---|---|---|---|
|  | 55 (54–56) | 34 (34–38) | 23 (18–32) | 4 (1–4) |

Why marks are not needed: agreed 3, follows 2, agreed_as_assumption 2, open, free 1, said 1

The same count under other rules:

| Rule | Without a mark |
|---|---|
| as measured | 90/165 (55%) |
| only a mark in the sentence itself counts | 108/165 (65%) |
| without acceptance criteria and goal lines | 44/119 (37%) |
| acceptance criteria and goal lines only | 46/46 (100%) |
| a yes to something called an assumption confirms nothing | 98/173 (57%) |
| first session alone | 91/166 (55%) |
| second session alone | 83/156 (53%) |

Agreement of the first two sessions:

|  | Sentences | Same answer | Cohen's kappa |
|---|---|---|---|
| Does it need a mark? | 302 | 97% | 0.93 |
| A, B or C? (where both say yes) | 156 | 97% | 0.95 |

| PRD | Need a mark, session 1 / 2 | Decisions, grouping 1 / 2 |
|---|---|---|
| 3-oversized-idea, run-1 | 57 / 51 | 34 / 34 |
| 3-oversized-idea, run-2 | 55 / 54 | 38 / 37 |
| 3-oversized-idea, run-3 | 54 / 51 | 34 / 34 |

Difference per PRD, middle (range): 3 (1–6) sentences, 0 (0–1) decisions.

### adr-marks-before

Sentences without a mark, of those that need one:

| Persona | Run | All | A | B | C | Decisions, repeats merged |
|---|---|---|---|---|---|---|
| 3-oversized-idea | 1 | 31/54 (57%) | 25/36 (69%) | 5/15 (33%) | 1/3 | 10/33 (30%) |
| 3-oversized-idea | 2 | 19/37 (51%) | 13/23 (57%) | 2/9 | 4/5 | 9/24 (38%) |
| 3-oversized-idea | 3 | 35/61 (57%) | 30/45 (67%) | 2/12 (17%) | 3/4 | 17/41 (41%) |

The three runs → the middle one, and the three runs added up by kind:

| Persona | Sentences | Decisions | A | B | C |
|---|---|---|---|---|---|
| 3-oversized-idea | 57% / 51% / 57% → **57%** | 30% / 38% / 41% → **38%** | 68/104 (65%) | 9/36 (25%) | 8/12 (67%) |

How much there is to review in one PRD:

| Persona | Run | Sentences | Need a mark | Decisions | Marks now | Not needed |
|---|---|---|---|---|---|---|
| 3-oversized-idea | 1 | 106 | 54 | 33 | 22 | 4 |
| 3-oversized-idea | 2 | 104 | 37 | 24 | 25 | 10 |
| 3-oversized-idea | 3 | 108 | 61 | 41 | 30 | 6 |

| Middle (range) | Need a mark | Decisions | Marks now | Not needed |
|---|---|---|---|---|
|  | 54 (37–61) | 33 (24–41) | 25 (22–30) | 6 (4–10) |

Why marks are not needed: none 7, agreed_as_assumption 5, follows 4, agreed 3, open, free 1

The same count under other rules:

| Rule | Without a mark |
|---|---|
| as measured | 85/152 (56%) |
| only a mark in the sentence itself counts | 102/152 (67%) |
| without acceptance criteria and goal lines | 37/104 (36%) |
| acceptance criteria and goal lines only | 48/48 (100%) |
| a yes to something called an assumption confirms nothing | 100/173 (58%) |
| first session alone | 81/147 (55%) |
| second session alone | 83/151 (55%) |

Agreement of the first two sessions:

|  | Sentences | Same answer | Cohen's kappa |
|---|---|---|---|
| Does it need a mark? | 318 | 96% | 0.92 |
| A, B or C? (where both say yes) | 143 | 100% | 1.00 |

| PRD | Need a mark, session 1 / 2 | Decisions, grouping 1 / 2 |
|---|---|---|
| 3-oversized-idea, run-1 | 53 / 52 | 33 / 30 |
| 3-oversized-idea, run-2 | 37 / 39 | 24 / 24 |
| 3-oversized-idea, run-3 | 57 / 60 | 41 / 41 |

Difference per PRD, middle (range): 2 (1–3) sentences, 0 (0–3) decisions.

### v0.2.2

Sentences without a mark, of those that need one:

| Persona | Run | All | A | B | C | Decisions, repeats merged |
|---|---|---|---|---|---|---|
| 1-developer-greenfield | 1 | 24/47 (51%) | 16/36 (44%) | 6/8 | 2/3 | 13/34 (38%) |
| 1-developer-greenfield | 2 | 34/50 (68%) | 22/35 (63%) | 8/10 (80%) | 4/5 | 14/29 (48%) |
| 1-developer-greenfield | 3 | 15/34 (44%) | 10/27 (37%) | 5/6 | 0/1 | 6/23 (26%) |
| 2-non-developer-vague | 1 | 25/50 (50%) | 22/35 (63%) | 2/10 (20%) | 1/5 | 10/33 (30%) |
| 2-non-developer-vague | 2 | 10/23 (43%) | 6/13 (46%) | 1/7 | 3/3 | 5/16 (31%) |
| 2-non-developer-vague | 3 | 27/45 (60%) | 21/30 (70%) | 2/9 | 4/6 | 16/32 (50%) |
| 3-oversized-idea | 1 | 29/69 (42%) | 23/51 (45%) | 3/11 (27%) | 3/7 | 10/45 (22%) |
| 3-oversized-idea | 2 | 30/60 (50%) | 23/40 (57%) | 5/17 (29%) | 2/3 | 17/42 (40%) |
| 3-oversized-idea | 3 | 20/58 (34%) | 13/37 (35%) | 5/18 (28%) | 2/3 | 8/43 (19%) |
| 4-terse-fatigued | 1 | 13/31 (42%) | 11/21 (52%) | 1/6 | 1/4 | 6/22 (27%) |
| 4-terse-fatigued | 2 | 12/35 (34%) | 10/30 (33%) | 1/3 | 1/2 | 2/22 (9%) |
| 4-terse-fatigued | 3 | 1/34 (3%) | 0/25 (0%) | 1/5 | 0/4 | 0/24 (0%) |
| 5-existing-codebase | 1 | 0/30 (0%) | 0/26 (0%) | 0/2 | 0/2 | 0/20 (0%) |
| 5-existing-codebase | 2 | 6/19 (32%) | 6/18 (33%) | 0/1 | 0/0 | 1/13 (8%) |
| 5-existing-codebase | 3 | 8/26 (31%) | 8/25 (32%) | 0/1 | 0/0 | 1/18 (6%) |

The three runs → the middle one, and the three runs added up by kind:

| Persona | Sentences | Decisions | A | B | C |
|---|---|---|---|---|---|
| 1-developer-greenfield | 51% / 68% / 44% → **51%** | 38% / 48% / 26% → **38%** | 48/98 (49%) | 19/24 (79%) | 6/9 |
| 2-non-developer-vague | 50% / 43% / 60% → **50%** | 30% / 31% / 50% → **31%** | 49/78 (63%) | 5/26 (19%) | 8/14 (57%) |
| 3-oversized-idea | 42% / 50% / 34% → **42%** | 22% / 40% / 19% → **22%** | 59/128 (46%) | 13/46 (28%) | 7/13 (54%) |
| 4-terse-fatigued | 42% / 34% / 3% → **34%** | 27% / 9% / 0% → **9%** | 21/76 (28%) | 3/14 (21%) | 2/10 (20%) |
| 5-existing-codebase | 0% / 32% / 31% → **31%** | 0% / 8% / 6% → **6%** | 14/69 (20%) | 0/4 | 0/2 |

How much there is to review in one PRD:

| Persona | Run | Sentences | Need a mark | Decisions | Marks now | Not needed |
|---|---|---|---|---|---|---|
| 1-developer-greenfield | 1 | 109 | 47 | 34 | 25 | 5 |
| 1-developer-greenfield | 2 | 104 | 50 | 29 | 21 | 8 |
| 1-developer-greenfield | 3 | 90 | 34 | 23 | 23 | 5 |
| 2-non-developer-vague | 1 | 93 | 50 | 33 | 24 | 3 |
| 2-non-developer-vague | 2 | 76 | 23 | 16 | 23 | 12 |
| 2-non-developer-vague | 3 | 85 | 45 | 32 | 15 | 0 |
| 3-oversized-idea | 1 | 118 | 69 | 45 | 36 | 3 |
| 3-oversized-idea | 2 | 134 | 60 | 42 | 32 | 7 |
| 3-oversized-idea | 3 | 104 | 58 | 43 | 37 | 5 |
| 4-terse-fatigued | 1 | 64 | 31 | 22 | 26 | 9 |
| 4-terse-fatigued | 2 | 69 | 35 | 22 | 23 | 13 |
| 4-terse-fatigued | 3 | 79 | 34 | 24 | 44 | 16 |
| 5-existing-codebase | 1 | 89 | 30 | 20 | 19 | 11 |
| 5-existing-codebase | 2 | 67 | 19 | 13 | 29 | 16 |
| 5-existing-codebase | 3 | 87 | 26 | 18 | 30 | 13 |

| Middle (range) | Need a mark | Decisions | Marks now | Not needed |
|---|---|---|---|---|
|  | 35 (19–69) | 24 (13–45) | 25 (15–44) | 8 (0–16) |

Why marks are not needed: agreed_as_assumption 60, open, free 29, none 16, follows 13, agreed 8

The same count under other rules:

| Rule | Without a mark |
|---|---|
| as measured | 254/611 (42%) |
| only a mark in the sentence itself counts | 356/611 (58%) |
| without acceptance criteria and goal lines | 122/461 (26%) |
| acceptance criteria and goal lines only | 132/150 (88%) |
| a yes to something called an assumption confirms nothing | 339/759 (45%) |
| first session alone | 251/605 (41%) |
| second session alone | 260/613 (42%) |

Agreement of the first two sessions:

|  | Sentences | Same answer | Cohen's kappa |
|---|---|---|---|
| Does it need a mark? | 1368 | 98% | 0.96 |
| A, B or C? (where both say yes) | 596 | 99% | 0.99 |

| PRD | Need a mark, session 1 / 2 | Decisions, grouping 1 / 2 |
|---|---|---|
| 1-developer-greenfield, run-1 | 46 / 47 | 34 / 34 |
| 1-developer-greenfield, run-2 | 50 / 51 | 29 / 31 |
| 1-developer-greenfield, run-3 | 36 / 34 | 23 / 23 |
| 2-non-developer-vague, run-1 | 48 / 51 | 33 / 35 |
| 2-non-developer-vague, run-2 | 23 / 23 | 16 / 16 |
| 2-non-developer-vague, run-3 | 45 / 46 | 32 / 32 |
| 3-oversized-idea, run-1 | 67 / 68 | 45 / 48 |
| 3-oversized-idea, run-2 | 58 / 60 | 42 / 43 |
| 3-oversized-idea, run-3 | 58 / 57 | 43 / 43 |
| 4-terse-fatigued, run-1 | 31 / 29 | 22 / 22 |
| 4-terse-fatigued, run-2 | 34 / 35 | 22 / 21 |
| 4-terse-fatigued, run-3 | 34 / 34 | 24 / 24 |
| 5-existing-codebase, run-1 | 31 / 30 | 20 / 20 |
| 5-existing-codebase, run-2 | 19 / 19 | 13 / 13 |
| 5-existing-codebase, run-3 | 25 / 29 | 18 / 18 |

Difference per PRD, middle (range): 1 (0–4) sentences, 0 (0–3) decisions.

### All sets

|  | Sentences | Same answer | Cohen's kappa |
|---|---|---|---|
| Does it need a mark? | 1988 | 98% | 0.95 |
| A, B or C? (where both say yes) | 895 | 99% | 0.98 |

| PRD | Need a mark, session 1 / 2 | Decisions, grouping 1 / 2 |
|---|---|---|
| adr-marks-after 3-oversized-idea, run-1 | 57 / 51 | 34 / 34 |
| adr-marks-after 3-oversized-idea, run-2 | 55 / 54 | 38 / 37 |
| adr-marks-after 3-oversized-idea, run-3 | 54 / 51 | 34 / 34 |
| adr-marks-before 3-oversized-idea, run-1 | 53 / 52 | 33 / 30 |
| adr-marks-before 3-oversized-idea, run-2 | 37 / 39 | 24 / 24 |
| adr-marks-before 3-oversized-idea, run-3 | 57 / 60 | 41 / 41 |
| v0.2.2 1-developer-greenfield, run-1 | 46 / 47 | 34 / 34 |
| v0.2.2 1-developer-greenfield, run-2 | 50 / 51 | 29 / 31 |
| v0.2.2 1-developer-greenfield, run-3 | 36 / 34 | 23 / 23 |
| v0.2.2 2-non-developer-vague, run-1 | 48 / 51 | 33 / 35 |
| v0.2.2 2-non-developer-vague, run-2 | 23 / 23 | 16 / 16 |
| v0.2.2 2-non-developer-vague, run-3 | 45 / 46 | 32 / 32 |
| v0.2.2 3-oversized-idea, run-1 | 67 / 68 | 45 / 48 |
| v0.2.2 3-oversized-idea, run-2 | 58 / 60 | 42 / 43 |
| v0.2.2 3-oversized-idea, run-3 | 58 / 57 | 43 / 43 |
| v0.2.2 4-terse-fatigued, run-1 | 31 / 29 | 22 / 22 |
| v0.2.2 4-terse-fatigued, run-2 | 34 / 35 | 22 / 21 |
| v0.2.2 4-terse-fatigued, run-3 | 34 / 34 | 24 / 24 |
| v0.2.2 5-existing-codebase, run-1 | 31 / 30 | 20 / 20 |
| v0.2.2 5-existing-codebase, run-2 | 19 / 19 | 13 / 13 |
| v0.2.2 5-existing-codebase, run-3 | 25 / 29 | 18 / 18 |

Difference per PRD, middle (range): 1 (0–6) sentences, 0 (0–3) decisions.

Sessions: {'vote ok': 62, 'groups ok': 42}. Tokens: {'input': 208, 'output': 714751, 'cache_write': 316940, 'cache_read': 599771}, 1,631,670 in all. Quotes given: 1864.

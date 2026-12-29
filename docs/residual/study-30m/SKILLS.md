# Where three passes of credit helped

**Full credit improved the fresh count in all three seed pairs on 16
of 21 skills. Five also improved the rate of newly retained validation
answers in all three pairs.** Those five were alphabet, brackets, read,
repeat and revision. They accounted for 78 of 95 newly retained answers
under full credit. Both arms scored zero on lookup.

The [matched three-pass runs](../t3-r32/README.md) used 30,482,944
parameters. K2 differentiated through the last two passes and K3
through all three. The paired schedules matched inputs, updates and
tokens. Each continued its own round-16 state. K3 already led at that
point, so this compares two training histories. It cannot tell us the
effect of changing credit at round 16 from a common state.

## Two different questions about learning

1. **Did scores improve on changing questions?** Count fresh whole
   answers at every round from 17 to 32. Each skill has eight per round,
   128 per seed and 384 per arm. The same questions were paired between
   arms within a round. The questions rotated across rounds.
2. **Which new answers lasted on the same questions?** On the fixed
   Level 0 validation panel count cases wrong at 16 and correct at 24.
   Divide them into kept and lost at 32. There are 32 validation cases
   per skill per seed except 35 for needle. Only the initial misses
   could become newly correct. Retention here requires two readings.
   It cannot establish uninterrupted success in between.

All scores use the exact grader with correct prefixes. The 675 cases,
21 skills and grader remain [frozen](../../ASCII-LEVELS.md). No blind
data entered the comparison. The three seeds share the panel. Repeated
questions, rounds and skills are dependent.

## What each skill contributed

The first two columns come from a **separate longer study**. They count
correct answers in rounds 3,009–3,072, out of 1,536 per skill per column.
Familiar questions came from practice. Read those columns together,
without comparing training speed to K2 or K3. The last three columns
are K2 / K3 counts. K3 led on fresh totals in all seeds for the
bold skills and also led on kept answers per elapsed second for each
seed on those same skills.

| Skill | Long fresh | Long familiar | Fresh K2 / K3 | New kept K2 / K3 | New lost K2 / K3 |
| --- | ---: | ---: | ---: | ---: | ---: |
| **alphabet** | 1418 | 1427 | 0 / 96 | 0 / 10 | 0 / 14 |
| **brackets** | 1488 | 1499 | 1 / 184 | 0 / 18 | 0 / 1 |
| copy | 1488 | 1526 | 0 / 1 | 0 / 0 | 0 / 0 |
| count | 525 | 1507 | 31 / 62 | 1 / 4 | 10 / 10 |
| equal | 801 | 1501 | 95 / 196 | 2 / 4 | 9 / 7 |
| list_item | 1519 | 1520 | 1 / 66 | 0 / 1 | 1 / 6 |
| lookup | 137 | 1466 | 0 / 0 | 0 / 0 | 0 / 0 |
| math | 1366 | 1482 | 5 / 11 | 0 / 0 | 0 / 0 |
| needle | 834 | 1494 | 3 / 46 | 1 / 0 | 0 / 0 |
| path_check | 304 | 1444 | 11 / 96 | 1 / 4 | 5 / 3 |
| prefix_suffix | 1509 | 1528 | 0 / 10 | 0 / 0 | 0 / 1 |
| primer | 1305 | 1517 | 4 / 15 | 0 / 0 | 0 / 1 |
| **read** | 1505 | 1506 | 0 / 149 | 0 / 11 | 1 / 16 |
| **repeat** | 1533 | 1536 | 1 / 192 | 0 / 28 | 0 / 1 |
| **revision** | 1483 | 1514 | 0 / 152 | 0 / 11 | 0 / 22 |
| story | 1453 | 1496 | 21 / 30 | 0 / 1 | 0 / 5 |
| tool_box | 1495 | 1506 | 0 / 58 | 0 / 2 | 0 / 0 |
| tool_pair | 1480 | 1492 | 0 / 4 | 0 / 0 | 0 / 0 |
| variable | 1503 | 1518 | 5 / 7 | 0 / 0 | 0 / 0 |
| weather | 1413 | 1447 | 0 / 33 | 0 / 1 | 0 / 1 |
| wildcard | 1396 | 1513 | 0 / 8 | 0 / 0 | 0 / 1 |

* **Gains came with losses.** K3 kept 95 new validation answers and
  lost 89 new ones. K2 kept 5 and lost 26. On revision, K3 lost twice
  as many new answers as it kept. On repeat, it kept 28 and lost one.
  Late answers first observed correct at 32 had no later retention check.
* **The direction could reverse.** K3 led in fresh needle counts on
  every seed. Only K2 retained a new needle case, in seed 5213.
  On equal, K3 lost 27 validation answers that were correct at 16
  compared with six for K2. These losses concern a different starting
  population from the table's new losses.
* **A stable mean hid movement.** Across the last two 64-round windows
  of the [long study](../dense3072/README.md), fresh means rose from
  135.13 to 135.18 out of 168. Every seed gained on prefix_suffix and
  variable. Every seed declined on equal, primer and weather. Lookup,
  path_check and count each scored under half on fresh questions despite
  over 1,400 familiar successes. This continuation had no matched change
  in treatment.

## Time, uncertainty and replay

Use the whole continuation from launch through final save, including
evaluation and excluding later probes and archival. Each arm added
5,469,402 nonpadding training tokens per seed. Skill rates divide by
the **same** elapsed seconds within a run. They add to the run rate.
Do not add the seconds across skills.

| Seed | Seconds K2 / K3 | Kept K2 / K3 | Kept per 1,000 s K2 / K3 | Lost K2 / K3 |
| --- | ---: | ---: | ---: | ---: |
| 5211 | 2145 / 2601 | 0 / 21 | 0.0 / 8.1 | 0 / 37 |
| 5212 | 2164 / 2614 | 4 / 40 | 1.8 / 15.3 | 14 / 29 |
| 5213 | 2151 / 2608 | 1 / 34 | 0.5 / 13.0 | 12 / 23 |

These are descriptive comparisons with only three paired seeds. The
five-skill pattern is retrospective. Neither rotating fresh scores nor
fixed-panel retention measures newly retained fresh answers per second.

The [skill totals](by-skill.csv) include familiar scores and directions
by seed. For the long study, `change` compares current fresh counts with
the [previous window](../dense3072/windows.csv) for 4201, 4202 and 4203.
For T3, `fresh_direction` and `kept_rate_direction` compare K3 with K2
for 5211, 5212 and 5213. An up arrow means higher, down means lower and
an equals sign means tied. [Per-seed outcomes](by-seed.csv) show all
six fixed-case categories, the three snapshots and the elapsed rates.
The familiar denominator also equals 128 presentations per skill in
each T3 continuation. It counts repeated practice questions.

The [reducer](../../../tools/residual/study_skills.py) reruns the
[dense audit](../../../tools/residual/audit_dense3072.py) and the
[T3 reconciliation](../../../tools/residual/t3_round32.py) on the
original public records through `5d3345ce`. The times come from the
[continuation report](../t3-r32/README.md). From the repository root,
run the [tests](../../../sss_tests/test_study_skills.py) and compare
the two exports byte for byte.

~~~sh
python3 -BS -m unittest sss_tests.test_study_skills
python3 -BS -m tools.residual.study_skills
~~~

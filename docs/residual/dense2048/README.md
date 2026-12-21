# Useful learning per second · 30.48M dense at round 2048

How fast does the expected score on a fresh 168-question panel improve? Over the latest 384 rounds the model gained **1.14 fresh answers per 1,000 runner seconds**, down 79% from 5.48. Each row averages three within-seed slopes. Panels change each round. A higher score on new examples and durable recall on fixed examples are separate tests.

| Rounds | Fresh mean /168 | Fresh gain /1,000 s | Frozen mean /675 | Frozen gain /1,000 s |
|---|---:|---:|---:|---:|
| 513–896 | 123.08 | 5.48 | 489.28 | 17.41 |
| 897–1280 | 128.19 | 2.19 | 507.49 | 9.95 |
| 1281–1664 | 130.94 | 1.46 | 520.09 | 7.18 |
| 1665–2048 | 132.65 | 1.14 | 527.37 | 4.24 |

[Per-seed trends](trends.csv) use linear fits through six consecutive 64-round means at elapsed block midpoints. Run `python -BS -m tools.residual.long_speed docs/residual/dense2048` from the repository root. The 14,713 summed runner seconds include evaluation and saves and exclude archive transfers and queue time. This measures net score growth. It does not count every correct prediction as new learning. Changing to eight blocks per fit yields 5.20, 2.30 and 1.32 fresh answers per 1,000 seconds over successive 512-round windows.

![Learning curves](curves.svg)

## Scheduled comparison

Rounds 1025–1536 versus 1537–2048. Mean fresh score rose from 129.67 to 132.36. The [scheduled upper bounds](decisions.json) are 41.60 points fresh and 48.34 frozen. Three seeds disagree strongly. Neither clears the one-point plateau rule.

| Seed | Fresh gain, percentage points | Frozen gain, percentage points |
|---|---:|---:|
| 4201 | 0.358 | 0.402 |
| 4202 | 0.446 | 0.375 |
| 4203 | 3.990 | 4.565 |
| Mean | 1.598 | 1.781 |

![Contribution to overall improvement](transfer.svg)

Path checking contributed +1.069 points on familiar questions and −0.088 on fresh questions. Investigate transfer before spending more time on familiar examples. [Contributions](attribution.csv)

## Last 64 rounds

| Seed | Fresh mean /168 | Frozen mean /675 | Runner seconds | Fresh gain/s vs prior block | Frozen endpoint change |
|---|---:|---:|---:|---:|---:|
| 4201 | 136.88 | 547.28 | 206 | +0.00303 | −15 |
| 4202 | 133.06 | 524.64 | 201 | −0.00280 | −23 |
| 4203 | 130.34 | 517.64 | 203 | +0.01085 | +22 |

Mean fresh gain was +0.00370/s. Frozen items recorded 5,159 gains and 5,175 losses. Of 2,410 gains in the first 32 rounds, 284 remained correct for every subsequent check through 32 rounds. Lookup scored 129/1,536 fresh. None of 130 frozen lookup gains persisted continuously for 32 rounds, even though 44 were correct at that endpoint. These are correlated events. [Persistence](../persistence/2048.csv) · [Separate formatting replay](../schema-key/README.md#round-2002-selected-joint-failure)

[Archive receipts](sources.json) · [Round metrics](rounds.csv) · [Skills](skills.csv) · [Windows](windows.csv) · [Training speed](speed.csv) · [Elapsed speed](elapsed.csv) · [Skill contributions](skill-speed.csv) · [Retrieval](needle.csv) · [Frozen transitions](turnover.csv) · [Equality](equality.csv)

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

## Did coverage become more reliable?

Each block checks the same 675 frozen items at its baseline and the next 64 rounds. Count an item as always correct only if it passes all 65 checks. Variable items include both occasional successes and occasional errors. The table averages eight block counts per seed in each window. Adjacent blocks share one observation.

| Seed | Fresh change /168 | Always correct before → after | Variable before → after | Never correct before → after |
|---|---:|---:|---:|---:|
| 4201 | +0.60 | 207.75 → 211.38 | 430.12 → 423.75 | 37.12 → 39.88 |
| 4202 | +0.75 | 194.88 → 193.25 | 433.88 → 437.00 | 46.25 → 44.75 |
| 4203 | +6.70 | 168.00 → 168.50 | 429.25 → 460.00 | 77.75 → 46.50 |

Seed 4203 gained the most on fresh panels. Its average never-correct count fell by 31.25 while always-correct coverage grew by just 0.50. These are changes in counts. They do not identify individual items moving between categories. Across seeds the within-window trend in always-correct coverage slowed from +15.72 to +0.50 items per 1,000 runner seconds. This stringent measure is sensitive to brief failures such as malformed tool calls.

[Raw counts and slopes by seed](stability.csv) use the same timing convention as the fresh trend. Reproduce with `python -BS -m tools.residual.stable_speed docs/residual`. The reporter checks all 21 skills and reconciles each block's gains and losses against the timing table.

## The fresh path score covers only one hop in this window

[Audit by seed and round](path-audit.csv). The fresh sampler takes the first eight eligible path questions. Those are all four starts before and after one graph edit. For every seed and round from 1665 to 2048, reconstructed one-hop IDs exactly match the archive. Across seeds the same round uses the same graph. These 9,216 predictions cover only 384 distinct graph pairs.

| Seed | Exact /3,072 | Value /1,536 | LOOP /768 | MISSING /768 | Both revisions correct /1,536 |
|---|---:|---:|---:|---:|---:|
| 4201 | 678 | 159 | 236 | 283 | 44 |
| 4202 | 610 | 90 | 263 | 257 | 23 |
| 4203 | 586 | 37 | 264 | 285 | 21 |
| Total | 1,874 | 286 | 763 | 825 | 88 |

Always answering LOOP earns 25% against the observed 20.33%. It earns zero correct pairs because every target changes. The models answered both variants correctly on 88 of 4,608 pairs. This separates success on a small subset from systematic graph traversal. These historical scores remain unchanged.

Run `python -B -m tools.residual.path_audit BANK ARCHIVE_ROOT` from the repository root. The audit checks assessment hashes against the three pinned manifests and independently validates each generated answer. It reads only the bank manifest and archived assessments.

## Separate depth-balanced development check

[Per-graph outcomes](path-depth.csv). At round 2048, evaluate all three saved parents on the same four new graph pairs at each depth. Each graph has four starts and a revision that changes every target. CPU FP32, one model pass, teacher-forced exact token match. No updates. The always-LOOP control earns 24 of 96 at each depth.

| Hops | Seed 4201 /32 | Seed 4202 /32 | Seed 4203 /32 | Total /96 | Literal values /48 | Both revisions /48 |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 8 | 5 | 8 | 21 | 4 | 1 |
| 2 | 8 | 4 | 7 | 19 | 1 | 0 |
| 3 | 5 | 7 | 5 | 17 | 2 | 1 |

Only 7 of 144 literal values were exact. Correct handling of both graph revisions occurred twice in 144 paired opportunities. This small screen does not establish a depth trend. It motivates testing intermediate address supervision at a fixed number of hops before spending more computation on longer paths.

Reproduce with `python -B -m unittest tools.residual.test_path_depth` and `python -B -m tools.residual.path_depth ARCHIVE_ROOT`. Keep these development graphs separate from future training and blind qualification.

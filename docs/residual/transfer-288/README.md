# Precision transitions through round 288

Staying at Q1 led all three seeds in fresh whole answers during rounds 273–288. In the same time window the direct Q4 path was recovering rapidly, while Q3 lost much of the progress preserved at Q2. These are intermediate results. The registered comparison window is rounds 289–304.

| Path from round 256 | Fresh /168 by seed | Mean frozen /675 | Mean lost per round | Always correct /675 by seed |
|---|---|---:|---:|---|
| Stay Q1 | 93.56 / 82.94 / 86.88 | 340.29 | 22.77 | 279 / 245 / 269 |
| Direct Q4 | 83.81 / 78.63 / 80.19 | 315.17 | 71.08 | 83 / 84 / 89 |
| Q2 then Q3 | 57.38 / 52.69 / 54.13 | 216.88 | 83.25 | 27 / 13 / 23 |

Seeds 4201, 4202 and 4203 start from their own sealed Q1 parents. All arms use 30,482,944 parameters, Q4 gradient sums, BF16 moments and a fixed 0.0001375 rate. Fresh scores average 16 rotating panels per seed. Always correct counts the intersection of frozen hits across those 16 rounds. Repeated items and rounds are dependent.

[Paired contrasts](final-288.csv) · [Per-skill matched attempts](skills288.csv) · [Stage learning speed](rates288.csv) · [Wall time from Q1](wall288.csv) · [Timing definitions](../LEARNING-SPEED.md) · [Previous stage](../transfer-272/README.md)

Over the entire continuation, Q1 gained 1.23, 0.61 and 0.91 fresh answers per elapsed minute. Direct Q4 gained −0.08, +0.03 and +0.03. The stepped path gained −3.56, −3.29 and −3.35. The measure compares equal 16-round windows and counts restart and evaluation time. The paired contrasts can be regenerated from the nine aggregate receipts with `python -BS -m tools.residual.stage_pairs 288 new.csv docs/residual/transfer-288/stage-*.json`.

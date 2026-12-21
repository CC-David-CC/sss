# Dense training through round 960

![Learning curves](curves.svg)

Rounds 897–960 gained 269 fresh hits across 32,256 attempts versus rounds 833–896. Arithmetic gained 87 and needle retrieval gained 52. Lookup missed 1,447 of 1,536 questions. The weakest seed gained the most fresh answers in this window but still trailed the best by 20.03 out of 168.

| Seed | Fresh /168 before → after | Frozen /675 before → after | Lost per round | Elapsed seconds | Fresh gain per second |
|---|---:|---:|---:|---:|---:|
| 4201 | 134.17 → 135.17 | 532.67 → 539.41 | 27.55 | 205 | +0.00488 |
| 4202 | 130.48 → 131.23 | 515.28 → 516.34 | 29.11 | 202 | +0.00371 |
| 4203 | 112.69 → 115.14 | 442.91 → 451.80 | 39.39 | 205 | +0.01197 |

Every seed improved on both window averages and lost fewer answers per round. The single frozen endpoint changes were −6, +1 and +1. Seed 4201's validation loss rose from 0.0502 to 0.0511. Fresh timing includes evaluation and saves. This is an interim observation before the [scheduled 1024 assessment](../DENSE512.md).

[All rounds](rounds.csv) · [Per skill](skills.csv) · [Window changes](windows.csv) · [Retrieval](needle.csv) · [Training speed](speed.csv) · [Elapsed speed](elapsed.csv) · [Skill contributions](skill-speed.csv) · [Archive receipts](sources.json) · [Decision history](decisions.json) · [Timing protocol](../dense704/README.md)

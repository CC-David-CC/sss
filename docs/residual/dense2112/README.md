# Round 2112 · 30.48M dense

![Learning curves](curves.svg)

Across rounds 2049–2112 fresh mean rose from 133.43 to 133.56 per 168 compared with the preceding block. The equal-seed mean gain was +0.00061 fresh answers per runner second. Only seed 4202 improved on fresh examples. Frozen endpoints gained 38 answers across seeds from 5,282 gains and 5,244 losses.

| Seed | Fresh mean /168 | Frozen mean /675 | Runner seconds | Fresh gain/s | Frozen endpoint change |
|---|---:|---:|---:|---:|---:|
| 4201 | 136.63 | 546.61 | 203 | −0.00123 | +9 |
| 4202 | 133.81 | 529.95 | 209 | +0.00359 | +23 |
| 4203 | 130.23 | 519.88 | 209 | −0.00052 | +6 |

Lookup fell from 129 to 118 hits in 1,536 fresh attempts. One of 112 frozen lookup gains in the first half persisted throughout the next 32 rounds. Across all skills 353 of 2,598 gains persisted. [Persistence](../persistence/2112.csv) · [Matched tool decision probe](../schema-key/README.md#does-the-instruction-control-the-second-call)

This is an interim report. [Scheduled decisions](decisions.json) remain unchanged since round 2048.

[Archive receipts](sources.json) · [Round metrics](rounds.csv) · [Skills](skills.csv) · [Windows](windows.csv) · [Training speed](speed.csv) · [Elapsed speed](elapsed.csv) · [Skill contributions](skill-speed.csv) · [Retrieval](needle.csv) · [Frozen transitions](turnover.csv) · [Equality](equality.csv)

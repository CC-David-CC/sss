# Round 1088 · 30.48M dense

![Dense training history](curves.svg)

Fresh answers rose from 127.28 to 127.92 per 168 across seeds. The equal-seed mean gain was **0.00309 answers per elapsed second**. Counting contributed 71 of the 122 net additional hits across 32,256 rotating fresh questions. Revision lost 26. The second seed improved on fresh questions even as path checking lost 22 hits. The third seed improved despite validation loss increasing from 0.2550 to 0.2641.

| Seed | Fresh mean /168 | Frozen mean /675 | Runner seconds | Fresh gain/s | Frozen endpoint change |
|---|---:|---:|---:|---:|---:|
| 4201 | 134.75 | 540.25 | 207 | −0.00038 | +13 |
| 4202 | 132.42 | 523.14 | 202 | +0.00302 | +7 |
| 4203 | 116.58 | 457.59 | 207 | +0.00664 | −11 |

Compare rounds 1025–1088 with 961–1024. The endpoint change compares two checkpoints. The means describe the whole window. Across 64 frozen transitions, 5,977 gains and 5,968 losses left nine additional correct answers at the endpoint. Among 2,025 seed-question pairs, 579 stayed correct, 170 stayed wrong and 1,276 changed at least once. Lookup missed 1,461 of 1,536 fresh attempts.

The correlations between correct equal and unequal counts across checkpoints were −0.426, −0.516 and −0.762 in seed order. This repeats the [previous pattern](../dense1024/README.md#equality-by-expected-label) on the same frozen items. These are dependent observations. The interim check preserves the round-1024 plateau decisions. The next scheduled check is at 2048.

[Archive receipts](sources.json) · [Round metrics](rounds.csv) · [Skills](skills.csv) · [Windows](windows.csv) · [Training speed](speed.csv) · [Elapsed speed](elapsed.csv) · [Skill contributions](skill-speed.csv) · [Retrieval](needle.csv) · [Frozen transitions](turnover.csv) · [Equality](equality.csv) · [Decisions](decisions.json)

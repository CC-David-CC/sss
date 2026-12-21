# Round 1152 · 30.48M dense

![Learning curves](curves.svg)

The latest 64 rounds gained 144 fresh hits across 32,256 attempts. The equal-seed mean rose from 127.92 to 128.67 correct per 168, or **0.00362 additional correct answers per elapsed second**. The third seed accounted for 154 hits of improvement while the first two combined lost ten. These rotating panels are descriptive. The next scheduled plateau check is 2048.

| Seed | Fresh /168 | Frozen /675 | Runner seconds | Fresh gain/s | Frozen endpoint change |
|---|---:|---:|---:|---:|---:|
| 4201 | 135.80 | 541.00 | 205 | +0.00511 | +5 |
| 4202 | 131.22 | 520.52 | 203 | −0.00593 | +13 |
| 4203 | 118.98 | 459.88 | 206 | +0.01168 | +15 |

Compare means for rounds 1089–1152 against 1025–1088. Endpoint changes compare checkpoints 1088 and 1152. There were 6,036 gains and 6,003 losses on frozen items. Across the 65 observations, 537 seed-question pairs stayed correct, 169 stayed wrong and 1,319 switched. Only 23 of 96 paired tool cases stayed correct, down from 49 in the [preceding window](../dense1088/README.md). This is a regression to monitor.

| Fresh skill | Previous window change | Current window change |
|---|---:|---:|
| Counting | +71 | −49 |
| Revision | −26 | +60 |
| Arithmetic | −16 | +58 |
| Paired tools | +12 | −33 |
| Weather | +25 | −39 |
| Lookup | −1 | 0 |

Each skill has 1,536 attempts per window. Lookup stayed at 75 correct. The frozen equality scores on equal and unequal strings again moved in opposite directions, with within-seed correlations of −0.497, −0.338 and −0.577.

[Archive receipts](sources.json) · [Round metrics](rounds.csv) · [Skills](skills.csv) · [Windows](windows.csv) · [Training speed](speed.csv) · [Elapsed speed](elapsed.csv) · [Skill contributions](skill-speed.csv) · [Retrieval](needle.csv) · [Frozen transitions](turnover.csv) · [Equality](equality.csv) · [Decisions](decisions.json)

# Round 1216 · 30.48M dense

![Dense training history](curves.svg)

The latest 64 rounds averaged 128.89 fresh answers out of 168, up from 128.67 in the [preceding window](../dense1152/README.md). The gain was 43 hits over 32,256 attempts. Averaging within-seed rates gives **0.00110 additional fresh answers per elapsed second**. Counting and needle retrieval each added 39 hits. The two tool skills together lost 32. Lookup improved from 75 to 86 out of 1,536.

| Seed | Fresh mean /168 | Frozen mean /675 | Elapsed seconds | Fresh gain/s | Frozen endpoint change |
|---|---:|---:|---:|---:|---:|
| 4201 | 136.27 | 539.80 | 205 | +0.00229 | +1 |
| 4202 | 131.67 | 521.83 | 206 | +0.00220 | −46 |
| 4203 | 118.73 | 467.72 | 209 | −0.00120 | 0 |

Seed 4202 averaged 521.83 frozen hits over rounds 1153–1216, up from 520.52. Its final checkpoint fell to 492 from 524 one round earlier. Weather accounts for 28 of the 46 fewer hits relative to round 1152. Check the following window for persistence before interpreting this as sustained forgetting.

Across 64 transitions there were 5,784 gains and 5,829 losses. Among 2,025 seed-question pairs, 511 stayed correct, 174 stayed wrong and 1,340 changed at least once. The frozen equality correlations between correct equal and unequal counts were −0.681, −0.482 and −0.610. The independent [row study](../ROWS.md) used round-512 parents and is excluded from these trajectories. The next scheduled plateau check is 2048.

[Archive receipts](sources.json) · [Round metrics](rounds.csv) · [Skills](skills.csv) · [Windows](windows.csv) · [Training speed](speed.csv) · [Elapsed speed](elapsed.csv) · [Skill contributions](skill-speed.csv) · [Retrieval](needle.csv) · [Frozen transitions](turnover.csv) · [Equality](equality.csv) · [Decisions](decisions.json)

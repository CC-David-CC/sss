# Dense training through round 896

![Learning curves](curves.svg)

The three seeds gained 191 fresh hits over 32,256 attempts between rounds 769–832 and 833–896. Counting recovered 23 after losing 75 in the previous comparison. Lookup lost one and still missed 1,444 of 1,536. Needle retrieval lost 12 on fresh panels even as its frozen accuracy improved by 2.41 percentage points.

| Seed | Fresh /168 before → after | Frozen /675 before → after | Mean lost per round | Elapsed seconds | Fresh gain per second |
|---|---:|---:|---:|---:|---:|
| 4201 | 132.84 → 134.17 | 530.34 → 532.67 | 32.00 | 202 | +0.00657 |
| 4202 | 129.95 → 130.48 | 516.77 → 515.28 | 29.27 | 203 | +0.00262 |
| 4203 | 111.56 → 112.69 | 440.75 → 442.91 | 43.14 | 206 | +0.00546 |

The fresh rates include assessment and checkpoint overhead. Seed 4202 gained on fresh questions despite higher validation loss and a lower frozen window mean. Panel difficulty varies. No new plateau decision before round 1024.

[All rounds](rounds.csv) · [Per skill](skills.csv) · [Window changes](windows.csv) · [Retrieval](needle.csv) · [Training speed](speed.csv) · [Elapsed speed](elapsed.csv) · [Skill contributions](skill-speed.csv) · [Archive receipts](sources.json) · [Decision history](decisions.json) · [Lookup replay](../LOOKUP-DEPTH.md) · [Timing protocol](../dense704/README.md)

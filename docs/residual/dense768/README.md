# Dense training through round 768

![Learning curves](curves.svg)

Across three independently initialized 30.48M models, fresh exact answers increased by 363 across 32,256 attempts compared with rounds 641–704. The same four skills still account for 4,794 of 8,452 misses (56.7%). Reading gained 98 hits and counting gained 74. Lookup gained only 14 and still missed 1,451 out of 1,536.

| Seed | Fresh /168 before → after | Frozen /675 before → after | Lost per round | Seconds | Fresh gain per elapsed second |
|---|---:|---:|---:|---:|---:|
| 4201 | 129.14 → 130.98 | 519.25 → 523.86 | 32.34 | 199 | +0.00927 |
| 4202 | 128.67 → 129.80 | 511.75 → 514.30 | 29.91 | 200 | +0.00563 |
| 4203 | 108.45 → 111.16 | 432.14 → 436.13 | 43.13 | 204 | +0.01325 |

Each comparison uses two adjacent 64-round windows. The elapsed denominator spans runner initialization through final verification. All three seeds improved their average frozen score. The single frozen endpoint changed by −8, +18 and +6 respectively. Seed 4203 improved from 1 to 8 exact retrievals on 448 present-target questions. Seeds 4201 and 4202 scored 263 and 99. The gap remains substantial.

These are interim observations. The next scheduled decision remains round 1024. Fresh panels rotate and item transitions are dependent. No blind results were used.

[All rounds](rounds.csv) · [Per skill](skills.csv) · [Window changes](windows.csv) · [Retrieval](needle.csv) · [Training speed](speed.csv) · [Elapsed speed](elapsed.csv) · [Skill contributions](skill-speed.csv) · [Archive receipts](sources.json) · [Decision history](decisions.json) · [Previous results and reproduction instructions](../dense704/README.md)

[Matched letter and digit test](../LOOKUP-DEPTH.md)

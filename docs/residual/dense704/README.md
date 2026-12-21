# Dense training through round 704

![Learning curves through round 704](curves.svg)

[All rounds](rounds.csv) · [Per-skill counts](skills.csv) · [Window changes](windows.csv) · [Retrieval diagnostics](needle.csv) · [Archive receipts](sources.json)

Compare rounds 577–640 with 641–704 on the original 30.48M dense curriculum. Every seed improved slightly on rotating fresh questions. The next scheduled plateau check remains round 1024.

| Seed | Fresh /168 | Frozen /675 | Lost per round | Present needle hits in latest window |
|---|---:|---:|---:|---:|
| 4201 | 128.67 → 129.14 | 514.06 → 519.25 | 35.53 → 32.97 | 248/448 |
| 4202 | 127.64 → 128.67 | 508.45 → 511.75 | 30.64 → 30.70 | 88/448 |
| 4203 | 108.20 → 108.45 | 425.92 → 432.14 | 45.77 → 44.97 | 1/448 |

Seed 4203 answered 17 of 64 absent probes correctly. Pooling those with present targets obscures its difficulty retrieving an actual value. One successful retrieval warrants replication before concluding a change in strategy. All comparisons here are interim and descriptive.

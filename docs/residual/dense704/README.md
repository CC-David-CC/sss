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

## Fresh answers gained per recorded training second

[All 64-round windows](speed.csv) · [Collector](../../../tools/residual/dense_speed.py)

| Seed | Through 640 | Through 704 | Frozen endpoint change 640 to 704 | Gained / lost transitions |
|---|---:|---:|---:|---:|
| 4201 | +0.00412 | +0.00355 | +24 | 2134 / 2110 |
| 4202 | +0.00482 | +0.00796 | −19 | 1946 / 1965 |
| 4203 | +0.01697 | +0.00182 | +10 | 2888 / 2878 |

Each slope divides the difference between adjacent 64-round means on rotating panels of 168 by the current window's recorded training seconds. Evaluation and restart overhead are outside this timer. Use wall time for operational comparisons. Counts of gained and lost answers include repeated transitions. Seed 4202 improved the most on fresh questions this window and finished below its previous frozen endpoint even as its frozen window average rose.

Reproduce from repository root with `python -BS -m tools.residual.dense_speed docs/residual/dense704/rounds.csv`. Use verified histories from one protocol only. A partial window, discontinuous clock, invalid counts or inconsistent transition fails the export.

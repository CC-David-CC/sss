# Q1 to Q2 with refitted scale at two rates

![Learning rate comparison](scores.svg)

[Study design](../TRANSFER-RATES.md) · [Counts and retention](matrix.csv) · [Audited aggregates](../fixture-v1/rate-ladder-v1.json)

| Seed | Rate | Converted | 1 update | 64 | 128 | Signed at 128 | Fresh at 128 |
|---|---|---:|---:|---:|---:|---:|---:|
| 4201 | 0.00055 | 333 | 334 | 334 | 324 | -4.00 | 87 |
| 4201 | 0.0001375 | 333 | 331 | 349 | 353 | +4.59 | 90 |
| 4202 | 0.00055 | 295 | 292 | 303 | 293 | -13.19 | 81 |
| 4202 | 0.0001375 | 295 | 294 | 313 | 314 | -6.96 | 80 |
| 4203 | 0.00055 | 332 | 330 | 310 | 308 | -8.74 | 77 |
| 4203 | 0.0001375 | 332 | 332 | 324 | 328 | -2.81 | 78 |
| Total | 0.00055 | 960 | 956 | 947 | 925 | -8.64 | 245 |
| Total | 0.0001375 | 960 | 957 | 986 | 995 | -1.73 | 248 |

Frozen results use 675 questions per seed. Each fresh panel has 168 questions. Signed points equal 100 times correct minus wrong divided by the number of frozen questions. Zero means half correct.

## Full rate minus quarter rate

| Seed | Frozen difference | Fresh difference | Fresh percentage points |
|---|---:|---:|---:|
| 4201 | -29 | -3 | -1.79 |
| 4202 | -21 | +1 | +0.60 |
| 4203 | -20 | -1 | -0.60 |
| Total | -70 | -3 | -0.60 |

The three seeds share evaluation questions. The total percentage-point difference equals the equally weighted mean across seeds. Repeated controls reproduced their previous candidate, optimizer, RNG and answer digests. They count once.

# Stay at Q1 at two rates

![Learning rate comparison](scores.svg)

[Study design](../TRANSFER-RATES.md) · [Counts and retention](matrix.csv) · [Audited aggregates](../fixture-v1/rate-stay-v1.json)

| Seed | Rate | Converted | 1 update | 64 | 128 | Signed at 128 | Fresh at 128 |
|---|---|---:|---:|---:|---:|---:|---:|
| 4201 | 0.00055 | 333 | 331 | 335 | 324 | -4.00 | 90 |
| 4201 | 0.0001375 | 333 | 331 | 350 | 355 | +5.19 | 90 |
| 4202 | 0.00055 | 295 | 291 | 311 | 304 | -9.93 | 79 |
| 4202 | 0.0001375 | 295 | 294 | 310 | 313 | -7.26 | 81 |
| 4203 | 0.00055 | 332 | 331 | 303 | 309 | -8.44 | 75 |
| 4203 | 0.0001375 | 332 | 331 | 324 | 328 | -2.81 | 80 |
| Total | 0.00055 | 960 | 953 | 949 | 937 | -7.46 | 244 |
| Total | 0.0001375 | 960 | 956 | 984 | 996 | -1.63 | 251 |

Frozen results use 675 questions per seed. Each fresh panel has 168 questions. Signed points equal 100 times correct minus wrong divided by the number of frozen questions. Zero means half correct.

## Full rate minus quarter rate

| Seed | Frozen difference | Fresh difference | Fresh percentage points |
|---|---:|---:|---:|
| 4201 | -31 | +0 | +0.00 |
| 4202 | -9 | -2 | -1.19 |
| 4203 | -19 | -5 | -2.98 |
| Total | -59 | -7 | -1.39 |

The three seeds share evaluation questions. The total percentage-point difference equals the equally weighted mean across seeds. Repeated controls reproduced their previous candidate, optimizer, RNG and answer digests. They count once.

# Q1 to Q4 at two rates

![Learning rate comparison](scores.svg)

[Study design](../TRANSFER-RATES.md) · [Counts and retention](matrix.csv) · [Audited aggregates](../fixture-v1/rate-jump-v1.json)

| Seed | Rate | Converted | 1 update | 64 | 128 | Signed at 128 | Fresh at 128 |
|---|---|---:|---:|---:|---:|---:|---:|
| 4201 | 0.00055 | 336 | 110 | 47 | 73 | -78.37 | 21 |
| 4201 | 0.0001375 | 336 | 310 | 115 | 172 | -49.04 | 39 |
| 4202 | 0.00055 | 295 | 79 | 39 | 56 | -83.41 | 14 |
| 4202 | 0.0001375 | 295 | 276 | 154 | 170 | -49.63 | 41 |
| 4203 | 0.00055 | 332 | 116 | 40 | 51 | -84.89 | 14 |
| 4203 | 0.0001375 | 332 | 309 | 114 | 144 | -57.33 | 36 |
| Total | 0.00055 | 963 | 305 | 126 | 180 | -82.22 | 49 |
| Total | 0.0001375 | 963 | 895 | 383 | 486 | -52.00 | 116 |

Frozen results use 675 questions per seed. Each fresh panel has 168 questions. Signed points equal 100 times correct minus wrong divided by the number of frozen questions. Zero means half correct.

## Full rate minus quarter rate

| Seed | Frozen difference | Fresh difference | Fresh percentage points |
|---|---:|---:|---:|
| 4201 | -99 | -18 | -10.71 |
| 4202 | -114 | -27 | -16.07 |
| 4203 | -93 | -22 | -13.10 |
| Total | -306 | -67 | -13.29 |

The three seeds share evaluation questions. The total percentage-point difference equals the equally weighted mean across seeds. Repeated controls reproduced their previous candidate, optimizer, RNG and answer digests. They count once.

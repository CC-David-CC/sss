# First switch from Q1

![Matched diagnostic](scores.svg)

[All measurements](../fixture-v1/first-audit-v1.json) · [Matrix CSV](matrix.csv) · [Study design](../PRECISION-LADDER.md) · [Q2 controls](../TERNARY-SCREEN.md)

## Frozen and fresh results

Each row starts with a trained Q1 model. Frozen counts are out of 675 per seed or 2,025 in total. Fresh counts are out of 168 or 504. The fresh questions change between rounds. Within a seed and round, every treatment sees the same questions.

| Treatment | Seed | Q1 start | Converted | 1 update | 64 | 128 | Signed at 128 | Fresh at 128 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Stay Q1 | 4201 | 333 | 333 | 331 | 350 | 355 | +5.19 | 90 |
| Stay Q1 | 4202 | 295 | 295 | 294 | 310 | 313 | -7.26 | 81 |
| Stay Q1 | 4203 | 332 | 332 | 331 | 324 | 328 | -2.81 | 80 |
| Stay Q1 | Total | 960 | 960 | 956 | 984 | 996 | -1.63 | 251 |
| Q1 to Q2 | 4201 | 333 | 333 | 334 | 48 | 7 | -97.93 | 2 |
| Q1 to Q2 | 4202 | 295 | 295 | 296 | 49 | 14 | -95.85 | 4 |
| Q1 to Q2 | 4203 | 332 | 332 | 328 | 73 | 8 | -97.63 | 0 |
| Q1 to Q2 | Total | 960 | 960 | 958 | 170 | 29 | -97.14 | 6 |
| Q1 to Q3 | 4201 | 333 | 333 | 311 | 123 | 132 | -60.89 | 30 |
| Q1 to Q3 | 4202 | 295 | 295 | 271 | 134 | 157 | -53.48 | 36 |
| Q1 to Q3 | 4203 | 332 | 330 | 303 | 110 | 141 | -58.22 | 29 |
| Q1 to Q3 | Total | 960 | 958 | 885 | 367 | 430 | -57.53 | 95 |
| Q1 to Q4 | 4201 | 333 | 336 | 310 | 115 | 172 | -49.04 | 39 |
| Q1 to Q4 | 4202 | 295 | 295 | 276 | 154 | 170 | -49.63 | 41 |
| Q1 to Q4 | 4203 | 332 | 332 | 309 | 114 | 144 | -57.33 | 36 |
| Q1 to Q4 | Total | 960 | 963 | 895 | 383 | 486 | -52.00 | 116 |

## What changed from the Q1 start?

Retained, lost and gained use the same frozen question IDs before training and after 128 updates. Zero weights count matrix entries out of 30,474,240 per seed. Range is the median ratio of the largest representable magnitude in a group to its original Q1 magnitude, averaged across seeds in total rows. The multipliers on stored scales for Q1 through Q4 are 1, 1, 3 and 7.

| Treatment | Seed | Retained | Lost | Gained | Zero weights | Range |
|---|---:|---:|---:|---:|---:|---:|
| Stay Q1 | 4201 | 313 | 20 | 42 | 0 | 0.9994× |
| Stay Q1 | 4202 | 271 | 24 | 42 | 0 | 0.9994× |
| Stay Q1 | 4203 | 292 | 40 | 36 | 0 | 0.9993× |
| Stay Q1 | Total | 876 | 84 | 120 | 0 | 0.9994× |
| Q1 to Q2 | 4201 | 4 | 329 | 3 | 129 | 2.1522× |
| Q1 to Q2 | 4202 | 9 | 286 | 5 | 178 | 2.1270× |
| Q1 to Q2 | 4203 | 6 | 326 | 2 | 188 | 2.1354× |
| Q1 to Q2 | Total | 19 | 941 | 10 | 495 | 2.1382× |
| Q1 to Q3 | 4201 | 97 | 236 | 35 | 2,686,545 | 1.5950× |
| Q1 to Q3 | 4202 | 113 | 182 | 44 | 2,689,003 | 1.5968× |
| Q1 to Q3 | 4203 | 114 | 218 | 27 | 2,702,476 | 1.5974× |
| Q1 to Q3 | Total | 324 | 636 | 106 | 8,078,024 | 1.5964× |
| Q1 to Q4 | 4201 | 140 | 193 | 32 | 576,348 | 1.4838× |
| Q1 to Q4 | 4202 | 135 | 160 | 35 | 576,604 | 1.4831× |
| Q1 to Q4 | 4203 | 119 | 213 | 25 | 581,937 | 1.4839× |
| Q1 to Q4 | Total | 394 | 566 | 92 | 1,734,889 | 1.4836× |

The original round-256 scores on the training host were 336, 295 and 331. Replaying the same decoded checkpoints on the RTX 3070 produced 333, 295 and 332. Comparisons use that replay throughout. The reason for the small host difference is unresolved.

Each diagnostic includes three training seeds. Treat the repeated items as dependent. Signed zero means half correct, with no inference about chance performance. The two-round observations do not establish long-run accuracy, equivalence or a ceiling.

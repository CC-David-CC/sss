# Q2 scale and rounding

![Matched diagnostic](scores.svg)

[All measurements](../fixture-v1/ternary-audit-v1.json) · [Matrix CSV](matrix.csv) · [Study design](../PRECISION-LADDER.md) · [Q2 controls](../TERNARY-SCREEN.md)

## Frozen and fresh results

Each row starts with a trained Q1 model. Frozen counts are out of 675 per seed or 2,025 in total. Fresh counts are out of 168 or 504. The fresh questions change between rounds. Within a seed and round, every treatment sees the same questions.

| Treatment | Seed | Q1 start | Converted | 1 update | 64 | 128 | Signed at 128 | Fresh at 128 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Nearest / max | 4201 | 333 | 333 | 334 | 48 | 7 | -97.93 | 2 |
| Nearest / max | 4202 | 295 | 295 | 296 | 49 | 14 | -95.85 | 4 |
| Nearest / max | 4203 | 332 | 332 | 328 | 73 | 8 | -97.63 | 0 |
| Nearest / max | Total | 960 | 960 | 958 | 170 | 29 | -97.14 | 6 |
| Nearest / refit | 4201 | 333 | 333 | 331 | 349 | 353 | +4.59 | 90 |
| Nearest / refit | 4202 | 295 | 295 | 294 | 313 | 314 | -6.96 | 80 |
| Nearest / refit | 4203 | 332 | 332 | 332 | 324 | 328 | -2.81 | 78 |
| Nearest / refit | Total | 960 | 960 | 957 | 986 | 995 | -1.73 | 248 |
| Random / max | 4201 | 333 | 333 | 312 | 73 | 104 | -69.19 | 18 |
| Random / max | 4202 | 295 | 295 | 275 | 79 | 78 | -76.89 | 21 |
| Random / max | 4203 | 332 | 332 | 293 | 79 | 119 | -64.74 | 32 |
| Random / max | Total | 960 | 960 | 880 | 231 | 301 | -70.27 | 71 |
| Random / refit | 4201 | 333 | 333 | 308 | 53 | 83 | -75.41 | 23 |
| Random / refit | 4202 | 295 | 295 | 273 | 61 | 89 | -73.63 | 21 |
| Random / refit | 4203 | 332 | 332 | 289 | 58 | 100 | -70.37 | 27 |
| Random / refit | Total | 960 | 960 | 870 | 172 | 272 | -73.14 | 71 |

## What changed from the Q1 start?

Retained, lost and gained use the same frozen question IDs before training and after 128 updates. Zero weights count matrix entries out of 30,474,240 per seed. Range is the median ratio of the largest representable magnitude in a group to its original Q1 magnitude, averaged across seeds in total rows. The multipliers on stored scales for Q1 through Q4 are 1, 1, 3 and 7.

| Treatment | Seed | Retained | Lost | Gained | Zero weights | Range |
|---|---:|---:|---:|---:|---:|---:|
| Nearest / max | 4201 | 4 | 329 | 3 | 129 | 2.1522× |
| Nearest / max | 4202 | 9 | 286 | 5 | 178 | 2.1270× |
| Nearest / max | 4203 | 6 | 326 | 2 | 188 | 2.1354× |
| Nearest / max | Total | 19 | 941 | 10 | 495 | 2.1382× |
| Nearest / refit | 4201 | 312 | 21 | 41 | 44,967 | 0.9995× |
| Nearest / refit | 4202 | 270 | 25 | 44 | 45,234 | 0.9995× |
| Nearest / refit | 4203 | 292 | 40 | 36 | 45,478 | 0.9993× |
| Nearest / refit | Total | 874 | 86 | 121 | 135,679 | 0.9994× |
| Random / max | 4201 | 76 | 257 | 28 | 11,463,026 | 1.6661× |
| Random / max | 4202 | 61 | 234 | 17 | 11,414,581 | 1.6605× |
| Random / max | 4203 | 89 | 243 | 30 | 11,461,646 | 1.6653× |
| Random / max | Total | 226 | 734 | 75 | 34,339,253 | 1.6640× |
| Random / refit | 4201 | 62 | 271 | 21 | 13,232,306 | 0.9154× |
| Random / refit | 4202 | 68 | 227 | 21 | 13,188,153 | 0.9164× |
| Random / refit | 4203 | 72 | 260 | 28 | 13,232,301 | 0.9152× |
| Random / refit | Total | 202 | 758 | 70 | 39,652,760 | 0.9157× |

The original round-256 scores on the training host were 336, 295 and 331. Replaying the same decoded checkpoints on the RTX 3070 produced 333, 295 and 332. Comparisons use that replay throughout. The reason for the small host difference is unresolved.

Each diagnostic includes three training seeds. Treat the repeated items as dependent. Signed zero means half correct, with no inference about chance performance. The two-round observations do not establish long-run accuracy, equivalence or a ceiling.

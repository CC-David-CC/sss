# What lasted after training continued?

[Read the experiment](README.md) · [Every reading](readings.csv) · [Counts](counts.json)

All results here use symbolic reads. Each selector had 2,377 parameters. Strict success requires all eight paths on one ordered anchor. The fresh development panel contains 384 anchors in four episodes. Several views recur across anchors.

## Same fresh anchors at two readings

The first retention column intersects 9,216 with 12,288. The second intersects 36,864 with 49,152. A gain or loss is relative to the earlier reading of the second pair. A dash in the first-perfect column means no recorded perfect reading.

| Seed | Layout | Help | First 384 | Kept at 12,288 | Kept at 49,152 | Gained | Lost | Last |
|---|---|---|---:|---:|---:|---:|---:|---:|
| 8212 | Flat | Action only | – | 216 | 220 | 50 | 28 | 270 |
| 8212 | Flat | Always | – | 236 | 198 | 38 | 40 | 236 |
| 8212 | Flat | Fade | – | 242 | 214 | 46 | 18 | 260 |
| 8212 | Flat | Shuffled | – | 268 | 204 | 52 | 34 | 256 |
| 8212 | Aligned | Action only | 768 | 384 | 0 | 0 | 384 | 0 |
| 8212 | Aligned | Always | 768 | 384 | 384 | 0 | 0 | 384 |
| 8212 | Aligned | Fade | 768 | 384 | 0 | 0 | 384 | 0 |
| 8212 | Aligned | Shuffled | 1,536 | 384 | 384 | 0 | 0 | 384 |
| 8213 | Flat | Action only | – | 172 | 164 | 48 | 30 | 212 |
| 8213 | Flat | Always | – | 158 | 164 | 28 | 24 | 192 |
| 8213 | Flat | Fade | – | 158 | 148 | 22 | 40 | 170 |
| 8213 | Flat | Shuffled | – | 208 | 198 | 36 | 2 | 234 |
| 8213 | Aligned | Action only | 384 | 384 | 0 | 0 | 384 | 0 |
| 8213 | Aligned | Always | 384 | 384 | 0 | 0 | 384 | 0 |
| 8213 | Aligned | Fade | 384 | 384 | 384 | 0 | 0 | 384 |
| 8213 | Aligned | Shuffled | 768 | 384 | 384 | 0 | 0 | 384 |
| 8214 | Flat | Action only | – | 164 | 172 | 16 | 32 | 188 |
| 8214 | Flat | Always | – | 180 | 134 | 24 | 46 | 158 |
| 8214 | Flat | Fade | – | 178 | 140 | 28 | 60 | 168 |
| 8214 | Flat | Shuffled | – | 136 | 162 | 28 | 14 | 190 |
| 8214 | Aligned | Action only | 1,536 | 384 | 0 | 0 | 0 | 0 |
| 8214 | Aligned | Always | 768 | 384 | 384 | 0 | 0 | 384 |
| 8214 | Aligned | Fade | 768 | 384 | 384 | 0 | 0 | 384 |
| 8214 | Aligned | Shuffled | 1,536 | 384 | 384 | 0 | 0 | 384 |

## Final intervention checks

Both columns for the fact edits require a correct base and edited path. The last two columns change only what the selector sees. Denied gives 1,536 correct answers out of 3,072 and zero switch pairs for every model. Counts below are all out of 384.

| Seed | Layout | Help | Both switch | Both stay | Both rename | Strict denied | Strict shifted |
|---|---|---|---:|---:|---:|---:|---:|
| 8212 | Flat | Action only | 336 | 336 | 328 | 0 | 36 |
| 8212 | Flat | Always | 312 | 328 | 298 | 0 | 16 |
| 8212 | Flat | Fade | 332 | 342 | 312 | 0 | 38 |
| 8212 | Flat | Shuffled | 328 | 320 | 316 | 0 | 36 |
| 8212 | Aligned | Action only | 0 | 192 | 192 | 0 | 0 |
| 8212 | Aligned | Always | 384 | 384 | 384 | 0 | 40 |
| 8212 | Aligned | Fade | 0 | 96 | 96 | 0 | 0 |
| 8212 | Aligned | Shuffled | 384 | 384 | 384 | 0 | 40 |
| 8213 | Flat | Action only | 284 | 316 | 290 | 0 | 42 |
| 8213 | Flat | Always | 280 | 286 | 300 | 0 | 30 |
| 8213 | Flat | Fade | 276 | 284 | 296 | 0 | 30 |
| 8213 | Flat | Shuffled | 312 | 308 | 298 | 0 | 32 |
| 8213 | Aligned | Action only | 0 | 192 | 192 | 0 | 0 |
| 8213 | Aligned | Always | 0 | 96 | 96 | 0 | 0 |
| 8213 | Aligned | Fade | 384 | 384 | 384 | 0 | 40 |
| 8213 | Aligned | Shuffled | 384 | 384 | 384 | 0 | 40 |
| 8214 | Flat | Action only | 284 | 298 | 280 | 0 | 40 |
| 8214 | Flat | Always | 268 | 272 | 280 | 0 | 36 |
| 8214 | Flat | Fade | 264 | 280 | 288 | 0 | 36 |
| 8214 | Flat | Shuffled | 288 | 308 | 286 | 0 | 38 |
| 8214 | Aligned | Action only | 0 | 192 | 192 | 0 | 0 |
| 8214 | Aligned | Always | 384 | 384 | 384 | 0 | 40 |
| 8214 | Aligned | Fade | 384 | 384 | 384 | 0 | 40 |
| 8214 | Aligned | Shuffled | 384 | 384 | 384 | 0 | 40 |

## Cost per run

Every row covers 49,152 optimizer updates, 786,432 practice presentations and 17 saved readings. Total interval time includes optimization, measurement, saves and immediate restore checks. It excludes shared setup, separate testing and archival. Hardware throughput and live reader latency require separate measurements. The flat and aligned layouts take different amounts of arithmetic per example.

| Seed | Layout | Help | Train s | Evaluate s | Save and restore s | Intervals s |
|---|---|---|---:|---:|---:|---:|
| 8212 | Flat | Action only | 79.66 | 0.09 | 0.18 | 80.94 |
| 8212 | Flat | Always | 79.92 | 0.09 | 0.18 | 80.20 |
| 8212 | Flat | Fade | 80.05 | 0.09 | 0.18 | 80.33 |
| 8212 | Flat | Shuffled | 79.82 | 0.09 | 0.18 | 80.10 |
| 8212 | Aligned | Action only | 86.77 | 0.46 | 0.18 | 88.47 |
| 8212 | Aligned | Always | 86.66 | 0.45 | 0.18 | 87.33 |
| 8212 | Aligned | Fade | 86.80 | 0.45 | 0.18 | 87.46 |
| 8212 | Aligned | Shuffled | 87.35 | 0.45 | 0.18 | 88.01 |
| 8213 | Flat | Action only | 79.54 | 0.09 | 0.18 | 80.83 |
| 8213 | Flat | Always | 79.58 | 0.09 | 0.18 | 79.87 |
| 8213 | Flat | Fade | 79.69 | 0.09 | 0.18 | 79.98 |
| 8213 | Flat | Shuffled | 79.87 | 0.09 | 0.18 | 80.16 |
| 8213 | Aligned | Action only | 85.60 | 0.45 | 0.18 | 86.26 |
| 8213 | Aligned | Always | 85.59 | 0.46 | 0.18 | 86.25 |
| 8213 | Aligned | Fade | 85.58 | 0.46 | 0.18 | 87.26 |
| 8213 | Aligned | Shuffled | 86.05 | 0.45 | 0.18 | 86.71 |
| 8214 | Flat | Action only | 79.82 | 0.09 | 0.18 | 80.11 |
| 8214 | Flat | Always | 79.67 | 0.09 | 0.18 | 79.96 |
| 8214 | Flat | Fade | 79.79 | 0.09 | 0.18 | 81.08 |
| 8214 | Flat | Shuffled | 80.15 | 0.09 | 0.18 | 80.44 |
| 8214 | Aligned | Action only | 86.58 | 0.45 | 0.18 | 87.23 |
| 8214 | Aligned | Always | 86.11 | 0.45 | 0.18 | 86.77 |
| 8214 | Aligned | Fade | 86.20 | 0.46 | 0.18 | 87.89 |
| 8214 | Aligned | Shuffled | 86.55 | 0.48 | 0.18 | 87.23 |

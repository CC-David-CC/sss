# Useful learning per second

[Collector](../../tools/residual/learning_speed.py) · [Previous window](transfer-272/README.md)

For a 16-round continuation, subtract the preceding 16-round mean fresh score from the current mean and divide by the change in the runner's cumulative seconds between endpoints. Units are additional exact answers per panel of 168 per recorded second. Panels rotate. This is an observed slope, sensitive to prior damage, panel variation and timing. Keep absolute fresh score and frozen endpoint change beside it. Lost and gained count transitions and can include the same item many times. No cross-device ranking.

Run `python -BS -m tools.residual.learning_speed 288 transfer-272 transfer-288 new.csv` from a checkout with both receipt directories supplied as paths. The collector checks matched inputs across arms, source configuration, round continuity, tokens, counts and timing. Missing stages remain pending.

## Interim seed 4201, rounds 273–288

| Path | Prior fresh | Fresh | Seconds | Gain per second | Frozen net /675 | Lost | Gained |
|---|---:|---:|---:|---:|---:|---:|---:|
| Stay Q1 | 92.50 | 93.56 | 183.00 | +0.0058 | −7 | 381 | 374 |
| Direct to Q4 at 257 | 61.19 | 83.81 | 189.07 | +0.1197 | +46 | 1148 | 1194 |
| Q2 at 257 then Q3 at 273 | 93.13 | 57.38 | 190.98 | −0.1872 | −85 | 1429 | 1344 |

The fastest recovery still trails staying at Q1. All three arms began at the same Q1 parent. Compare the common starting point and total time through round 304 before choosing a path. Two seeds remain pending in this snapshot.

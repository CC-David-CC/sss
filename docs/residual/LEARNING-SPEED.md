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

## Does the recovery pay for the switch?

[All nine measurements through 272](transfer-272/from-parent.csv) · [Cumulative collector](../../tools/residual/from_parent.py)

Subtract the fresh average over 241–256 from the latest 16-round average and divide by all recorded continuation seconds since 256. This includes poor early rounds in the time budget. It excludes downtime and external archiving. The secondary replay column uses a single fresh panel evaluated with the restored parent on the continuation machine. The two baselines have different sampling noise and may differ across hardware.

| Through 272, fresh answers gained per minute | 4201 | 4202 | 4203 |
|---|---:|---:|---:|
| Stay Q1 | +2.68 | +1.22 | +1.46 |
| Direct Q4 | −7.47 | −6.64 | −6.09 |
| Refit Q2 | +2.83 | +1.15 | +1.24 |

Both baselines agree on the sign in all nine cells. The small Q1 versus Q2 differences change direction across seeds. Frozen counts compare with the restored model because its initial scores were 333, 295 and 332, versus 336, 295 and 331 historically. The worst round after switching directly to Q4 fell 218, 141 and 218 answers below replay respectively.

For 4201 through 288, staying at Q1 gained 1.51 fresh answers per minute since 256. Direct Q4 recovered to −0.10 per minute over the whole interval, despite gaining 7.18 per minute in its second half. Using the single replay panel instead gives +2.73 and +1.09 respectively. The Q3 path lost 4.32 per minute against the historical window. This seed alone cannot settle the choice.

Run `python -BS -m tools.residual.from_parent new.csv docs/residual/transfer-272` and append subsequent stage directories in order for longer horizons. Parent clocks are cumulative seconds from round 256 after verifying each archive with root_proof. Missing stage numbers prevent a rate calculation.

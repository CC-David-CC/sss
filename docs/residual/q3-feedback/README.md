# Does carrying Q3 rounding error help?

[Protocol](../Q3-REVERSAL.md) · [Seed 4201 verified comparison](compare-4201-288.json) · [Timing](time4201-288.csv)

In the first matched seed, FP32 correction improved the average by 4.125 fresh answers per panel of 168 and cost three extra elapsed seconds. The Q2 parent averaged 93.125. Both paths lost substantial capability.

| Rounds 273–288 | Mean fresh | Frozen endpoint /675 | Always correct | Lost transitions | Elapsed seconds |
|---|---:|---:|---:|---:|---:|
| Direct Q3 | 57.375 | 279 | 27 | 1,429 | 266 |
| Q3 with FP32 correction | 61.500 | 297 | 26 | 1,420 | 269 |

Direct Q3 reproduced all 16 original candidate digests and hit sets. Both paths matched on conversion, first update, lessons and probes. FP32 correction preserved one fewer always-correct item. One seed gives no reliable estimate of the effect across initializations. No qualification change.

## Two-round restart diagnostic

Each off and FP32 arm ran one round, saved state, restarted and ran a second round. Each direct replay matched both original Q3 checkpoints on candidate identity and hit sets. The corrected jobs matched their conversion and first update. The two-round window has extra startup cost.

| Seed and receipt | Direct fresh | Corrected fresh | Frozen endpoint difference | Elapsed seconds direct / corrected |
|---|---:|---:|---:|---:|
| [4201](compare-4201-274.json) | 33.5 | 35 | +2 | [51 / 54](time4201-274.csv) |
| [4202](compare-4202-274.json) | 29.5 | 34.5 | −8 | [58 / 55](time4202-274.csv) |
| [4203](compare-4203-274.json) | 30.5 | 36.5 | +11 | [57 / 57](time4203-274.csv) |

The mean gain was 4.17 fresh answers per panel. All three corrected arms remained well below their own Q2 starting averages. This early diagnostic shares rounds with the primary comparison and supplies no independent replication of it.

## Second full replication

[Seed 4202 comparison](compare-4202-288.json) · [Timing](time4202-288.csv)

Over rounds 273–288 direct Q3 averaged 52.6875 fresh hits versus 58 with correction, a gain of 5.3125. Elapsed time was 261 versus 262 seconds. The correction endpoint had 25 more frozen hits and six more always-correct items. It also lost 27 more items across all transitions, with repeated losses counted. Both trajectories remained below the Q2 parent mean of 82. The two-round frozen deficit reversed by the endpoint.

## Three matched seeds

[Seed 4203 comparison](compare-4203-288.json) and [timing](time4203-288.csv). Correction yielded 5.25 extra fresh answers, 19 extra endpoint hits, five extra always-correct items and 39 extra losses. It finished five seconds sooner.

| Measure | Direct Q3 | FP32 carry |
|---|---:|---:|
| Mean fresh /168 | 54.73 | 59.63 |
| Mean prior Q2 /168 | 86.31 | 86.31 |
| Total wall seconds | 799 | 798 |
| Net frozen change across seeds | −183 | −121 |
| Lost transitions | 3996 | 4053 |
| Always correct across seeds | 63 | 73 |

The paired mean advantage of 4.90 fresh answers came at similar measured time. This is partial recovery. Both arms have negative fresh change from the prior window in every seed. The windows contain different fresh questions. For measuring useful learning per second, report each signed change alongside time and compare against continuing the parent. Dividing a loss by elapsed time alone can reward slower runs. Three seeds are exploratory.

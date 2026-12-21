# Does carrying Q3 rounding error help?

[Protocol](../Q3-REVERSAL.md) · [Seed 4201 verified comparison](compare-4201-288.json) · [Timing](time4201-288.csv)

In the first matched seed, FP32 correction improved the average by 4.125 fresh answers per panel of 168 and cost three extra elapsed seconds. The Q2 parent averaged 93.125. Both paths lost substantial capability.

| Rounds 273–288 | Mean fresh | Frozen endpoint /675 | Always correct | Lost transitions | Elapsed seconds |
|---|---:|---:|---:|---:|---:|
| Direct Q3 | 57.375 | 279 | 27 | 1,429 | 266 |
| Q3 with FP32 correction | 61.500 | 297 | 26 | 1,420 | 269 |

Direct Q3 reproduced all 16 original candidate digests and hit sets. Both paths matched on conversion, first update, lessons and probes. FP32 correction preserved one fewer always-correct item. One seed gives no reliable estimate of the effect across initializations. Seeds 4202 and 4203 are pending. No qualification change.

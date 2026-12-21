# Round 1600 · 30.48M dense

![Three-seed learning curves](curves.svg)

Fresh exact increased from 131.17 to 131.27 per 168. This is 20 additional hits across 32,256 attempts, with an equal-seed mean of +0.00051 answers per runner second. Seed 4203 gained 93 hits while seeds 4201 and 4202 lost 18 and 55. Needle gained 36 and math lost 36. Frozen transitions counted 5,424 gains and 5,389 losses. Interim metrics leave the previous decision unchanged until the round 2048 assessment.

| Seed | Fresh mean /168 | Frozen mean /675 | Runner seconds | Fresh gain/s | Frozen endpoint change |
|---|---:|---:|---:|---:|---:|
| 4201 | 135.11 | 545.84 | 210 | −0.00134 | +7 |
| 4202 | 132.78 | 525.98 | 205 | −0.00419 | +7 |
| 4203 | 125.92 | 498.55 | 206 | +0.00705 | +21 |

Lookup scored 94/1536 on fresh questions. Of 102 frozen lookup gains during rounds 1537–1568, 29 were correct 32 rounds later and zero stayed correct throughout. Across all skills 312 of 2,754 gains stayed correct through 32 rounds. [Event counts](../persistence/1600.csv) · [Query representation diagnostic](../query-readout/README.md)

[Archive receipts](sources.json) · [Round metrics](rounds.csv) · [Skills](skills.csv) · [Windows](windows.csv) · [Training speed](speed.csv) · [Elapsed speed](elapsed.csv) · [Skill contributions](skill-speed.csv) · [Retrieval](needle.csv) · [Frozen transitions](turnover.csv) · [Equality](equality.csv) · [Decisions](decisions.json)

## A limit of the argument-name constraint

At seed 4201 round 1544, CPU FP32 replay matched 25/32 Weather, 0/32 paired tools and 8/32 box reading. The [key-only rule](../schema-key/README.md) recovered zero answers. Each of the 56 incorrect paired-tool and box transcripts had at least two supervised token errors. Correcting a single key cannot guarantee valid calls. Replay with checkpoint SHA-256 `a2a2abe63c20a05c0d1af3dfc8c1d63f03682b3257c9dfc8137c0f3ff3483101` and this seed's archive receipt.

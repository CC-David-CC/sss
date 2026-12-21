# Round 1792 · 30.48M dense

![Three-seed learning curves](curves.svg)

Fresh accuracy rose from 131.94 to 132.49 per 168. Across 32,256 attempts the weakest seed gained 116 hits while the other two together lost 10. Each seed took 206 runner seconds. Mean change was +0.00268 answers per second on a 168-question scale. The [previous three-window analysis](../dense1728/README.md#who-is-still-learning) also found most improvement came from seed 4203. This is a descriptive interim result before the round 2048 decision.

| Seed | Fresh mean /168 | Frozen mean /675 | Fresh gain/s | Frozen endpoint change |
|---|---:|---:|---:|---:|
| 4201 | 136.19 | 545.17 | −0.00137 | +21 |
| 4202 | 133.28 | 528.66 | +0.00061 | −12 |
| 4203 | 128.00 | 500.61 | +0.00880 | +3 |

Counting gained 75 fresh hits. Lookup gained 31 to reach 119/1536. Weather lost 23 and paired tools lost 31. Frozen transitions recorded 5,478 gains and 5,466 losses. Of 139 frozen lookup gains in rounds 1729–1760, 17 were correct 32 rounds later and zero stayed correct for even eight consecutive subsequent rounds. Across all skills 326 of 2,720 gains persisted for 32 rounds. [Persistence](../persistence/1792.csv)

A [fixed call envelope](../schema-key/README.md#closing-the-declared-call) recovered 11/32 synthetic Weather transcripts during the round 1748 collapse in seed 4201. The official score remains zero.

[Archive receipts](sources.json) · [Round metrics](rounds.csv) · [Skills](skills.csv) · [Windows](windows.csv) · [Training speed](speed.csv) · [Elapsed speed](elapsed.csv) · [Skill contributions](skill-speed.csv) · [Retrieval](needle.csv) · [Frozen transitions](turnover.csv) · [Equality](equality.csv) · [Decisions](decisions.json)

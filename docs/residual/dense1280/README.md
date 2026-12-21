# Round 1280 · 30.48M dense

![Dense training history](curves.svg)

Mean fresh answers rose from 128.89 to 129.22 per 168. Across 32,256 fresh attempts the latest 64 rounds gained 64 hits, averaging **0.00166 additional correct answers per elapsed second** across seeds. The first seed lost 68 hits while the other two gained 55 and 77. Lookup scored 73/1536. This interim report preserves the round-1024 decision. The next scheduled plateau check is 2048.

| Seed | Fresh mean /168 | Frozen mean /675 | Elapsed seconds | Fresh gain/s | Frozen endpoint change |
|---|---:|---:|---:|---:|---:|
| 4201 | 135.20 | 543.84 | 207 | −0.00513 | +1 |
| 4202 | 132.53 | 521.66 | 204 | +0.00421 | +38 |
| 4203 | 119.94 | 475.94 | 204 | +0.00590 | +13 |

Window means compare rounds 1217–1280 to 1153–1216. Frozen endpoints gained 52 after 5,652 acquisitions and 5,600 losses. Of 2,025 seed-question pairs, 546 stayed correct throughout, 166 stayed wrong and 1,313 changed at least once.

## Tool failures recurred

The [round-1216 Weather failure](../dense1216/README.md#why-weather-reached-zero) on seed 4202 recovered immediately. At 1238 both Weather and paired tools dropped to zero on both panels. Box reading fell sharply at the same checkpoint. The following round recovered. These are synthetic structured responses scored without any external tool calls. The earlier namespace error does not establish the cause at 1238.

| Seed 4202 round | Weather frozen /32 | Weather fresh /8 | Paired tools frozen /32 | Box reading frozen /32 |
|---|---:|---:|---:|---:|
| 1237 | 31 | 6 | 32 | 32 |
| 1238 | 0 | 0 | 0 | 8 |
| 1239 | 31 | 8 | 32 | 32 |

Weather scored 30/32 frozen and 8/8 fresh at 1217, 32/32 and 8/8 at 1218, and 31/32 and 8/8 at 1280. Paired tools also reached zero on both panels for seed 4201 at 1257 and seed 4202 at 1234 and 1267. This recurrence motivates recording first disagreements at evaluation time before the rolling checkpoint is replaced.

[Archive receipts](sources.json) · [Round metrics](rounds.csv) · [Skills](skills.csv) · [Windows](windows.csv) · [Training speed](speed.csv) · [Elapsed speed](elapsed.csv) · [Skill contributions](skill-speed.csv) · [Retrieval](needle.csv) · [Frozen transitions](turnover.csv) · [Equality](equality.csv) · [Decisions](decisions.json)

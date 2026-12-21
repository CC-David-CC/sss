# Round 1408 · 30.48M dense

![Three-seed curves](curves.svg)

Mean validation loss improved for each seed, while fresh exact answers slipped from 130.24 to 130.17 per 168. The latest 64 rounds lost 14 hits overall across 32,256 fresh attempts relative to the previous window. Mean change was −0.00038 answers per elapsed runner second. Equality lost 63 hits and counting lost 32. Math gained 43 and reading gained 28. Lookup scored 75/1536. Frozen transitions included 5,349 gains and 5,341 losses. This interim observation leaves the round 1024 decision intact until the round 2048 check.

| Seed | Fresh mean /168 | Frozen mean /675 | Runner seconds | Fresh gain/s | Frozen endpoint change |
|---|---:|---:|---:|---:|---:|
| 4201 | 135.78 | 547.39 | 205 | −0.00213 | +4 |
| 4202 | 132.63 | 524.39 | 203 | −0.00331 | −7 |
| 4203 | 122.09 | 484.14 | 207 | +0.00430 | +11 |

## One shared failure in two tool skills

For seed 4202, paired calls at rounds 1354–1356 scored 32, 0 and 32 out of 32 frozen and 8, 0 and 8 out of 8 fresh. An independent CPU FP32 replay of round 1355 reproduced frozen scores of 0/32 paired calls, 8/32 box reading and 14/32 Weather.

All 32 paired failures and 24 box failures had exactly one error with correct prefixes. At token 21 of the first supervised span, the model emitted ASCII 34 (quotation mark) instead of 108 (lowercase L), cutting short the fixed argument name `label`. This suggests testing schema constraints separately. These observations establish neither free-running recovery nor correct tool execution. All original scores stand.

Use the [previous replay instructions](../dense1344/README.md) with the round 1355 capture, seed 4202 [archive receipt](sources.json) and checkpoint SHA-256 `cc8ccb94dfbce7dc1fd060f1f9fc69b8a6c3e555b8108f17a6dd56cd4044ab58`.

[Round metrics](rounds.csv) · [Skills](skills.csv) · [Windows](windows.csv) · [Training speed](speed.csv) · [Elapsed speed](elapsed.csv) · [Skill contributions](skill-speed.csv) · [Retrieval](needle.csv) · [Frozen transitions](turnover.csv) · [Equality](equality.csv) · [Decisions](decisions.json)

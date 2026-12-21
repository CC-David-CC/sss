# Round 1536 · 30.48M dense

![Three-seed curves](curves.svg)

Mean fresh exact rose from 131.10 to 131.17 per 168. A net gain of 13 hits across 32,256 fresh attempts corresponds to an equal-seed mean of 0.00034 answers per elapsed second. Math gained 58 hits and paired tools gained 33, while primer lost 68 and brackets lost 31. Across successive rounds there were 5,311 gains and 5,301 losses on the frozen panel. The next scheduled plateau assessment is round 2048.

| Seed | Fresh mean /168 | Frozen mean /675 | Runner seconds | Fresh gain/s | Frozen endpoint change |
|---|---:|---:|---:|---:|---:|
| 4201 | 135.39 | 544.28 | 206 | −0.00425 | +18 |
| 4202 | 133.64 | 526.75 | 205 | +0.00541 | −1 |
| 4203 | 124.47 | 494.77 | 208 | −0.00015 | −7 |

Lookup improved from 75 to 96 hits out of 1,536 fresh attempts. Of 89 frozen lookup gain events during rounds 1473–1504, 24 were correct 32 rounds later. None stayed correct throughout. Across all skills 346 of 2,691 gains persisted uninterrupted for 32 rounds. [Persistence counts](../persistence/1536.csv)

At round 1487 seed 4201 scored 0/32 frozen Weather, with paired calls and box reading each 32/32. CPU FP32 replay matched all three. The [argument-name constraint](../schema-key/README.md) changed none. All Weather items had at least two token errors with correct prefixes. Thirty first errors substituted a closing quote for c at positions 51–55 of span one, consistent with truncating forecast. Use the linked replay procedure and checkpoint SHA-256 `992988cb17b450bb6d69842f8aac2cda6f71a522addeba45a98ec472d2230b21`.

[Archive receipts](sources.json) · [Round metrics](rounds.csv) · [Skills](skills.csv) · [Windows](windows.csv) · [Training speed](speed.csv) · [Elapsed speed](elapsed.csv) · [Skill contributions](skill-speed.csv) · [Retrieval](needle.csv) · [Frozen transitions](turnover.csv) · [Equality](equality.csv) · [Decisions](decisions.json)

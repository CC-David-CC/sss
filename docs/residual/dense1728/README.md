# Round 1728 · 30.48M dense

![Three-seed learning curves](curves.svg)

Fresh mean rose from 131.67 to 131.94 per 168, up 51 hits across 32,256 attempts between adjacent windows of 64 rounds. Mean gain was +0.00128 correct answers on this scale per runner second, including evaluation and checkpoint overhead. Frozen transitions recorded 5,267 gains and 5,187 losses. Interim only, with the next scheduled assessment at round 2048.

| Seed | Fresh mean /168 | Frozen mean /675 | Runner seconds | Fresh gain/s | Frozen endpoint change |
|---|---:|---:|---:|---:|---:|
| 4201 | 136.47 | 544.11 | 207 | +0.00400 | −5 |
| 4202 | 133.16 | 528.88 | 206 | −0.00159 | +15 |
| 4203 | 126.19 | 504.14 | 209 | +0.00142 | +70 |

Math gained 39 fresh hits and paired tools gained 30. Count lost 26 and lookup lost 22, leaving lookup at 88/1536. Of 116 frozen lookup gains in rounds 1665–1696, 33 were correct 32 rounds later and zero stayed correct throughout. For paired tools 67 of 114 gains persisted throughout. Across all skills 380 of 2,642 persisted. [Persistence](../persistence/1728.csv)

The [opening syntax diagnostic](../schema-key/README.md#fixed-json-opening-replay) recovered 21 of 32 Weather transcripts for seed 4201 at round 1669. Official grade remains zero. Checkpoint SHA-256 `7116c8197c33af0722e6e326fb4920fdf6e8815fc62aaaabf632f86253f04b08`.

[Archive receipts](sources.json) · [Round metrics](rounds.csv) · [Skills](skills.csv) · [Windows](windows.csv) · [Training speed](speed.csv) · [Elapsed speed](elapsed.csv) · [Skill contributions](skill-speed.csv) · [Retrieval](needle.csv) · [Frozen transitions](turnover.csv) · [Equality](equality.csv) · [Decisions](decisions.json)

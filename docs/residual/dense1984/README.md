# Round 1984 · 30.48M dense

![Three-seed learning curves](curves.svg)

Fresh mean slipped from 132.77 to 132.67 per 168, down 18 hits across 32,256 attempts. Mean change was −0.00045 answers per runner second. Frozen transitions recorded 5,386 gains and 5,378 losses. Validation loss rose in all three seeds. This interim window does not trigger a stopping decision.

| Seed | Fresh mean /168 | Frozen mean /675 | Runner seconds | Fresh gain/s | Frozen endpoint change |
|---|---:|---:|---:|---:|---:|
| 4201 | 136.25 | 545.36 | 204 | −0.00437 | +6 |
| 4202 | 133.63 | 527.95 | 202 | +0.00309 | +15 |
| 4203 | 128.14 | 509.45 | 202 | −0.00008 | −13 |

Math gained 32 fresh hits, needle gained 31 and Weather lost 46. Lookup fell by 22 to 113/1536. Of 123 frozen lookup gains in rounds 1921–1952, 43 were correct 32 rounds later and zero stayed correct throughout. Across all skills 324 of 2,672 gains persisted. [Persistence](../persistence/1984.csv) · [Round 1943 Weather diagnosis](../schema-key/README.md#round-1943-selected-weather-failure)

[Archive receipts](sources.json) · [Round metrics](rounds.csv) · [Skills](skills.csv) · [Windows](windows.csv) · [Training speed](speed.csv) · [Elapsed speed](elapsed.csv) · [Skill contributions](skill-speed.csv) · [Retrieval](needle.csv) · [Frozen transitions](turnover.csv) · [Equality](equality.csv) · [Decisions](decisions.json)

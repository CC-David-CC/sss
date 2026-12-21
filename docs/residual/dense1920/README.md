# Round 1920 · 30.48M dense

![Three-seed learning curves](curves.svg)

The mean fresh score increased from 132.61 to 132.77 per 168 (+29 hits across 32,256 attempts). The equal-seed average change was +0.00074 answers per runner second. Frozen transitions included 5,376 gains and 5,373 losses, leaving a net gain of three. The next prespecified decision is at round 2048.

| Seed | Fresh mean /168 | Frozen mean /675 | Runner seconds | Fresh gain/s | Frozen endpoint change |
|---|---:|---:|---:|---:|---:|
| 4201 | 137.14 | 548.67 | 202 | +0.00162 | +4 |
| 4202 | 133.00 | 526.84 | 203 | −0.00269 | −6 |
| 4203 | 128.16 | 510.95 | 205 | +0.00328 | +5 |

Alphabet gained 34 fresh hits. Story lost 38. Lookup gained 27 to reach 135/1536. Of 114 newly correct frozen lookup events during rounds 1857–1888, 30 were correct 32 rounds later, but zero stayed correct throughout. Across all skills 299 of 2,618 gains persisted. All 93 paired-tool gains were correct at +32, and 32 stayed correct throughout. [Event counts](../persistence/1920.csv) · [Separate round 1890 formatting replay](../schema-key/README.md#round-1890-selected-failure)

[Archive receipts](sources.json) · [Round metrics](rounds.csv) · [Skills](skills.csv) · [Windows](windows.csv) · [Training speed](speed.csv) · [Elapsed speed](elapsed.csv) · [Skill contributions](skill-speed.csv) · [Retrieval](needle.csv) · [Frozen transitions](turnover.csv) · [Equality](equality.csv) · [Decisions](decisions.json) · [Archive rehearsal](../ARCHIVE-DELTA.md)

# Round 1472 · 30.48M dense

![Three-seed learning curves](curves.svg)

Mean fresh exact rose from 130.17 to 131.10 per 168, a gain of 179 hits across 32,256 attempts. Seed 4203 contributed 154 of those net hits. Mean improvement was 0.00451 answers per elapsed runner second. Primer gained 69 hits and equality gained 66, while math lost 26. Frozen transitions included 5,479 gains and 5,498 losses. The next scheduled plateau check remains round 2048.

| Seed | Fresh mean /168 | Frozen mean /675 | Runner seconds | Fresh gain/s | Frozen endpoint change |
|---|---:|---:|---:|---:|---:|
| 4201 | 136.27 | 545.81 | 204 | +0.00237 | −18 |
| 4202 | 132.53 | 527.73 | 205 | −0.00046 | −7 |
| 4203 | 124.50 | 487.72 | 207 | +0.01162 | +6 |

## Persistence in the next window

Using the [same 32-round follow-up](../persistence/README.md), 1,706 of 2,600 gain events were correct at +32 and 296 stayed correct throughout. Of 2,590 losses, 882 were still or again wrong at +32, with 38 uninterrupted. Each change during rounds 1409–1440 counts separately. These are repeated observations on the same frozen questions.

Lookup scored 75/1536 fresh for a second consecutive window. On the frozen panel, 18 of 80 gains were correct at +32 and just one lasted continuously. No lookup question was correct throughout the entire 65-observation window. Priority remains reliable retrieval. [Event counts](../persistence/1472.csv) · [Tool schema replay for round 1452](../schema-key/README.md)

[Archive receipts](sources.json) · [Round metrics](rounds.csv) · [Skills](skills.csv) · [Windows](windows.csv) · [Training speed](speed.csv) · [Elapsed speed](elapsed.csv) · [Skill contributions](skill-speed.csv) · [Retrieval](needle.csv) · [Frozen transitions](turnover.csv) · [Equality](equality.csv) · [Decisions](decisions.json)

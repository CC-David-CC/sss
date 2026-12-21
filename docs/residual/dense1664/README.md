# Round 1664 · 30.48M dense

![Three-seed learning curves](curves.svg)

Across 32,256 fresh attempts, rounds 1601–1664 gained 77 hits versus the preceding 64 rounds. The mean rose from 131.27 to 131.67 per 168. Average change per runner second was +0.00194 correct answers on a 168-question scale, with equal seed weights. This includes evaluation and checkpoint overhead. Frozen endpoint accuracy fell by 85 answers across three seeds (5,572 gains and 5,657 losses). This is an interim observation ahead of round 2048.

| Seed | Fresh mean /168 | Frozen mean /675 | Runner seconds | Fresh gain/s | Frozen endpoint change |
|---|---:|---:|---:|---:|---:|
| 4201 | 135.64 | 542.34 | 204 | +0.00260 | +4 |
| 4202 | 133.48 | 521.50 | 208 | +0.00338 | −23 |
| 4203 | 125.89 | 501.06 | 204 | −0.00015 | −66 |

Lookup scored 110/1536 fresh. Of 121 frozen lookup gains in the first 32 rounds of the window, 21 were correct 32 rounds later and zero stayed correct throughout. Across all skills 265 of 2,681 gains stayed correct throughout. [Persistence](../persistence/1664.csv) · [Separate development readouts](../query-readout/README.md)

Seed 4201 round 1613 CPU FP32 diagnostic replay matched the paired tool collapse (0/32) and weather (23/32). Box reading scored 32 versus 31 officially. Every failed paired call had at least two supervised token errors. The [schema-key rule](../schema-key/README.md) recovered zero answers. Checkpoint SHA-256 `da175e21c1c1b53c1219fe4376be15b1beb3264721a27e4a2fa38b336ae22499`.

[Archive receipts](sources.json) · [Round metrics](rounds.csv) · [Skills](skills.csv) · [Windows](windows.csv) · [Training speed](speed.csv) · [Elapsed speed](elapsed.csv) · [Skill contributions](skill-speed.csv) · [Retrieval](needle.csv) · [Frozen transitions](turnover.csv) · [Equality](equality.csv) · [Decisions](decisions.json)

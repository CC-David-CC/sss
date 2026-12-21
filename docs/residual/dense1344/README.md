# Round 1344 · 30.48M dense

![Three-seed learning curves](curves.svg)

All three seeds improved on fresh questions. Mean exact answers rose from 129.22 to 130.24 per 168, gaining 195 hits over 32,256 attempts compared with the preceding 64 rounds. Mean gain per runner second was **0.00502** including evaluation and checkpointing. Frozen endpoint scores together fell by five, with 5,523 gains and 5,528 losses across successive rounds. These interim windows leave the round 1024 decision intact. The next plateau check is round 2048.

| Seed | Fresh mean /168 | Frozen mean /675 | Runner seconds | Fresh gain/s | Frozen endpoint change |
|---|---:|---:|---:|---:|---:|
| 4201 | 136.22 | 541.58 | 203 | +0.00500 | −10 |
| 4202 | 133.30 | 525.31 | 202 | +0.00379 | +13 |
| 4203 | 121.20 | 476.41 | 202 | +0.00627 | −8 |

Lookup improved from 73 to 86 hits out of 1,536. Seed 4203 still scored zero out of 512. Brackets lost 21 fresh hits while counting gained 27.

## Weather failure at round 1336

Seed 4202 scored 30, 0 and 31 out of 32 frozen Weather items in consecutive rounds. Its fresh scores were 7, 0 and 8 out of 8. The independently archived middle checkpoint reproduced 0/32 on CPU FP32. Both paired tools and box reading reproduced 32/32.

Every first Weather error was ASCII 58 (colon) at supervised token 24 of span one, replacing the first city letter. With correct prefixes, 20 items had just that one token wrong, 11 had two errors and one had three. Teacher forcing tests conditional predictions. It cannot establish autonomous recovery. The earlier [round 1216 incident](../dense1216/README.md) failed predominantly inside the tool name. A single zero score can have different causes.

Reproduce with private sealed inputs using `python -B -m tools.residual.replay_drop BANK CAPTURE ARCHIVE MANIFEST_SHA CHECKPOINT_SHA`. Use seed 4202 from [archive receipts](sources.json) and captured checkpoint SHA-256 `a18584c54398b0ae29642c19424b00e85adf46a4580c1f087bfe790e16831916`. The input check binds the model identity to the later archive's training record and checks assessment, selection, step and token history. No tool executes.

[Round metrics](rounds.csv) · [Skills](skills.csv) · [Windows](windows.csv) · [Training speed](speed.csv) · [Elapsed speed](elapsed.csv) · [Skill contributions](skill-speed.csv) · [Retrieval](needle.csv) · [Frozen transitions](turnover.csv) · [Equality](equality.csv) · [Decisions](decisions.json)

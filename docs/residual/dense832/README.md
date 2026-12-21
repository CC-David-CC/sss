# Dense training through round 832

![Learning curves](curves.svg)

Rounds 769–832 yielded 155 more fresh hits across 32,256 attempts than the previous window. Reading gained 78. Counting lost 75 after gaining 74 in the preceding window. This reversal on rotating questions warrants a matched difficulty check before attributing it to forgetting.

| Seed | Fresh /168 before → after | Frozen /675 before → after | Mean lost per round | Elapsed seconds | Fresh gain per second |
|---|---:|---:|---:|---:|---:|
| 4201 | 130.98 → 132.84 | 523.86 → 530.34 | 32.48 | 200 | +0.00930 |
| 4202 | 129.80 → 129.95 | 514.30 → 516.77 | 29.14 | 203 | +0.00077 |
| 4203 | 111.16 → 111.56 | 436.13 → 440.75 | 41.50 | 207 | +0.00196 |

Seed 4202's mean validation loss rose from 0.0858 to 0.0897. Its mean frozen score rose while its single frozen endpoint fell by one. The next scheduled plateau check remains round 1024. No blind data used.

[All rounds](rounds.csv) · [Per skill](skills.csv) · [Window changes](windows.csv) · [Retrieval](needle.csv) · [Training speed](speed.csv) · [Elapsed speed](elapsed.csv) · [Skill contributions](skill-speed.csv) · [Archive receipts](sources.json) · [Decision history](decisions.json) · [Lookup replay](../LOOKUP-DEPTH.md) · [Timing protocol](../dense704/README.md)

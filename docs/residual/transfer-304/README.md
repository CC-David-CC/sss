# Q1 continuation versus direct and gradual precision changes

![Fresh answers and lost frozen answers by precision path](precision.svg)

All nine 30.48M continuations finished. Compare rounds 289–304 after forking each seed’s own Q1 round 256. Rate 0.0001375, Q4 gradient sums, BF16 moments and paired lessons. The gradual path spent 16 rounds each at Q2, Q3 and Q4. Direct Q4 had 48 rounds at its final precision.

| Path | Mean fresh /168 by seed | Equal-seed mean | Frozen mean /675 | Lost per round | Always correct /675 by seed |
|---|---|---:|---:|---:|---|
| Stay Q1 | 92.06 / 83.75 / 86.56 | 87.46 | 338.98 | 21.60 | 284 / 244 / 263 |
| Jump Q4 | 88.06 / 86.25 / 87.88 | 87.40 | 344.79 | 65.58 | 109 / 116 / 111 |
| Q2 then Q3 then Q4 | 80.13 / 76.50 / 79.19 | 78.60 | 310.27 | 72.77 | 87 / 69 / 80 |

The gradual path trailed both alternatives in every seed. Direct Q4 overtook Q1 on two seeds and had a higher mean frozen score. Q1 kept a much larger core of questions correct across the entire window. The small difference in mean fresh score does not establish equivalence. The comparison estimates these schedules at equal rounds. It cannot isolate the intermediate precision effect from time spent at Q4.

| Seed | Stay Q1 | Jump Q4 | Gradual |
|---|---:|---:|---:|
| 4201 | +0.688 | +0.318 | −0.379 |
| 4202 | +0.481 | +0.677 | −0.160 |
| 4203 | +0.591 | Unavailable | −0.066 |

These are fresh answers gained per elapsed minute from the Q1 parent. Seed 4203 direct Q4 resumed after round 296, so the missing elapsed time is excluded. Its quality records matched all rounds. Compare speeds only within matched seeds. Prioritize continued Q1 as the stability control and a direct switch with reduced rate for follow-up. No promotion or ceiling claim.

[Matched differences](final-304.csv) · [Elapsed time](wall304.csv) · [Stage training rates](rates304.csv) · [Skill observations](skills304.csv) · [Round 288](../transfer-288/README.md) · [Restart reconciliation](../LEARNING-SPEED.md)

Run `python -BS -m tools.residual.stage_pairs 304 new.csv docs/residual/transfer-304/stage-*.json`. Independent CPU regeneration matched the published contrasts byte for byte.

## Useful learning per second

Take the final 16-round mean of fresh exact answers per 168, subtract the same measure for the Q1 parent and divide by all 48 rounds of elapsed runner time including evaluation and saves. Average the rates equally across seeds with complete timing for every treatment. A negative result means fewer correct answers on comparable fresh panels. This is an estimated change in capability, not the number of examples solved during training.

| Path | 4201 gain/s | 4202 gain/s | Matched mean gain/s | Mean elapsed seconds | Worst frozen change from replay |
|---|---:|---:|---:|---:|---:|
| Stay Q1 | +0.01147 | +0.00802 | +0.00974 | 667.5 | +14 |
| Jump Q4 | +0.00529 | +0.01128 | +0.00829 | 691.5 | −218 |
| Q2 through Q4 | −0.00631 | −0.00267 | −0.00449 | 692.5 | −215 |

Q1 finished sooner on both seeds. The faster learner depended on seed. Direct Q4 lost up to 218 frozen answers during the transition and subsequently recovered. The gradual schedule failed to avoid the initial drop. Deprioritize that schedule. Compare staying at Q1 with a direct jump at a lower rate, including a lower-rate Q1 control. Report conversion cost separately and charge recovery time to the path that incurred it.

[Timing and parent measurements](wall304.csv) · [Late-window changes](rates304.csv)

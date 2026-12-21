# Dense 30M through round 2560

![Three-seed learning curves](curves.svg)

Mean fresh score across rounds 2497–2560 reached 134.60 of 168 (80.12%). Across six consecutive 64-round blocks through 2560, the three fitted slopes averaged **+0.83 fresh answers per 1,000 runner seconds**. The [previous estimate](../dense2304/) was +1.36. The windows overlap. The next scheduled learning check is at round 4096. This interim sample cannot establish a plateau.

| Seed | Last 64 fresh /168 | Frozen /675 | Runner seconds | Fresh slope over 384 rounds per 1,000 s |
|---|---:|---:|---:|---:|
| 4201 | 137.38 | 550.44 | 207 | +0.93 |
| 4202 | 134.58 | 534.28 | 210 | +0.73 |
| 4203 | 131.84 | 526.97 | 208 | +0.83 |

## Tool reliability

Seed 4203 at round 2557 missed all 32 frozen, eight fresh and eight familiar items on each of weather and paired calls. Both skills recovered to 32 frozen and eight fresh successes at 2558. The underlying cause is unresolved. A high mean can conceal a severe single-round failure.

For interior rounds 2305–2559, count a skill event when frozen and fresh scores both reach zero and each adjacent round gets at least 75% of frozen answers right. The existing tools.residual.tool_drops.drops function found 15 paired-call events and seven weather events across the three seeds. Simultaneous events count separately. No other skill met the rule. Round 2560 lacks the following observation.

[Raw rounds](rounds.csv) · [Per-skill answers](skills.csv) · [Skill trends](skill-trends.csv) · [Elapsed time](elapsed.csv) · [Fitted trends](trends.csv) · [Retrieval](needle.csv) · [Transitions](turnover.csv) · [Checkpoint receipts](sources.json) · [Decisions](decisions.json)

All 7,680 round records and 161,280 skill records derive from sealed histories verified again after restoration. The previous round-2304 turnover, persistence and equality tables reproduced byte for byte. Use the [previous procedure](../dense2304/) with archive end 2560 and block ends 2368, 2432, 2496 and 2560.

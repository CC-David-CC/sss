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

## When do tools fail together?

[All onsets and recovery times](zero-runs.csv) across 21 skills and rounds 2049–2560. Count an onset when the prior frozen score was at least 75% and both fresh and frozen scores fall to zero. Detection uses no subsequent score. First return means at least 75% frozen again. Missing returns remain censored. This differs from screening only for one-round failures.

| Seed | Paired calls | Weather | Both in same round | Largest overlap at nonzero shift | Mean overlap over all shifts |
|---|---:|---:|---:|---:|---:|
| 4201 | 9 | 4 | 1 | 1 | 0.070 |
| 4202 | 5 | 5 | 3 | 1 | 0.049 |
| 4203 | 16 | 5 | 4 | 2 | 0.156 |

All 44 skill events recovered to threshold in one round. They span 36 distinct seed-rounds. Combined frozen scores went from 1,392/1,408 to zero and back to 1,394/1,408. Fresh scores on return were 349/352. No other skill met this onset definition. It misses ongoing low performance and gradual decline.

Rotate weather onset times modulo 512 within each seed while keeping paired calls fixed. For two seeds the real alignment exceeds every shifted alignment. The shifts preserve event spacing but assume circular boundaries and ignore evolving skill levels. This is descriptive evidence of synchronization. It does not establish a shared cause. A useful next test compares the first incorrect token and the CALL versus END_TURN margin for both tasks at the same saved failure.

Reproduce with `python -BS -m tools.residual.zero_runs docs/residual/dense2560 2560`. Pass the resulting list of CSV dictionaries to `tools.residual.zero_runs.shifts(rows, seed)` for the overlap sequence starting at offset zero. The analysis leaves all historical scores unchanged.

## Where more practice is failing to transfer

![Fresh versus familiar accuracy and elapsed learning slopes for all 21 skills](transfer-gap.svg)

[Per-seed slopes and error counts](transfer-gap.csv) · [Source totals](skill-trends.csv)

Lookup, path checking, counting, needle retrieval and equality account for 30,921 of 38,813 fresh misses in rounds 2177–2560. Each has at least 90% familiar accuracy. None has a positive fresh slope in all three seeds. Counting has the steepest decline among the five. A large practice gap is consistent with memorization, though panel difficulty and differences in example construction could contribute.

For the next training contrast, test more distinct training instances at matched skill exposure and update count. Keep the frozen suite unchanged and assess fresh improvement and retention on the other skills separately. These five were chosen after viewing this window. Future replications need independent examples. Their error share is an opportunity estimate, not an expected gain.

Generate the table with `python -BS -m tools.residual.transfer_gap < skill-trends.csv` from the source root with the input path adjusted to this directory. Add the argument `svg` for the chart.

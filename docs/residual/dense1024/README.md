# Round 1024 learning check · 30.48M dense

![Training, retention and fresh performance](curves.svg)

**The prespecified plateau test did not pass.** Comparing rounds 513–768 with 769–1024, fresh answers rose from 121.98 to 126.26 per 168 and frozen answers from 485.70 to 500.04 per 675. All three seeds improved on both measures. The most recent 64-round window was much slower, gaining just 19 fresh hits across 32,256 attempts.

| Scheduled comparison | Seed 4201 | Seed 4202 | Seed 4203 | Mean gain | One-sided upper bound |
|---|---:|---:|---:|---:|---:|
| Fresh, percentage points | +2.99 | +1.54 | +3.11 | +2.55 | +17.10 |
| Frozen, percentage points | +2.79 | +0.96 | +2.63 | +2.12 | +19.00 |

The [decision record](decisions.json) was reproduced from all 3,072 round summaries on a separate CPU host. The bounds are wide because there are three independent seeds and a conservative repeated-look adjustment. Both upper bounds must be below one percentage point at two consecutive scheduled checks to trigger investigation. The next scheduled comparison is at 2048. No blind assessment or promotion.

## Last 64 rounds versus preceding 64

| Seed | Fresh /168 | Frozen /675 | Mean lost per round | Elapsed seconds | Fresh gain per second |
|---|---:|---:|---:|---:|---:|
| 4201 | 134.83 | 540.81 | 29.67 | 203 | −0.00169 |
| 4202 | 131.81 | 520.86 | 26.63 | 200 | +0.00289 |
| 4203 | 115.20 | 452.52 | 39.63 | 206 | +0.00030 |

Fresh panels rotate. Lookup missed 1,460 of 1,536 questions, even as paired tool exercises gained 44 hits. The three final checkpoints reflect 354.92M, 350.46M and 364.42M training tokens respectively. Different adaptive lesson mixes mean equal rounds do not imply equal token counts.

[All rounds](rounds.csv) · [Per skill](skills.csv) · [Window changes](windows.csv) · [Retrieval](needle.csv) · [Training rates](speed.csv) · [Elapsed rates](elapsed.csv) · [Skill contributions](skill-speed.csv) · [Verified checkpoints](sources.json) · [Timing definitions](../dense704/README.md) · [Prior check](../DENSE512.md)

# Three dense seeds through round 2304

![Learning curves](curves.svg)

Mean fresh score reached 134.51 of 168 (80.06%) for rounds 2241–2304. The last 384 rounds gave a fitted mean of **1.36 additional fresh answers per 1,000 runner seconds**. The three slopes were 0.69, 0.71 and 2.69. These overlapping trend estimates are descriptive. The next scheduled decision remains at round 4096.

| Block end | Fresh mean /168 | Fresh change per 1,000 runner seconds | Frozen gains | Frozen losses | Lookup gains continuously right through +32 |
|---|---:|---:|---:|---:|---:|
| [2176](../dense2176/turnover.csv) | 134.19 | +3.09 | 5,102 | 5,186 | [0/130](../persistence/2176.csv) |
| [2240](../dense2240/turnover.csv) | 133.42 | −3.82 | 5,100 | 5,059 | [0/115](../persistence/2240.csv) |
| [2304](turnover.csv) | 134.51 | +5.35 | 5,011 | 4,990 | [0/127](../persistence/2304.csv) |

Each row compares the 64-round mean with its predecessor, dividing each seed's difference by its own elapsed runner seconds before averaging. The longer fit uses six block means and their time midpoints. Runner time includes evaluation and saving. It excludes archive transfers.

Lookup stayed fragile. Of 372 wrong-to-right events in the first halves of these blocks, 86 were right at +32, zero were right at every intervening check. Events repeat across items. The latest block scored 129/1,536 fresh lookup examples. Primer and math contributed 103 of the net 209 extra fresh hits. Seed 4203 gained four fresh hits and lost 26 frozen answers at the endpoint.

| Seed | Fresh mean /168 | Frozen mean /675 | Runner seconds | Frozen net |
|---|---:|---:|---:|---:|
| 4201 | 137.81 | 548.91 | 204 | +26 |
| 4202 | 134.33 | 528.58 | 202 | +21 |
| 4203 | 131.38 | 529.69 | 208 | −26 |

## Verification

All 6,912 round rows and 145,152 skill rows come from the three sealed round-2304 histories. The full prefix through 2048 and prior decisions matched. The interim turnover, persistence and equality reports for 2112 reproduced byte for byte from the restored archives. Rebuild intermediate windows via `python -BS -m tools.residual.dense_turnover BANK ARCHIVE REPORT 2176 --archive-end 2304` and optionally append `--persistence` or `--equality`. This reads earlier assessment records from the named archive and checks each digest. It does not recreate intermediate model weights.

[Receipts](sources.json) · [Rounds](rounds.csv) · [Skills](skills.csv) · [Windows](windows.csv) · [Training speed](speed.csv) · [Elapsed speed](elapsed.csv) · [Fitted trends](trends.csv) · [Skill contributions](skill-speed.csv) · [Retrieval](needle.csv) · [Equality](equality.csv) · [Decisions](decisions.json)

## Where the training time paid off

Rounds 1921–2304 span six 64-round blocks per seed. Each slope measures the change in expected correct answers out of eight fresh questions per skill per 1,000 elapsed runner seconds. The 21 slopes sum to the whole-bank trend within each seed. Each row covers 9,216 fresh presentations across three seeds. Frozen questions repeat. These descriptive slopes share the same training time and cannot predict the effect of reallocating lessons.

Needle retrieval improved across all three seeds. Reading had the largest mean gain but seed 4203 accounted for almost all of it. Equality declined across all three despite 97.9% familiar accuracy. Lookup had the largest familiar-to-fresh gap. Prioritize paired tests of equality and lookup while monitoring needle retention.

[Raw per-seed measurements](skill-trends.csv) generated with `python -BS -m tools.residual.skill_trends docs/residual/dense2304`. The reporter reconciles every round against the three panel totals and checks fresh and frozen slopes against the independent whole-bank fit.

| Skill | Fresh % | Familiar % | Frozen % | Gain / 1,000 s | 4201 | 4202 | 4203 |
|---|---:|---:|---:|---:|---:|---:|---:|
| read | 93.8 | 99.1 | 92.7 | +0.593 | +0.061 | -0.018 | +1.736 |
| needle | 48.5 | 95.7 | 44.3 | +0.351 | +0.636 | +0.270 | +0.148 |
| primer | 82.7 | 97.4 | 81.5 | +0.187 | +0.112 | +0.090 | +0.360 |
| story | 92.7 | 97.5 | 94.9 | +0.163 | +0.286 | +0.136 | +0.068 |
| count | 33.5 | 97.4 | 26.8 | +0.162 | -0.070 | +0.389 | +0.168 |
| variable | 97.2 | 99.0 | 94.9 | +0.105 | +0.015 | +0.011 | +0.287 |
| revision | 94.8 | 98.7 | 95.2 | +0.073 | +0.048 | +0.063 | +0.107 |
| weather | 94.0 | 94.8 | 93.1 | +0.064 | +0.083 | +0.299 | -0.191 |
| math | 84.8 | 97.0 | 82.7 | +0.050 | +0.046 | +0.090 | +0.015 |
| lookup | 7.9 | 95.8 | 9.8 | +0.042 | +0.048 | -0.061 | +0.139 |
| list_item | 98.7 | 98.1 | 98.3 | +0.037 | +0.085 | -0.004 | +0.030 |
| tool_pair | 95.9 | 96.4 | 96.3 | +0.036 | +0.004 | +0.310 | -0.206 |
| repeat | 99.9 | 99.8 | 99.8 | +0.015 | +0.011 | +0.000 | +0.033 |
| tool_box | 98.3 | 98.3 | 97.5 | +0.002 | +0.094 | -0.009 | -0.079 |
| prefix_suffix | 97.0 | 98.8 | 98.2 | -0.020 | -0.022 | -0.066 | +0.028 |
| brackets | 98.0 | 98.1 | 98.1 | -0.039 | -0.072 | -0.067 | +0.022 |
| alphabet | 91.5 | 91.5 | 92.1 | -0.051 | -0.260 | -0.144 | +0.251 |
| copy | 97.2 | 99.5 | 98.9 | -0.060 | -0.107 | -0.057 | -0.018 |
| path_check | 18.9 | 88.3 | 16.6 | -0.094 | -0.129 | -0.004 | -0.150 |
| equal | 54.8 | 97.9 | 54.2 | -0.125 | -0.122 | -0.177 | -0.075 |
| wildcard | 90.3 | 98.2 | 91.7 | -0.126 | -0.053 | -0.342 | +0.015 |

# Round 1216 · 30.48M dense

![Dense training history](curves.svg)

The latest 64 rounds averaged 128.89 fresh answers out of 168, up from 128.67 in the [preceding window](../dense1152/README.md). The gain was 43 hits over 32,256 attempts. Averaging within-seed rates gives **0.00110 additional fresh answers per elapsed second**. Counting and needle retrieval each added 39 hits. The two tool skills together lost 32. Lookup improved from 75 to 86 out of 1,536.

| Seed | Fresh mean /168 | Frozen mean /675 | Elapsed seconds | Fresh gain/s | Frozen endpoint change |
|---|---:|---:|---:|---:|---:|
| 4201 | 136.27 | 539.80 | 205 | +0.00229 | +1 |
| 4202 | 131.67 | 521.83 | 206 | +0.00220 | −46 |
| 4203 | 118.73 | 467.72 | 209 | −0.00120 | 0 |

Seed 4202 averaged 521.83 frozen hits over rounds 1153–1216, up from 520.52. Its final checkpoint fell to 492 from 524 one round earlier. Weather accounts for 28 of the 46 fewer hits relative to round 1152. Check the following window for persistence before interpreting this as sustained forgetting.

Across 64 transitions there were 5,784 gains and 5,829 losses. Among 2,025 seed-question pairs, 511 stayed correct, 174 stayed wrong and 1,340 changed at least once. The frozen equality correlations between correct equal and unequal counts were −0.681, −0.482 and −0.610. The independent [row study](../ROWS.md) used round-512 parents and is excluded from these trajectories. The next scheduled plateau check is 2048.

[Archive receipts](sources.json) · [Round metrics](rounds.csv) · [Skills](skills.csv) · [Windows](windows.csv) · [Training speed](speed.csv) · [Elapsed speed](elapsed.csv) · [Skill contributions](skill-speed.csv) · [Retrieval](needle.csv) · [Frozen transitions](turnover.csv) · [Equality](equality.csv) · [Decisions](decisions.json)

## Does the requested key reach the answer position?

[Layer measurements](layers.csv) · [CPU probe](../../../tools/residual/layer_probe.py)

Change only the requested key across the six queries for each of 48 development tables. Feed the model only the prompt. At the last prompt position, measure the RMS change about the six-query mean divided by the RMS of the normalized input to each layer's attention projections. Mean variation is zero before layer 0, where the final prompt token is identical. Before layer 1 it reaches 4.33%, 3.32% and 1.86% in seed order. Before layer 7 it measures 4.48%, 3.73% and 4.12%. The internal state responds to the query. This measure cannot tell whether it encodes key identity in a usable form.

For each seed and target, choose the layer and head with highest average target share on the first 24 tables. Measure that same head on the remaining 24. Layer and head indices start at zero. For keys, combine both key bytes. For values, use the first byte. Normalize over the six candidate spans within each question.

| Seed | Target | Layer | Head | Selection share | Second-half share | Ranked first on second half |
|---|---|---:|---:|---:|---:|---:|
| 4201 | Key | 6 | 1 | 16.88% | 16.65% | 18.06% |
| 4201 | Value | 5 | 5 | 16.77% | 16.64% | 16.67% |
| 4202 | Key | 7 | 0 | 17.07% | 17.02% | 16.67% |
| 4202 | Value | 7 | 0 | 16.96% | 16.81% | 17.36% |
| 4203 | Key | 5 | 7 | 16.91% | 16.72% | 15.97% |
| 4203 | Value | 1 | 7 | 16.85% | 16.65% | 17.36% |

The selected heads stayed close to the 16.67% equal-share reference. These previously used tables are exploratory. The results leave open multi-head, distributed and earlier-position mechanisms. A next test could compare direct matching between the two requested characters and the six keys before asking the model to generate any value.

Reproduce on verified archives with `python -B -m tools.residual.layer_probe "$ARCHIVE" 1216`. Each CSV row aggregates 24 tables. The variation measure is shared by heads and targets within a layer and split.

## Why Weather reached zero

The [first-error replay](tool-drops.json) reproduced the nine aggregate frozen counts across three seeds and three tool skills using CPU FP32. Every Weather error for seed 4202 occurred in the first forecast call. Of 32 cases, 29 first diverged at the final letter of the namespace `mcp__weather`. The other three first diverged inside the city argument.

| Expected | Predicted | Cases |
|---|---|---:|
| r | END_TURN | 22 |
| r | l | 5 |
| r | c | 2 |
| k | n | 3 |

The scorer uses the recorded correct prefix and identifies the first disagreement only. A later completion after a wrong token cannot be inferred. No tool executes. This isolates where generation failed. It leaves the cause of the parameter change open. A useful next control is to measure argument correctness under a fixed protocol template alongside unchanged full-call scoring.

For historical context, scan all 21 skills for simultaneous zero fresh and frozen scores with at least 75% frozen accuracy on each adjacent round. Across the three seeds, 24 paired-tool events and 15 Weather events met the rule, including seven simultaneous events. No other skill met it. This descriptive rule was chosen after observing the failure. Endpoints lack a neighbor, so the round-1216 event itself is excluded from these counts.

Reproduce with `python -B -m tools.residual.tool_drops "$BANK" "$ARCHIVE" docs/residual/dense1216 1216`. Outcome keys give one-based supervised span and token offsets followed by expected and predicted ASCII codes or named controls. Only aggregate error counts and historical scores are exported.

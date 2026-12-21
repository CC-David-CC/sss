# ASCII School experiments

[Results matrix](matrix/README.md) · [Downloadable CSV](matrix/summary.csv) · [Chart atlas](explorer/README.md) · [How to reproduce the research](../ASCII-CEILING.md)

## Recent measurements

| Question | Evidence | Scope of this snapshot |
| --- | --- | --- |
| How much did the longer runs learn? | [Signed curves, heatmaps and matrix](../residual/signed-long/README.md) | Rounds 128–512, all 21 skills and explicit coverage gaps |
| Does thinking longer help? | [Extra passes and learned stopping](../residual/SIGNED-SCORES.md) | Three seeds and 15 independently replayed checkpoints |
| How does Q2 learn from scratch? | [Q1, Q2 and Q4 with Q4 sums](low16/README.md) | Four methods, three seeds, 16 rounds each |
| Does Q1 keep what it learned? | [Q1, Q2 and Q4 through round 256](low256/README.md) · [Rate changes](../residual/TRANSFER-RATES.md) | From scratch and separate Q1 continuations |
| What does Q4 retain after longer training? | [Full-weight Q4 from scratch](q4-start256/README.md) | Four methods, three seeds, 256 rounds each |
| Can we train in four bits from the start? | [Learning curves and memory](q4-start32/README.md) | Four methods, three seeds, 32 rounds each |
| Does the requested key change the model's answer? | [Table lookup](lookup96/README.md) | Two matched practice methods, three seeds, rounds 65–96 |
| Do alternating steps and batches help? | [Design](cycles/README.md) and [completed comparisons](cycles/summary.csv) | Eight matched schedules, two complete seeds and a partial third, rounds 257–272 |
| Do more bits in the gradient sum help? | [Precision methods](../ASCII-PRECISION.md) and [scores](matrix/README.md) | BF16, FP16, FP32 and FP32 with FP64 sums, three seeds, rounds 257–272 |
| Which learning rate retained the most answers? | [Six fixed rates](rates/summary.csv) | Three seeds, rounds 257–272 |
| How much does shape change the first round? | [Nine dense layouts and three Q1–Q8 rate comparisons](dense-screen/README.md) | Exploratory, one seed |
| What happens with longer training? | [Adaptive](dense256/curves.svg) and [balanced](uniform256/curves.svg) | Three seeds through round 256 |
| How fast were the hardware pilots? | [125M to 160B](../MODEL-SIZE.md) | Random weights, throughput only |

A training round has 2,048 examples. The fixed set of 675 questions measures exact answers and forgetting. A separate panel supplies 168 fresh questions each round. [Per-round measurements](matrix/rounds.csv) and [per-skill counts](matrix/skills.csv) have the same group, mode, seed and round keys. Compare rows from matching experiments. A round-256 continuation starts with substantial prior learning. A randomly initialized model has none.

The [experiment controls](controls.md) describe which comparisons isolate a single change. The [plateau rule](../ASCII-CEILING.md) applies separately to each training path. The blind suite remains sealed. No result here qualifies a model for promotion.

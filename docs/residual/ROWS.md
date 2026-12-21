# Does competing against five distractors improve lookup?

Follow the [position experiment](ATTENTION.md). Reuse its three sealed round-512 parents, generator, masks, token loss, learning rate, evaluation and 48 updates. Run fresh controls on the same RTX 3070. Keep the historical nine-arm report unchanged.

| Arm | Auxiliary loss on head 2 of layer index 4 |
|---|---|
| A | None |
| C | Correct first value position among all visible tokens |
| L | Cyclically displaced position among all visible tokens |
| J | Correct first value position among six first-value bytes |
| K | Cyclically displaced position among the same six candidates |

J and K renormalize the six log probabilities for each query separately. A deterministic nonzero cyclic shift within each training table assigns deliberately wrong rows for K and L. No candidate restriction is applied at evaluation. All runs update the complete model. Keep the original auxiliary multiplier and record the observed loss. Equal multipliers need not imply equal gradient norms.

Compare J against C and K at round two on exact whole answers to all six queries per development table, reporting the summed number of correct answers and complete tables separately per seed. Check target share among six candidates, attention mass, initial-character accuracy and retention outside lookup. Require a positive whole-answer change against both comparisons across seeds before prioritizing a longer run. A higher target share alone is insufficient. Compare C and L against A for position-only effects. This is exploratory on an existing development panel. No blind tasks or promotion. Rotate run order across seeds and restart the first J run after round one.

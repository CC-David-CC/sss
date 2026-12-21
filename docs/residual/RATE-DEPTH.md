# Does lowering the rate rescue the last-pass gradient?

This follow-up is a scratch screen on one RTX 3070. It tests a possible explanation for the early failures in the [P4 pilot](P4.md). Do not pool machines. R4 residual treatments and sealed parents remain separate.

## Plan before the first observation

Hold the eight physical blocks, two forward passes and all other P4 settings fixed. Cross the number of backward passes (one or two) with the peak learning rate (0.00055 or one quarter, 0.0001375). Ramp over 64 updates and hold. Match initialization, lesson order, token counts, probe IDs and three rounds within seed. Check every round. Repeat on 4201, 4202 and 4203. No adaptation based on scores and no blind data. Keep fixed examples and steps per arm. Timings on a shared desktop remain descriptive.

For seed 4201 run one backward pass then two at the original rate, then two then one at quarter rate. Reverse the order for 4202. For 4203 run both two-pass gradients before both one-pass gradients, switching rates within each pair. Each cell uses a new output and a fresh optimizer. Use the first seed to check feasibility, pairing, restart and records before proceeding. Stop new work on contention or verification failure.

The main metric is the mean number of fresh whole answers per 168 over three rounds. Report the quarter-minus-original change for each K, their difference (K1 change minus K2 change), and per-seed endpoints. Also show frozen exact, training and validation loss, retained and lost items, training seconds, tokens per second and peak allocated bytes. A smaller gap caused by hurting K2 alone provides no evidence of recovery. Test for a positive K1 change and record whether both frozen and fresh scores remain above zero at the end. Keep the distinction between an early screen and a long-run recovery test. Three correlated rounds cannot establish a ceiling.

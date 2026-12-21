# Does lowering the rate rescue the last-pass gradient?

This follow-up is a scratch screen on one RTX 3070. It tests a possible explanation for the early failures in the [P4 pilot](P4.md). Do not pool machines. R4 residual treatments and sealed parents remain separate.

## Plan before the first observation

Hold the eight physical blocks, two forward passes and all other P4 settings fixed. Cross the number of backward passes (one or two) with the peak learning rate (0.00055 or one quarter, 0.0001375). Ramp over 64 updates and hold. Match initialization, lesson order, token counts, probe IDs and three rounds within seed. Check every round. Repeat on 4201, 4202 and 4203. No adaptation based on scores and no blind data. Keep fixed examples and steps per arm. Timings on a shared desktop remain descriptive.

For seed 4201 run one backward pass then two at the original rate, then two then one at quarter rate. Reverse the order for 4202. For 4203 run both two-pass gradients before both one-pass gradients, switching rates within each pair. Each cell uses a new output and a fresh optimizer. Use the first seed to check feasibility, pairing, restart and records before proceeding. Stop new work on contention or verification failure.

The main metric is the mean number of fresh whole answers per 168 over three rounds. Report the quarter-minus-original change for each K, their difference (K1 change minus K2 change), and per-seed endpoints. Also show frozen exact, training and validation loss, retained and lost items, training seconds, tokens per second and peak allocated bytes. A smaller gap caused by hurting K2 alone provides no evidence of recovery. Test for a positive K1 change and record whether both frozen and fresh scores remain above zero at the end. Keep the distinction between an early screen and a long-run recovery test. Three correlated rounds cannot establish a ceiling.

## Result across all three seeds

**Quarter rate restored early answers for K1 in all three seeds.** The original K1 runs produced zero fresh successes throughout. At quarter rate they scored 50 across nine panels of 168. Of those, 36 were equality and 10 were counting. The remaining four came from list indexing, arithmetic, reading and story tasks. This response is concentrated in a few skills.

[Round and per-skill results](fixture-v1/rate-study.json) · [Matcher](../../sss/suites/ascii_school/rate_depth.py) · [Training adapter](../../sss_integration/ascii_depth_screen.py) · [Offline explorer](README.md)

These are paired differences in fresh whole answers per round out of 168. K1 differentiates only the last pass. K2 differentiates both. Positive values favor the quarter rate.

| Seed | K1 change | K2 change | K1 minus K2 change |
|---|---:|---:|---:|
| 4201 | +6.00 | +0.67 | +5.33 |
| 4202 | +5.00 | −0.67 | +5.67 |
| 4203 | +5.67 | −0.33 | +6.00 |
| Equal-weight mean | +5.56 | −0.11 | +5.67 |

With the shorter backward graph, the lower rate added 3.31 percentage points of fresh accuracy on average. K2 had 51 fresh successes at the original rate and 50 at quarter rate. The equal total of 50 for the two quarter-rate treatments gives limited information about the different paths they took. The three seeds were paired, and rounds and repeated questions are dependent. There is no equivalence claim.

### After 192 updates

Counts in the first two columns are in seed order. The remaining scores average the final round across seeds. Retained, lost and gained compare the same frozen IDs between rounds two and three.

| Treatment | Frozen / 675 | Fresh / 168 | Retained | Lost | Gained | Train loss | Validation loss |
|---|---|---|---:|---:|---:|---:|---:|
| K1 original | 0, 3, 0 | 0, 0, 0 | 0 | 0 | 1 | 2.5880 | 2.3863 |
| K1 quarter | 24, 25, 24 | 5, 5, 7 | 7 | 17.67 | 17.33 | 1.3287 | 1.2396 |
| K2 original | 20, 32, 32 | 4, 7, 9 | 6 | 19.67 | 22 | 1.1256 | 1.0854 |
| K2 quarter | 24, 27, 29 | 5, 8, 7 | 14 | 14.33 | 12.67 | 1.1937 | 1.1356 |

K1 quarter retained only seven frozen answers on average, half as many as K2 quarter. K1 original had no successes to lose after round two. Continued training is needed to distinguish a transient learning-rate failure from a persistent effect of truncation. Try a longer paired comparison with common intermediate checks, keeping the original-rate arms to detect delayed recovery. Preserve the failed runs.

### What the shorter backward pass saved

| Treatment | Median train tokens/s | Median greedy tokens/s | Max train MiB | Max evaluation MiB | Mean train seconds per seed |
|---|---:|---:|---:|---:|---:|
| K1 original | 15,930 | 53.99 | 1,645.7 | 554.1 | 63.77 |
| K1 quarter | 15,934 | 49.60 | 1,644.4 | 551.7 | 65.33 |
| K2 original | 10,997 | 56.47 | 2,748.8 | 551.8 | 93.49 |
| K2 quarter | 10,980 | 49.52 | 2,748.8 | 551.8 | 97.44 |

At quarter rate K1 processed about 45% more training tokens per second and used about 40% less peak allocated training memory than K2. Phase peaks are separate PyTorch allocations. Throughput medians use nine round measurements each with the [P4 measurement definitions](P4.md). Desktop graphics and unrelated host work shared this machine. Reported seconds cover training only. No cross-machine timing conclusion follows.

### Reproduction and custody

Use the same bank and 30,482,944-parameter architecture as the P4 study. Runner revision b858a1a, receipt revision 5f72d8c. Python 3.12.15, PyTorch 2.7.1+cu118, FP32, AdamW, batch 32. Allow one training process on the GPU. The run checks its reservation deadline, RAM, disk and accelerator conditions. Use a new private directory for each cell. With an independent reservation, substitute the seed, K, label and rate from the plan above.

```sh
python -m sss_integration.ascii_depth_screen "$BANK" "$OUT/$LABEL-$SEED-2-$K" \
  --seed "$SEED" --until 3 --forward 2 --backward "$K" \
  --start-rate "$RATE" --reserved-until "$LEASE_EXPIRY_UNIX"
python -m tools.residual.rate_receipt "$OUT" "$OUT/seed-$SEED.json" --seed "$SEED"
```

Use the labels `base` and `quarter`. Run the receipt after all four cells in a seed. For 4201 base K1, first run to round 1 and restart to 3. Check both sidecars, checkpoint metadata and the full assessment chain. The three receipts each passed verification and were copied to separate read-only archives with fresh checksum comparisons. The published JSON contains only aggregates. Across 12 cells there are 36 rounds, 2,304 updates and 73,728 example presentations. Each cell processed 1,025,702 input tokens. No model qualified. The blind suite remained sealed.

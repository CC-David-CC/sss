# How much does inference weight conversion change the answers?

[Six formats by seed and round, with skill counts](formats.csv) · [Summaries](summary.csv) · [Matched training history](../DENSE512.md)

**Q4_K used 14.09% of the FP32 parameter bytes.** It averaged 0.44 fewer correct answers per 675, while changing which answers were right at 761 of 768 checkpoints. Giving the embedding and attention matrices six bits reduced the average number of previously correct answers lost from 4.50 to 1.94, for an extra 1,368,576 bytes.

Each row averages the same 768 checkpoint comparisons, giving equal weight to the three seeds. Deltas are in whole answers out of 675. Changes include gains and losses even when they cancel in the total.

| Weight format | Bytes | Lost | Gained | Mean change | Change by seed 4201 / 4202 / 4203 |
|---|---:|---:|---:|---:|---|
| FP32 | 121,931,776 | 0 | 0 | 0 | 0 / 0 / 0 |
| BF16 | 60,983,296 | 0 | 0 | 0 | 0 / 0 / 0 |
| Symmetric 8 | 34,318,336 | 0.72 | 0.68 | −0.03 | −0.03 / −0.01 / −0.06 |
| Symmetric 4 | 19,081,216 | 6.13 | 5.60 | −0.52 | −0.68 / −0.42 / −0.48 |
| Q4_K | 17,176,576 | 4.50 | 4.07 | −0.44 | 0 / −0.73 / −0.58 |
| Mixed K | 18,545,152 | 1.94 | 1.73 | −0.21 | −0.12 / −0.21 / −0.29 |

At round 256, FP32 and symmetric 4 both averaged 408.67 correct. Symmetric 4 lost six and gained six on average. Its individual seed deltas were −3, +5 and −2. A matching average does not guarantee preservation. Use the summary CSV to compare that endpoint with the preceding 32 rounds and the full series.

## Scope and checks

Three adaptive 30.48M dense trajectories, 256 checkpoints per seed, six weight representations and the same 675 frozen questions. For each replay step the model was retrained using the original ordered lesson IDs and required to match its original weight digest. The original score had to reproduce the exact set of successful items. Every format is evaluated on a separate reconstruction of that candidate. A conversion never feeds back into the next training step.

The FP32 and BF16 labels describe stored weights. The common SSS scorer uses BF16 autocast. Symmetric formats round to the nearest signed level, with one FP32 scale per 32 matrix values. Q4_K uses the GGML reference encoder. Mixed K uses Q6_K on the embedding and attention projections and Q4_K elsewhere. Norm vectors stay in FP32. This is a custom mixing policy. No claim about a vendor-specific XL preset follows. The GGML library SHA-256 is `ac4904ce0c0f2902ea3f2a0e1a61bfcc019cea8febb2d38aaa9231b08fe264c5`.

Gained and lost compare a conversion with its FP32 source at the same round. They differ from the round-to-round transitions shown on the training graph. Matrix payloads include scales. Symmetric sizes are logical packed byte counts. All formats are expanded for evaluation. These measurements cannot establish training memory, inference speed, fresh performance or the quality of training directly at low precision. Repeated checkpoints and repeated questions are dependent.

Use the original SSS practice and validation bank, configured CUDA host and source receipts. Follow [the precision protocol](../../ASCII-PRECISION.md) for the reference library and workspace. Use a new output directory on independent capacity. Repeat the first command for seeds 4201, 4202 and 4203. Run the second once after all three are complete, using the same sealed archives as the dense report.

```sh
python -m sss_integration.ascii_quant_replay "$BANK" "$GGML_LIBRARY" \
  "$TRAINED/$SEED" "$REPLAYS/$SEED" --seed "$SEED" --mode constant --end 256
python -m tools.residual.replay_formats "$REPLAYS" "$ARCHIVE_ROOT" "$NEW_REPORT"
```

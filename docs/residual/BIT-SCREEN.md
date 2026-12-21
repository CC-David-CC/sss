# Predicting the effect of one writable bit

[Aggregate measurements](fixture-v1/bits.json) · [Source checkpoints and training protocol](P4.md) · [Prefix protection](PROTECTION.md)

**The gradient predicted the direction of the practice loss change in all 36 interventions.** The 12 gradient-selected flips reduced practice loss every time, compared with six reductions for the matched random choices. Both reduced validation loss seven times. No flip changed an argmax token on the eight validation examples. Loss can move without changing what the model answers.

| Selection | Lower practice loss | Lower validation loss | Mean practice change × 1,000,000 | Mean validation change × 1,000,000 |
| --- | ---: | ---: | ---: | ---: |
| Most negative gradient estimate | 12 / 12 | 7 / 12 | −1,232.57 | −59.34 |
| Random matched slot | 6 / 12 | 7 / 12 | −171.40 | −32.87 |
| Lowest absolute estimate among alternatives | 4 / 12 | 6 / 12 | +8.86 | −19.04 |

The unit is mean per-example cross entropy over supervised answer tokens in nats. These are paired, repeated measurements on three early models. Random and low selections can coincide. A small loss change on eight validation examples does not establish that an edit is safe on other inputs. An intervention is temporary, and no model is promoted.

## Procedure

1. Take sealed, independently verified copies of the three single-pass, 30,482,944-parameter P4 checkpoints at round three. Verify the slot sidecar and match the expected digest from the published aggregate before creating a private, read-only parent. The adapter checks again on both sides of copying and matches the loaded model identity.
2. Score four equality and four counting practice items in SSS order. Reserve the first four validation cases per skill for measurement only. Convert only the first attention output matrix to the existing offset Q4 code with FP32 fixed scales. Report this initial conversion separately. Every subsequent intervention starts at that converted baseline.
3. Within every group of 32, lock the first eight entries completely and the top two bits of the next 16. For each plane 0 through 3, compute the practice loss gradient times the physical weight change for every admissible flip. Exclude the reserved zero code and all protected bits. Select the most negative estimate. Match alternatives by group, bit, scale and direction. A generator seeded with the initialization seed plus seven chooses the random alternative. The low estimate is selected independently among alternatives. No validation data enter the gradient or the ranking.
4. Change exactly one bit, recheck the protected prefix and fixed scales, measure the practice and validation effects, then restore the byte. Require identical model digest, loss vector and token predictions after reversion. All 36 checks passed.

## Reproduction

Use Python 3.12 and CPU-only PyTorch 2.10, a private working directory, one pinned CPU and at least 6 GiB available memory. Supply the same read-only bank as in the P4 study. For each seed, place the verified single-pass checkpoint at `$PARENTS/p4-$seed/p4-$seed-1-1/parent.pt` with a matching read-only `parent.sha256` naming parent.pt. Never use a symlink, hard link or a changing checkpoint. Use the published checkpoint digest to verify the file independently.

```bash
python -m unittest sss_integration.test_ascii_bits sss_tests.test_ascii_bit_review
taskset -c "$CORE" python -m sss_integration.ascii_bit_screen "$BANK" "$PARENTS" "$OUT/bits.json"
```

In the offline explorer choose Fast screens and then Bit sensitivity. The seed selector exposes the selected group, writable slot and individual predicted and measured effects. CSV includes the per-skill loss changes. Before claiming behavioral control, test larger held-out panels, editable bands, cumulative edits and much later checkpoints.

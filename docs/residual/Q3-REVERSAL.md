# Can Q3 cancel opposite corrections and accumulate consistent ones?

The [round-272 parents](transfer-272/README.md) provide 1,056 sampled 32-weight groups per seed. Convert those Q2 groups with the study's Q3 encoder. Apply 64 synthetic displacements of magnitude one sixty-fourth of the initial Q3 grid interval per weight. Test zero input, alternating opposite vectors and a repeated vector. Each seed has separate deterministic sign and rounding streams. These CPU measurements isolate quantization. There are no gradients, AdamW steps, prompts or accuracy measurements.

[All 54 observations](fixture-v1/q3-reversal.jsonl) use the same displacements within seed. Each table cell averages three seeds. Error is the Euclidean distance of the decoded endpoint from the requested endpoint divided by the initial weight norm. Projection is the signed fraction of the requested repeated movement delivered along its direction. A projection near one can coexist with substantial perpendicular error.

| Rounding and scale | Reversal error | Repeat error | Repeat projection |
|---|---:|---:|---:|
| Stochastic, max (current) | 35.87% | 33.41% | 99.59% |
| Nearest, max | 33.33% | 47.25% | −0.45% |
| Stochastic, refit | 34.52% | 32.10% | 95.87% |
| Nearest, refit | <0.001% | 32.86% | 2.81% |
| Nearest, refit plus FP32 carry | <0.001% | 13.86% | 98.74% |
| Stochastic, max plus FP32 carry | <0.001% | 15.75% | 100.48% |

Refit minimizes squared error for the assigned integer codes within each group. Carry adds the last rounding error in weight units after computing the next proposed change. Forward weights stay Q3. Zero-input drift was below 0.001% across the screen. Nearest rounding with maximum scaling expanded the weight norm by roughly a third even under reversing updates. The group maximum can grow on both halves of a reversal.

The cleanest next comparison keeps stochastic rounding and maximum scaling fixed and changes only carry. Check fresh exact answers, stability and time per update on matched lessons before adding further treatments. The synthetic results do not establish that carry improves learning. Do not combine these measurements with training results.

Run from the repository root with the independently archived parents and CPU PyTorch.

```sh
python -m unittest sss_integration.test_ascii_q3_reversal
python -B -m tools.residual.q3_reversal "$ARCHIVES" > new-reversal.jsonl
```

## Matched training follow-up

The [isolated runner](../../tools/residual/q3_followup.py) uses the existing SSS precision path. It requires the independently sealed Q1 round-256 and refitted Q2 round-272 archives. It verifies the source hashes before loading and after copying the history. Both branches inherit the same weights, moments, cursors and GPU RNG. Initial Q3 conversion uses zero carry. On each subsequent committed update, only the FP32 arm adds the previous post-rounding error to the AdamW proposal before stochastic Q3 encoding. Persist the new error and update count with the optimizer. The forward pass sees only decoded Q3 weights.

On an independently allocated matching GPU, use private output directories and set EXPIRY to the reservation end in Unix seconds. Run this command per seed (4201, 4202, 4203) and arm (off, fp32), first with END=273, then resume at END=274. Use the same run directory across observation boundaries and a different one per treatment and seed.

```sh
CUBLAS_WORKSPACE_CONFIG=:4096:8 python -B -m tools.residual.q3_followup \
  "$BANK" "$ARCHIVES" "$RUN" --seed "$SEED" --feedback "$ARM" \
  --until "$END" --reserved-until "$EXPIRY"
```

Before extending to END=288, require the direct replay to match the archived Q3 path on initial conversion, first update, candidate digests, selections and evaluation hits. Require the paired carry arm to match the direct arm through the first update and use identical probes and lessons thereafter. Compare mean fresh exact count in rounds 273–288, stable answers, losses, training seconds and peak allocation by seed. No equivalence claim. A two-round screen does not establish durable improvement.

CPU checks cover synthetic split restart, missing and nonfinite corrections, wrong step count and wrong treatment. Independent CPU fork checks on the three full parents substituted a CPU generator for the incompatible CUDA generator only for deterministic initial conversion. GPU replay and comparative learning measurements remain pending.

### Before accepting a comparison

After a completed boundary, make independent sealed copies named `SEED-off` and `SEED-fp32` in a new study directory. Use the same source revision that produced the runs. The original 288-round path must be archived alongside the earlier 258 and 272 stages. Use a new output filename per horizon and seed.

```sh
python -B -m tools.residual.q3_compare "$ARCHIVES" "$SEALED_STUDY" new.json \
  --seed "$SEED" --end "$END"
```

The [comparison check](../../tools/residual/q3_compare.py) rejects a changed parent history, incorrect correction count, nonfinite carry, mismatched lesson or probe identities, or a different conversion or first update. Only elapsed observation time is excluded from first-update comparison. A direct replay must also reproduce the model digest and frozen, familiar and fresh hits at every round. Carry may change those later outcomes. Replaying archived records through the checker validates the measurement code only. A new GPU trajectory is needed to demonstrate independent reproduction.

### Timing the paired screen

After the independent comparison succeeds, run `python -BS -m tools.residual.carry_speed COMPARISON.json new.csv LOG_1 [LOG_2 ...]`. The logs must include a separate launch to 273 and a resume to 274 per treatment, followed by a resume to 288 for the full stage. Reconcile each interval against the audited metrics. Report elapsed invocation seconds separately from training seconds. The wall measure includes repeated startup, saving and evaluation, excludes scheduling gaps and has one-second timestamp resolution.

The two-round diagnostic has disproportionate restart overhead. Its denominator and panel count differ from the 16-round parent window. Only the full stage supports the planned 16-round comparison. Compare the fresh mean, frozen losses and total wall time together. A slower trajectory with identical damage can appear to lose fewer answers per minute. Never promote a negative slope for that reason.

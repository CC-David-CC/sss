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

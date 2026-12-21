# How much of a missing gradient can eight directions recover?

Eight practice-derived directions removed **35–42%** of squared error in one matrix across three trained seeds. The strongest rank-eight control removed less than 0.004%. The full gradient produced the largest loss decrease in all three probes. Running the probes cost more than computing both reference gradients.

[Measurements](fixture-v1/directions-jvp.json) · [CPU procedure](../../sss_integration/ascii_directional.py) · [Source checkpoints](P4.md) · [Research map](RESEARCH.md)

## One controlled intervention

Use the sealed third-round T1 K1 models from the P4 study. On each copy, run two passes through the same eight blocks in FP32. Check the predictions match when gradients include both passes (full) or only the final pass (short). Measure gradients of the first attention output matrix, a 512 by 512 projection. Keep all other weights fixed.

Fit a basis using the difference **full minus short** on ten training-bank examples, five counting and five equality. Center the ten vectors, diagonalize the sample Gram matrix in FP64 and project back into parameter coordinates. Compare ordered prefixes of this basis with orthonormal Gaussian directions and distinct coordinate axes. Match the number of probes. The same four other practice questions, two per skill, provide the probe loss and gradient. They are separate from the fit examples and may have been seen during scratch training. No evaluation answers or blind items enter the procedure.

For direction v obtain the full derivative by a forward-mode Jacobian-vector product (JVP). Compare with the reverse gradient dotted with v. Add only the part missing from the short gradient. For the corrected gradient c, report one minus the squared distance between full and c divided by the squared distance between full and short. This measures gradient recovery. The fit variance uses a different denominator and different examples.

| Seed | First direction, fit variance | Recovered at 1 | At 2 | At 4 | At 8 | Random at 8 | Coordinates at 8 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 4201 | 95.16% | 2.60% | 33.39% | 39.11% | 42.18% | 0.00180% | 0.00299% |
| 4202 | 98.92% | 0.95% | 2.43% | 3.67% | 38.53% | 0.00196% | 0.00104% |
| 4203 | 77.06% | 0.35% | 0.37% | 31.20% | 34.96% | 0.00392% | 0.00274% |

**A dominant fit direction transferred poorly by itself.** On 4202, the first direction explained almost 99% of centered fit variation and removed less than 1% of the squared error on the separate examples. A high variance threshold alone would have discarded useful directions.

## Does the correction help a trial step?

Take a temporary negative gradient step of length 0.001 times the original matrix Frobenius norm. Use the same radius per seed. Evaluate on the four examples used to propose the step. The table reports original minus trial loss, so larger is better. The JSON records the signed change in the opposite order. Verify that the original model identity is unchanged after all trials.

| Seed | Short | Eight principal directions | Full | Fit and controls, s | Eight JVPs, s | Both reverse measurements, s |
|---|---:|---:|---:|---:|---:|---:|
| 4201 | 0.002850 | 0.021471 | 0.033181 | 5.82 | 15.59 | 2.29 |
| 4202 | 0.000453 | 0.001839 | 0.002906 | 5.69 | 16.83 | 2.23 |
| 4203 | 0.000355 | 0.001501 | 0.002561 | 5.83 | 15.61 | 2.23 |

The largest absolute discrepancy between a JVP and its reverse-mode check was 3.28e-7. Times come from single-thread CPU execution with deterministic math attention. JVP timing sums directional calls only, in fixed method order with possible first-call overhead. Eight FP64 directions occupy 16 MiB per basis. The diagnostic keeps all three bases, gradient rows, intermediate copies and the model. Logical basis bytes do not measure peak process memory. No inference or training speedup follows.

Run from revision 600995d with PyTorch 2.10 CPU, the pinned ASCII School v2 bank and independently verified P4 copies, using a private new output path.

```sh
python -m sss_integration.ascii_directional "$BANK" "$P4_COPIES" "$NEW_AGGREGATE"
```

Each source under the copies directory has the relative name `p4-SEED/p4-SEED-1-1/parent.pt`. The procedure checks both file and model digests. Open **Fast screens → Recurrent sensitivity** in the [offline explorer](README.md) to inspect each prefix. These observations cover parts of 48, 49 and 80. Next compare uncentered mean plus centered directions, held-out skills, distinct probes per seed and longer recurrences. Require a measured benefit on whole answers before treating this as a training policy.

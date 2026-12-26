# A stable value code helped most early in training

[Protocol, generator and commands](PROTOCOL.md) · [Evidence index](../DNPA-EVIDENCE.md) · [Seed results](summary.json) · [Checkpoint curves](curves.jsonl)

**Keep the value encoder frozen for the next routing experiment.** It retained all 384 held-out answers and all 192 edit groups in every seed. It also learned to copy sooner than exact backpropagation (BP). The late difference in retained groups was smaller than our five-point threshold. Query-conditioned synthetic gradients still failed even with a correct route. This study tests copying with a privileged selector, so it cannot show whether a student can learn the traversal.

![Retained distinctions and value diversity by training step](learning.svg)

## Retention, fit and cost

Seed order is 6201, 6202, 6203. A new answer or group was wrong at step zero and correct at both steps 192 and 384. A successful group requires the original and all seven edits. Rates are medians over three measured windows including validation, checkpointing and independent probes. See the [timing boundaries](PROTOCOL.md) for excluded work.

| Producer update | Final practice /384 | Final held-out /384 | Retained answers /384 | Retained groups /192 | Answers/s |
|---|---|---|---|---|---:|
| Frozen | 384, 384, 384 | 384, 384, 384 | 384, 384, 384 | 192, 192, 192 | 202.25 |
| Exact BP | 384, 384, 379 | 383, 384, 376 | 380, 384, 375 | 180, 192, 177 | 171.83 |
| BP with dropout | 384, 384, 384 | 384, 384, 383 | 376, 370, 382 | 178, 162, 185 | 176.81 |
| Norm-scaled BP | 384, 384, 384 | 384, 384, 384 | 381, 384, 384 | 183, 192, 192 | 180.52 |
| Matched noise | 181, 5, 2 | 198, 7, 2 | 70, 0, 0 | 1, 0, 0 | 0 |
| Plain DNI | 4, 4, 9 | 2, 1, 7 | 0, 0, 0 | 0, 0, 0 | 0 |
| Context DNI | 7, 2, 6 | 1, 0, 4 | 0, 0, 0 | 0, 0, 0 | 0 |
| Shifted context | 7, 1, 4 | 8, 0, 1 | 0, 0, 0 | 0, 0, 0 | 0 |
| Early context update | 7, 2, 6 | 1, 0, 4 | 0, 0, 0 | 0, 0, 0 | 0 |

* **Equal steps.** From 48 to 96 updates freezing retained 154, 170, 185 groups against BP's 91, 84, 87. From 192 to 384 the advantage fell to 12, 0, 15 groups, averaging +4.69 percentage points. The paired 95% graph bootstrap interval was +2.95 to +6.60 points conditional on these seeds. The threshold lies inside that interval. Scaled BP gained 3, 0, 15 groups. Dropout changed retention by −2, −30, +8. The measured effects vary across seeds.
* **Equal time.** At common training-window budgets of 1.318, 1.347 and 1.333 seconds, the last recorded frozen checkpoints were at 384 updates, with all groups correct. Other arms had reached their 192-update observation. BP had 184, 192, 191 groups correct there. Coarse checkpoints cannot locate an exact crossing time.
* **Comparable fit.** The closest noninitial practice-NLL matches for frozen vs BP gave 192 vs 187, 192 vs 192, and 192 vs 191 correct groups. No synthetic or noise arm matched BP within 0.05 nats. Those students underfit. The data provide no evidence that synthetic credit improved regularization at comparable fit. Dropout 0.30 won calibration with 173/192 groups versus 133/192 for 0.10. Both split restarts reproduced uninterrupted training.
* **Update timing.** Early context updated the producer before the decoder ran on detached original packets. All six saved student and predictor identities matched synchronous context within each seed. Median training-window times were 1.519 and 1.516 seconds respectively. Releasing the dependency did not demonstrate lower latency. Every arm paid for shadow predictors.

## Causal checks and credit

Across the three runs on the same 192 tables, freezing got both answers right in all 576 pairs for each edit. Shuffling queries left 2, 3 and 1 answers correct per 384. BP got both right 570 times for key changes, 567 for relation changes and 569 for necessary edges. Context DNI flipped 285, 288 and 291 predictions on these edits but got **zero** pairs right. It also flipped 489 times after renaming and inversion. Reordering rows produced zero flips even for these failing students.

On the BP trajectory at step 192 the median relative squared error for the context predictor was 1.000943 for one consumer, 1.000997 for two and 1.001075 for three. Predicting zero gives 1. The practice mean gave 1.000101, 1.000169 and 1.000249. Shifting predicted read derivatives between tables while retaining the right row gates gave 1.000570, 1.000489 and 1.000239. The model saw query bits, ordered relations, read state and consumer ID. No label was provided. The third identity was unseen in training. The [curves](curves.jsonl) also include linear, plain and route-gated predictions, sign disagreement and cosines.

## Why an apparently aligned update can still fail

We replayed every training trajectory and compared the actual producer step after clipping and AdamW to a one-step exact alternative from the same weights and moments. We also measured how the entire 256-value code moved from its frozen initialization and from an independently evolving BP model. See [6201](drift-6201.json), [6202](drift-6202.json) and [6203](drift-6203.json).

| Treatment | Step 48 parameter cosine | Step 384 parameter cosine | Final effective rank |
|---|---|---|---|
| Frozen | Undefined | Undefined | 21.49, 23.03, 23.84 |
| BP | 1, 1, 1 | 1, 1, 1 | 10.71, 11.82, 12.39 |
| Plain DNI | .988, .979, .976 | −.152, .211, .537 | 1.01, 2.20, 1.58 |
| Context DNI | .929, .884, .851 | .812, .169, .356 | 1.55, 3.48, 1.20 |

Effective rank is the exponential of entropy of the normalized squared singular values after centering. By step 48, plain DNI's value codes were already 262, 253 and 256 units from the BP codes in Frobenius norm. Their local updates could agree while their trajectories diverged. At the end, the value codes varied along few directions and copying failed. This association warrants a stable-code control. It does not identify a unique cause.

## Reproduce and audit

[Code revision 2d93381](https://github.com/CC-David-CC/sss/commit/2d93381279c158dc4aaf073aa344740f62d96cc8) contains the training, independent evaluation, drift and reduction commands in the [protocol](PROTOCOL.md). All 162 snapshots replayed, including validation checks. The final weights, predictors, optimizer buffers, RNG states and cursors matched the separate trajectory reconstructions. Twenty-seven targeted tests passed. The [public audit](../../../tools/residual/audit_dnpa_v2.py) and [endpoint regression](../../../sss_tests/test_dnpa_v2_evidence.py) regenerate all four panels, check the calibration and schedule digests, and reconcile public aggregates and the chart. They can bound retention from the published counts. Recovering the paired intersections requires independent replay.

```sh
python -BS -m tools.residual.audit_dnpa_v2
python -BS -m unittest sss_tests.test_dnpa_v2_evidence
```

No blind data, promotion decisions or 30.48M weights were used. The next study separates learning a route from learning to copy by fixing a trained decoder and stable value code, then releasing those constraints individually.

Independent archive manifest SHA-256 was
`4ee26b418117bba3c69cb0ae20abb503e705bc3961c8ab3acab8156c6b664c7f`.
The remote checksums matched and the checksum dry run returned no changes.

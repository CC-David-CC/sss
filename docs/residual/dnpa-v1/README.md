# Freezing the packet producer helped copying, while learned routing failed

[Protocol and tests](../DNPA-EVIDENCE.md) · [Seed effects](summary.json) · [All checkpoint measurements](curves.jsonl) · [Aggregate audit](../../../tools/residual/audit_dnpa.py)

**On this lookup task, training the decoder on a stable random encoding of each value was enough.** With oracle routing, all three frozen-producer students answered every held-out query and every edit correctly at step 192. Changing the query or a necessary fact changed the output correctly. Shuffling the queries eliminated every success. The oracle did the traversal, so these results establish copying from a selected value. The learned router and decoder together produced at most three correct answers per 384 on any final checkpoint.

![Oracle-routed copy and edit curves by step](learning.svg)

## What survived from step 96 to 192?

A group comprises the first query and seven interventions, including the second query. Count a new group if it failed at initialization and all eight generated answers were correct at both later checks. Seed order is 6101, 6102, 6103. Fit uses 384 practice answers. The last column is the median of three instrumented rates.

| Route and producer update | Final fit /384 | Final held-out /384 | Final groups /192 | Retained groups /192 | Groups/s |
|---|---|---|---|---|---:|
| Oracle, frozen | 384, 384, 384 | 384, 384, 384 | 192, 192, 192 | 187, 192, 192 | 11.97 |
| A · Oracle, exact | 383, 371, 373 | 384, 375, 367 | 190, 164, 156 | 145, 148, 141 | 8.75 |
| Oracle, unconditioned | 1, 4, 5 | 1, 3, 3 | 0, 0, 0 | 0, 0, 0 | 0 |
| C · Oracle, route-gated | 2, 4, 3 | 1, 1, 1 | 0, 0, 0 | 0, 0, 0 | 0 |
| B · Learned STE, downstream BP | 5, 0, 2 | 2, 2, 2 | 0, 0, 0 | 0, 0, 0 | 0 |
| D · Learned STE, route-gated | 3, 0, 3 | 1, 3, 1 | 0, 0, 0 | 0, 0, 0 | 0 |

Freezing added 42, 44 and 51 retained groups over A, averaging **+23.8 percentage points**. A paired graph-family bootstrap gave a 95% interval of +20.1 to +28.0 points conditional on these three seeds. This exceeds the exploratory five-point threshold. C−A was −75.3 points (−79.0 to −71.2). D−B was zero in all seeds. The resulting +75.3 point interaction comes from the two learned-route arms both failing. It gives no evidence of a synthetic benefit. The earlier 48-to-96 comparison likewise favored freezing, with 155, 174 and 145 groups versus 38, 77 and 23 for A.

Each run processed 61,440 supervised tokens. Training including shadow prediction took 1.51–2.22 seconds. The predictor and credit-selection block accounted for 0.86–1.16 seconds. Including recorded evaluation, checkpoint writes and independent probes took 15.96–30.94 seconds. The first A replay bore an especially large cold-start cost. Timings exclude setup and archive transfer. Use the counts for learning comparisons. These are synchronous updates with exact downstream observation on every training step. This study cannot establish a latency improvement.

## Did the answers depend on the right facts?

Counts below sum three paired seeds over the same 192 tables, giving 576 observations per column. They are dependent. Each cell shows **both correct / predictions changed**. On an invariant edit, the second count measures spurious changes.

| Intervention | Oracle frozen | Oracle exact | Learned STE with BP |
|---|---:|---:|---:|
| Different key | 576 / 576 | 548 / 575 | 0 / 237 |
| Different last relation | 576 / 576 | 550 / 576 | 0 / 356 |
| Necessary edge swap | 576 / 576 | 549 / 576 | 0 / 78 |
| Reorder rows | 576 / 0 | 562 / 0 | 3 / 0 |
| Rename IDs and invert | 576 / 0 | 548 / 28 | 0 / 550 |
| Irrelevant edge swap | 576 / 0 | 562 / 0 | 3 / 35 |
| Alternative path | 576 / 0 | 560 / 9 | 3 / 358 |

For A, changing the relation moved mean original-minus-edited sequence log probability from +52.95 to −52.22 nats. B moved from +0.002 to −0.030. In B the directional margin was correct on both sides 84 times, yet no pair had both generated answers correct. B followed the entire correct route on 17, 33 and 51 of 384 queries. Forcing oracle routes at evaluation recovered only 5, 5 and 3 correct answers. The decoder also failed to learn to copy under this training regime.

By one, two and three hops, A got 379, 376 and 371 correct across seeds out of 384 each. B got 0, 2 and 4. For the frozen oracle control the scores were 384 at every length, falling to zero with swapped query reads and to 40/384 per seed with shuffled value rows. Prefix probes and per-hop route and retrieval changes are in the checkpoint file. Prefixes use the ultimate answer as target. A path can revisit a node, so an early correct answer need not reflect successful traversal.

## Could predictors estimate held-out credit?

These are median squared errors relative to predicting zero **on A's trajectory**, with lower better. Each snapshot uses 192 held-out tables and the predictor trained alongside that student. One query and the two-query joint loss are checked against direct differentiation. The third query changes the key, yielding a fan-out never used for training. The training mean uses practice credit only.

| Step | Consumers | Zero | Mean | Linear | MLP | Route-gated | Shifted gate |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 24 | 1 | 1 | 1.000055 | 1.007329 | 1.001675 | 1.002288 | 1.000244 |
| 24 | 2 | 1 | 1.000094 | 1.015298 | 1.003034 | 1.002375 | 1.000177 |
| 96 | 1 | 1 | 0.999975 | 1.001026 | 1.000267 | 1.000263 | 1.000173 |
| 96 | 2 | 1 | 0.999991 | 1.001780 | 1.000505 | 1.000418 | 1.000246 |
| 96 | 3 | 1 | 1.000013 | 1.002424 | 1.000680 | 1.000464 | 1.000251 |
| 192 | 1 | 1 | 0.999987 | 1.000754 | 1.000085 | 1.000017 | 1.000027 |
| 192 | 2 | 1 | 0.999982 | 1.001376 | 1.000154 | 1.000017 | 1.000017 |
| 192 | 3 | 1 | 0.999999 | 1.002060 | 1.000242 | 1.000022 | 1.000042 |

On C's own step-96 trajectory the two-consumer gated predictor beat zero narrowly in every seed (0.99618, 0.99932, 0.99940). It still retained zero groups. Practice performance indicates substantial underfitting. A genuine query, state and consumer predictor, a tuned conventional regularizer, matched perturbations, comparable-fit comparisons and true unlocked updates remain open. A stable frozen representation is an essential control for those experiments.

## Reproduction and limits

Use [training revision 7318d6c](https://github.com/CC-David-CC/sss/commit/7318d6c160fe20d45bae4eb33b404efcbc7419c4) and [probe revision 5aa7ab0](https://github.com/CC-David-CC/sss/commit/5aa7ab01c1bee9bc0c3d0f37b29b658412579f85) with the [commands and definitions](../DNPA-EVIDENCE.md). All 162 snapshot checksums and validation counts replayed. Twenty targeted tests passed. Run `python -BS -m tools.residual.audit_dnpa` from the repository root to check the public aggregates and plot. The public audit checks feasible retention bounds. Reproducing exact paired intersections needs the independent replay.

This is a structured-input, next-token pilot. All arms saw the same tables and practice order within each seed. No blind tests or promotion decisions were involved. No result establishes behavior on raw ASCII School prompts, unseen dependency lengths, the original 21 skills or a theoretical ceiling.

The independent archive passed file checksums and an empty checksum dry run.
Archive manifest SHA-256 is `6130e7147d94b923f49a3639db44d5dd42ec8d93099e642534de8c40fa55fe74`.

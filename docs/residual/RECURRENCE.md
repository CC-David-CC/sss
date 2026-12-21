# Recurrent computation on the 30M ASCII School model

[Research map](RESEARCH.md#7186--recurrent-computation-and-credit-assignment)

Record **space** as distinct stored parameters and bytes, **time** as forward invocations and work, **precision** by representation and execution stage, **state** as persistent and transient memory, and **credit assignment** as differentiated invocations and retained intermediates. Also report active distinct parameters. A repeated call reuses the same physical weights. Its cost still counts.

## Priority screen

Each row is a proposed training comparison. N is the physical block count, T the training loop count and K the number of final loops differentiated. Inference depth is independent. A blank GPU allocation means no launch. No result transfers from a synthetic gradient check to a training cell.

| Arm | N | T | K | Earlier information | Training result |
| --- | --- | --- | --- | --- | --- |
| Baseline | 8 | 1 | 1 | Full history | Pending |
| A | 8 | 2 | 1 | Detached prefix | Pending |
| B | 8 | 4 | 1 | Detached prefix | Pending |
| C | 8 | 8 | 1 | Detached prefix | Pending |
| D | 8 | 16 | 1 | Detached prefix | Pending |
| E | 8 | 32 | 1 | Detached prefix | Pending |
| F | 8 | 8 | 2 | Detached prefix | Pending |
| G | 8 | 8 | 4 | Detached prefix | Pending |
| H | 8 | 8 | 8 | Full history | Pending |
| I | 8 | Uniform 1–16 | 1 | Detached prefix | Pending |
| J | 8 | Uniform 1–16 | min(4,T) | Detached prefix | Pending |
| K | 8 | 8 | 1 | Training-only PCA and directional sensitivity | Pending |

Keep T=64, K=1 as a separate stress check for 512 block calls and eight differentiated calls. Do not repeat the input embedding or final prediction head in the count. The 30,482,944 parameters include 65,536 tied embedding entries and 512 final normalization entries outside the core. The 30,416,896 core parameters are stored once. The head and input share storage but make separate operations.

## Acceptance sequence

1. Verify T=K=1 against the existing model in both logits and gradients. Preserve the input path in every differentiated loop. Detach only after a nonempty prefix. Use independent recurrent state per example. At fixed T vary K and check identical logits.
2. Use the same training examples at every comparison point. Record actual block calls, saved tensor bytes excluding shared parameters, state drift, gradient cosine, relative error, sign differences and per-layer effects. Zero norms are undefined. Include an opposing-gradient fixture. Measure actual peak memory separately from saved tensor payload.
3. Restore matched moments before every proposal. Test the signed, clipped optimizer update on the same practice objective. Keep original states intact. Report equal examples, equal wall time and equal total work as separate comparisons. No evaluation signal enters update selection.
4. For K less than T, project the **missing** component onto an orthonormal training-only basis U. Add U times U-transpose times the difference of full and suffix gradients to the suffix estimate. Estimate the full directional term with forward sensitivities. Do not count the suffix contribution twice. Verify on fully differentiated reference cases before scaling. Use matched random directions.
5. Train on lengths 1–4 and score held-out chain lengths 5–128 using a disjoint generator stream. Randomize edge order, labels and distractors. Include addition carry, pattern repair, nested delimiters, indexing, pointer traversal, state machines and sorting. Sweep inference depths 1, 2, 4, 8, 16, 32, 64, 128 on frozen checkpoints. A reference algorithm's step count is not a lower bound on parallel solutions.
6. Publish a depth by distance table, exact numerators and denominators, errors, latency, instability and independent-seed variability. Report any losses beyond training depth. Predeclare a reliability threshold and uncertainty method before calling a chain length solved. Keep selection and final blind testing separate.

The AdamW residual continuation and these experiments have separate identities. Random depth has its own checkpointed RNG. Test changing precision, auxiliary supervision, stopping, KV sharing and protected circuits individually after the fixed-depth controls.

## Scratch CPU diagnostic

[Aggregate measurements and per-layer errors](fixture-v1/depth.json). At seed 4201 we used two SSS practice examples with five supervised characters, starting each proposal from the same random initialization. Each pass adds the original embedding to the prior state, then applies the eight shared blocks. The first pass starts at the embedding. No KV cache. We made one clipped AdamW update at 0.00055 with fresh moments in each case. These are training probes only.

| Forward loops | Backward loops | Block calls | Differentiated | Saved MiB | Cosine vs full | Loss before | Loss after |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 1 | 8 | 8 | 67.96 | 1 | 5.312 | 2.786 |
| 2 | 1 | 16 | 8 | 67.96 | 0.396 | 5.329 | 1.771 |
| 2 | 2 | 16 | 16 | 134.89 | 1 | 5.329 | 4.661 |
| 8 | 1 | 64 | 8 | 67.96 | 0.229 | 5.386 | 2.234 |
| 8 | 2 | 64 | 16 | 134.89 | 0.314 | 5.386 | 2.221 |
| 8 | 4 | 64 | 32 | 268.73 | 0.411 | 5.386 | 2.330 |
| 8 | 8 | 64 | 64 | 536.43 | 1 | 5.386 | 5.375 |
| 64 | 1 | 512 | 8 | 67.96 | Unknown | 5.121 | 2.632 |

Saved MiB measures unique nonparameter storage referenced by autograd before backward. This excludes transient workspace and does not measure peak VRAM. Logit digests match across K within T. At T=8 and K=1, 11,809,366 of 30,482,944 nonzero pairs had opposite signs. Full-history gradients are the derivative reference. A fixed optimizer step along them need not minimize the measured loss. There is no matched full-history T=64 gradient or evidence here about longer training.

# How the selector experiment works

[Results](README.md) · [Original task and supplied controls](../KEY-CHOICE.md) · [All readings](readings.csv)

## Decision fixed before comparing scores

The task is to choose the next instruction from the returned key. A correct solution must respond to changes that affect the answer while tolerating other edits. We used development problems throughout. We left the locked assessment and Level 0 unchanged.

The experiment plan was recorded locally at 15:14:58 UTC on December 29, 2026. After timing practice on one seed and before opening scores, we committed at 15:22:18 UTC to extending **all 24 histories** from 12,288 through 49,152 updates. After training had begun and before opening scores, we added the exhaustive diagnostic at 15:33:41 UTC and specified its signed margin at 15:41:46 UTC. The primary outcome remained the same groups passing at both 9,216 and 12,288. The longer comparison pairs 36,864 with 49,152. These are observations at the two endpoints. A group can fail in between readings.

The three independent training seeds were 8212, 8213 and 8214. A seed changes both the initial model and the training order. Both layouts received the same example permutations for a given seed. Each layout had four copies with the same initialization, one per teaching schedule. We checked matching order fingerprints across layouts and matching weights before the schedules diverged. The shared tables and rules make the groups dependent across training histories. Scores are paired descriptive counts.

## Inputs and training

1. Start with a first table, a starting ID and instruction A or B. Read the first table. The selector receives the resulting key and a rule displaying two rows of six IDs each, labeled C and D.
2. Use one triple for each of twelve IDs. The bits encode equality with the returned key, membership in the first row and membership in the second. Another four bits show the two operation labels in display order. Neither head receives an answer, training label, table or source instruction.
3. Predict C or D. The second table is queried with this operation and the first read's key. For the symbolic test, both lookups are exact. The fixture guarantees that an incorrect operation returns an incorrect answer. The frozen reader test scores each read, instruction and final answer separately.
4. The action head learns with cross-entropy in every arm. A separate head can receive a loss for identifying the row containing the key. Its prediction is never fed to the action head. Both heads depend on shared features, so the row loss can change the subsequent choice.

| Layout | First layer | Before the heads | Parameters | Linear weight multiplies per example |
|---|---|---|---:|---:|
| Flat | 36 to 32, ReLU | Four display bits appended, 36 to 29, ReLU | 2,377 | 2,312 |
| Aligned | Shared 3 to 64, ReLU on each ID, sum divided by √12 | Four display bits appended, 68 to 29, ReLU | 2,377 | 4,392 |

Both have four final logits from a linear projection of width 29. The counts include all biases in parameters and omit biases, pooling and nonlinearities from the multiply counts. The flat network receives the same facts. Alignment imposes a specific permutation symmetry before the hidden layer. Different intermediate widths, shared weights, pooling and arithmetic costs change together. A difference here cannot isolate one of them.

| Schedule | Matching-row loss weight and target |
|---|---|
| Action only | Zero throughout |
| Always | One throughout, correct row |
| Fade | One through 3,072, linearly reduced to zero at 6,144 and zero thereafter, correct row |
| Shuffled | Same weights as Fade, with row targets independently permuted within each batch |

Shuffling preserves the batch frequencies and allows chance matches. The schedules change supervision during training. They supply the same information at inference.

Each block of 96 updates presents all 1,536 practice anchors exactly once in a new order, batch size 16. One run sees 512 such blocks, or 786,432 presentations. Its 16 practice table pairs produce 768 unique selector inputs, each present twice per block. The four validation pairs and four fresh pairs have their own membership sets, disjoint after collapsing rotations and complements. The symbolic feedback uses the base view in practice. Evaluation uses all eight views on validation and fresh, 96 ordered anchors per pair. See [the case generator](../../../../sss/suites/ascii_school/learned/key_choice.py).

The optimizer was AdamW with learning rate 0.001, weight decay 0.01, gradient norm clipping at 1.0 and a single CPU thread. We saved the weights and optimizer together and preserved both across the 12,288 boundary. The measured build used PyTorch 2.7.1 with deterministic algorithms. Timings depend on the machine and include neither graph generation shared across runs nor live inference. Rebuilding with a different library or platform may change the results.

## How to read the controls

- A **switch** edit changes the first table so its new key belongs to the other row. A **stay** edit changes the key but keeps it in the same row. A paired success requires the base and edited paths to be correct.
- Reversing the assignment of C and D changes the required operation. Moving a whole row to another display position preserves its meaning. Other checks reorder table rows, rename IDs consistently or use a different source that reaches the same key.
- The strict group count requires all eight paths. Repeated views make it stricter than individual accuracy. They do not multiply the number of independent examples.
- Removing the key from the selector leaves each rule balanced. Any deterministic response gets half the individual choices and zero switch pairs. A second intervention adds one modulo twelve to only the selector's key. In both tests the second read still uses the original first result.
- The [finite audit](FINITE.md) enumerates every selector input after freezing. It includes practice and other development cases. Two decisions with similar scores can differ in how far the correct action's logit clears its rival.
- The [recorded comparison](RECORDED.md) holds one previously trained 30M reader fixed. Its existing responses cover both row orders and every valid key. We change the query to reach the desired alternative key on the unchanged first table. We omit the ID-renaming edit and use twelve new membership sets. This gives seven views and 1,152 groups. Any valid wrong key is followed as returned. A first response without a valid key and stop ends the attempt. A lucky final answer cannot repair a failed path. This replay measures neither live speed nor transfer across different readers.

## Rebuild the figures and tables

From the repository root with Python 3.11 or later, choose an empty directory outside the checkout. This part uses the standard library and public aggregates only. The output directory for each stage must be new.

```bash
set -eu
report=docs/residual/learned-composition/KEY-SELECTION
work=$(mktemp -d)
python3 -BS -m tools.residual.learned.key_results --counts "$report/counts.json" "$work/charts"
python3 -BS -m tools.residual.learned.finite_results "$report/finite.json" \
    "$report/counts.json" "$work/charts/FINITE.md"
python3 -BS -m tools.residual.learned.recorded_results "$report/recorded.json" \
    "$report/counts.json" "$work/charts/RECORDED.md"
for f in counts.json DETAIL.md readings.csv strict.svg switch.svg answers.svg helper.svg FINITE.md RECORDED.md
do
    cmp "$report/$f" "$work/charts/$f"
done
```

## Run the local tests and recreate training

Use a local environment with PyTorch and the repository's existing dependencies. The commands below intentionally run sequentially. The three controls with an auxiliary head use the exact same action loss as the first run. The first checkpoint is at update zero.

```bash
set -eu
export CUDA_VISIBLE_DEVICES="" PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 -B -m unittest -v \
    sss_integration.learned.test_conditional \
    sss_integration.learned.test_conditional_replay \
    sss_integration.learned.test_finite_keys \
    sss_tests.test_key_choice sss_tests.test_key_results \
    sss_tests.test_recorded_results sss_tests.test_finite_results \
    sss_tests.test_composition_actions sss_tests.test_composition_instructions \
    sss_tests.test_learned_order_matrix sss_tests.test_order_replication
work=$(mktemp -d)
for seed in 8212 8213 8214
do
    for layout in flat aligned
    do
        for arm in action always fade shuffled
        do
            run="$work/pilot-$seed-$layout-$arm"
            python3 -B -m sss_integration.learned.conditional \
                "$run-12288" "$seed" "$layout" "$arm" --through 12288
            python3 -B -m sss_integration.learned.conditional \
                "$run-49152" "$seed" "$layout" "$arm" --through 49152 --previous "$run-12288"
        done
    done
done
python3 -BS -m tools.residual.learned.key_results --runs "$work" "$work/report"
python3 -B -m sss_integration.learned.finite_keys "$work" "$work/report/finite.json"
python3 -BS -m tools.residual.learned.finite_results "$work/report/finite.json" \
    "$work/report/counts.json" "$work/report/FINITE.md"
```

The published fit ran both intervals in the same process per seed and layout with a rotated order of arms. The script above runs each interval separately. Its step count, optimizer restoration and seeded practice streams are the same. Compare counts and model fingerprints separately from elapsed times.

The additional readout requires a locally held, verified E3 census for reader 7614. Its identity is pinned by the [replay module](../../../../sss_integration/learned/conditional_replay.py). The [E3 reproduction guide](../REPRODUCE.md) describes the source records. Checkpoints and individual responses stay outside this repository. The public counts alone support rebuilding the recorded table.

```bash
python3 -B -m sss_integration.learned.conditional_replay \
    "$E3_CENSUS" "$work" "$work/report/recorded.json"
python3 -BS -m tools.residual.learned.recorded_results "$work/report/recorded.json" \
    "$work/report/counts.json" "$work/report/RECORDED.md"
```

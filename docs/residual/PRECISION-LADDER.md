# Starting with Q1 and learning at higher precision

**Proposed by CC-David-CC.** Can a one-bit start preserve useful answers while a second, third and fourth bit let the network learn harder skills? The first two training rounds are measured on all three seeds. The final comparison still requires the later stages.

[Signed results and gaps](signed-long/README.md) · [Three verified conversions](fixture-v1/q1-lift.json) · [CPU verifier](../../tools/residual/precision_lift.py) · [Codecs](../../sss_integration/ascii_packed.py)

## What survived the first switch?

Each parent is a sealed 30,482,944-parameter model trained from scratch for 256 rounds with Q1 matrices, Q4 gradient sums and BF16 AdamW moments. All three initializations are included. Conditioning the experiment on the strongest seed would overstate how well it transfers.

| Seed | Frozen right / 675 | Fresh right / 168 | Matrix weights checked | Changed at Q1 → Q2 | Zero at entry to Q2 |
|---|---:|---:|---:|---:|---:|
| 4201 | 336 | 86 | 30,474,240 | 0 | 0 |
| 4202 | 295 | 79 | 30,474,240 | 0 | 0 |
| 4203 | 331 | 79 | 30,474,240 | 0 | 0 |
| All | 962 / 2,025 | 244 / 504 | 91,422,720 | 0 | 0 |

SSS verified the checkpoint sidecar, candidate identity, optimizer state and step count, then compared decoded FP32 values after packing. The 8,704 dense parameters per model stay outside the matrix codecs. Q1 represents each group of 32 values as signs times a shared magnitude. In these checkpoints Q2 exactly represents those two values and adds zero. **The first update is where the test becomes interesting.** If the update rarely crosses the rounding threshold, the third level can remain unused. If the maximum magnitude grows, the whole group's scale can move without a sign change. Track both effects.

The CPU rehearsal also passed each converted matrix through Q3 and Q4 without training between conversions. The largest absolute change in either subsequent step was 1.49 × 10⁻⁸. Training changes that situation. For example, a Q3 group with magnitudes 1, 2 and 3 cannot be represented exactly on the usual Q4 grid with step 3/7. Measure the immediate conversion effect again at every trained boundary. The diagnostic below covers just the first transition.

## What happened after training resumed?

[Graph, seed matrix and retention](switch-258/README.md) · [Aggregate audit](fixture-v1/first-audit-v1.json) · [Scale and rounding experiment](TERNARY-SCREEN.md)

The rate changed **once**, from 0.00055 at round 256 to 0.0001375 for all four treatments. The Q1 control received exactly the same rate reduction. A jump directly to Q4 skips both Q2 and Q3. The staged paths that begin at Q2 are still indistinguishable at round 258.

![First switch from Q1](switch-258/scores.svg)

* Across three seeds, staying at Q1 retained 876 of the 960 correct answers on the replay host, lost 84 and gained 120. Q1 has 952,320 trainable shared magnitudes, plus binary signs and 8,704 dense parameters. AdamW also has separate moments. A count of one bit per matrix entry excludes those scales and other state.
* All Q3 and Q4 runs fell during round 257 and partially recovered during round 258. Direct Q4 moved from 963 after conversion to 383 and then 486. This does not imply that Q4 is inherently poor. [Q4 trained from scratch](signed-long/precision.csv) reached 1,005 of 2,025 at round 256 with Q4 sums, a separate cohort.
* Standard Q2 scored 29 of 2,025 after 128 updates. Only 495 of 91,422,720 matrix entries were zero. The mean of the three median group ranges was 2.14 times the starting value. Quantization based on the largest value can amplify a whole group even when the signs barely move. The follow-up isolates this scale rule and rounding.
* Q3 and Q4 use stochastic rounding during updates. Q1 and standard Q2 use deterministic rounding. These are comparisons of complete training formats. The individual effect of bit count cannot be isolated from them.

### Reproducibility

The original training source is [7d657ef](https://github.com/CC-David-CC/sss/tree/7d657ef822a476c0797dea2d03fb155c76fd0eae). Use a separate output per seed and arm. Set CUBLAS_WORKSPACE_CONFIG to `:4096:8` on an authorized GPU. Run the command below for seeds 4201–4203 and arms stay, ladder, skip2 and jump. Supply the existing immutable lesson bank and sealed per-seed parent. The reservation argument is the Unix expiry of that allocation.

```sh
python -m sss_integration.ascii_precision_path "$BANK" "$PARENT" "$NEW_RUN" \
  --seed "$SEED" --arm "$ARM" --until 258 --reserved-until "$EXPIRY"
```

For the restart check, run through 257 and resume the same directory through 258. Copy finalized outputs into a separate read-only archive. The [CPU audit](../../tools/residual/path_receipt.py) expects the three q1-sum4-SEED-256-v1 parents and ladder-v1-258/SEED-ARM folders. For seed 4201 the two ladder folders are test-full-a and test-split-a. Their packed weights, dense tensors, optimizer, RNG and all panel predictions matched. The split replay contributes no extra seed.

```sh
python -m tools.residual.path_receipt "$ARCHIVE" first-audit-v1.json
python -BS -m tools.residual.path_chart docs/residual/fixture-v1/first-audit-v1.json new-report
```

Each archived run has a new identity. Rebuilding the report from the published aggregates reproduces the same bytes. A new training run has different timing and hardware receipts.

## Matched trial plan

Start from each seed's own verified round-256 Q1 checkpoint. Run three equal practice stages for an initial comparison. This is a screening budget. Extend promising and uncertain paths under the longer learning protocol. The 16-round stages cannot establish a plateau.

| Path | Rounds 257–272 | 273–288 | 289–304 | What it tests |
|---|---|---|---|---|
| Stay at Q1 | Q1 | Q1 | Q1 | Benefit of more practice alone |
| Jump to Q4 | Q4 | Q4 | Q4 | Whether intermediate stages help |
| Skip Q2 | Q3 | Q3 | Q4 | Starting the second phase with Q3 already learned |
| Skip Q3 | Q2 | Q4 | Q4 | Whether to spend the middle stage at Q3 |
| Every stage | Q2 | Q3 | Q4 | Gradual increases in precision |

Hold gradient sums at Q4 for the first comparison. Use the existing quarter rate of 0.0001375, 64 updates and 2,048 examples per round, with the same ordered uniform lessons, token masks, evaluation panels and step boundaries within each seed. All paths, including the Q1 control, change rate together. The five paths across three seeds budget 720 arm-rounds, 46,080 steps and 1,474,560 presentations before sharing identical prefixes. Record actual compute and re-use of prefixes separately.

- Preserve BF16 moments, AdamW step counters, the data cursor and RNG streams. Change codecs only after a completed update with empty gradient sums. Version each fork separately, verify its conversion, then test split versus uninterrupted execution. A regular resume must still reject a mismatched codec. A moments reset needs its own matched control.
- Record score and loss before conversion, immediately afterward with zero updates, after the first update and at each subsequent round. Use the same fresh panel for paired measurements at a boundary. Preserve every frozen hit ID privately. Keep familiar, fresh, frozen and sealed blind items separate.
- The primary comparison is the paired change in mean fresh whole-answer accuracy over rounds 289–304 versus jumping straight to Q4. Show all individual seeds and the equal-weight mean. Also compare with continuing Q1. Report signed points, acquired, lost, stable answers, per-skill changes, code occupancy, transitions into and out of zero, scale changes, throughput, peak memory and serialized bytes. A gain over staying at Q1 alone cannot demonstrate that gradual changes helped.
- Next, hold each weight transition fixed and vary gradient sums across Q4, Q8 and BF16 at equal budgets. Include FP32 sums as an additional Q3 diagnostic. Keep moments fixed. The current implementation expands packed sums for arithmetic. The sum precision describes storage between microbatches. It is distinct from the weight format, optimizer moments and post-update rounding residual.
- If Q2 remains stalled, compare its current nearest rounding with stochastic rounding at the same rate before varying the rate. Count unused zeros, excessive zeroing, changed codes and decoded movement separately. Include a higher-precision carry control in a separate comparison. No accumulator or schedule is assumed optimal.

Run only on a separately available allocation after checking memory, storage and restart behavior. Existing jobs and their original scores remain unchanged. The normal qualification rules continue to apply.

## Repeat the conversion check

On an authorized CPU host with PyTorch and the original read-only `q1-sum4/SEED` archives under `$ARCHIVE`, use a new output file.

```sh
python3 -m unittest sss_integration.test_ascii_precision_lift
python3 -m tools.residual.precision_lift "$ARCHIVE" new-lift.json
cmp new-lift.json docs/residual/fixture-v1/q1-lift.json
```

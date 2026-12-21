# Can a 30M model learn which row to read?

## What changed after 48 updates?

**Training a head to look at a key made it look at keys in general. The requested row still received about one sixth of the attention shared among the six keys.** In the main comparison, the correctly supervised model and a model trained to attend to the wrong row each completed 37 of 864 requests. Both started at 45.

![Complete answers per seed and attention on the requested key, with one-pass and two-pass controls](fixture-v1/attention.svg)

The 864 observations in a condition are 48 tables × six questions × three training seeds. The models saw the same tables. Each answer needed all six characters and the end marker. The results below count answers, including repeat observations of a table across seeds. All seeds had zero tables with six correct answers, including at the starting point.

| Training | Complete at start → round 1 → round 2 | Correct first character at end | Other skills kept from start | Frozen total / 2,025 | Fresh total / 504 |
| --- | ---: | ---: | ---: | ---: | ---: |
| A · Tokens | 45 → 41 → 33 | 81 | 1,301 / 1,438 | 1,346 | 333 |
| B · Key | 45 → 36 → 30 | 84 | 1,309 / 1,438 | 1,359 | 339 |
| C · Value | 45 → 39 → 42 | 87 | 1,300 / 1,438 | 1,348 | 336 |
| D · Both | 45 → 40 → 37 | 85 | 1,306 / 1,438 | 1,352 | 341 |
| E · Learned assignment | 45 → 37 → 32 | 83 | 1,298 / 1,438 | 1,348 | 327 |
| G · Wrong row | 45 → 40 → 37 | 85 | 1,307 / 1,438 | 1,353 | 341 |
| H · Two passes, tokens | 43 → 32 → 29 | 74 | 1,176 / 1,341 | 1,238 | 295 |
| I · Both on final pass | 43 → 33 → 30 | 76 | 1,179 / 1,341 | 1,243 | 302 |
| F · Key then value | 43 → 33 → 33 | 81 | 1,178 / 1,341 | 1,240 | 300 |

The one-pass starting models scored 1,443 / 2,025 frozen. Executing the same weights twice already changed this to 1,349 before training. H is the control for F and I. Every fresh panel uses different examples across rounds and the same examples across treatments. Other skills kept counts the intersection with the starting model's correct answers on the 20 frozen skills outside lookup. The per-skill transitions in the [round records](fixture-v1/attention.json) use the previous round as reference.

### Did the label tell the model which row to use?

- **Primary outcome.** D minus A changed the number of exact answers by −2, +6 and 0 for seeds 4201, 4202 and 4203. The mean change was +0.46 percentage points. The paired 95% interval across tables was −0.35 to +1.27 points. D and G had the same per-seed totals. This does not establish equivalence.
- **Attention.** Head 1's cross-entropy on the matching key fell from 5.366 nats for A to 4.240 for D. Mean attention mass on that key went from 1.63% to 3.45%. A separate [endpoint replay](fixture-v1/selectivity.json) divided that mass by the mass on all six keys for each query. The mean share went from 16.63% to 16.66%. G also gave 16.66%. An equal split gives 16.67%. The requested key ranked first in 16.78% of D queries, giving fractional credit for ties. Better attention to key positions did little to separate the requested key from distractors.
- **Value-only lead.** C minus A was +2, +7 and 0 answers. Its secondary interval was +0.35 to +1.85 percentage points. C still finished three answers below its parents. Muting its supervised head 2 left the pooled exact count at 42. This warrants a shuffled value-only control before attributing the difference to the label.
- **Changing the requested key.** For D, the first predicted character stayed constant on 116 of 144 table and seed pairs. The mean probability of the right initial was 6.393%. Asking for its key increased that probability by only 0.008 percentage points compared with asking for each of the five other keys on that table. Seed 4203 got 34 initials right and zero complete answers. It also completed zero before training.
- **Head interventions.** D scored 38, 36 and 41 after disabling heads 1, 2 and 7 separately, against 37 intact. Muting tests net dependence on that path. A near-zero net effect can hide compensating changes in individual answers.
- **Loops.** F minus I gave +4, −1 and 0. F minus H gave +4, 0 and 0. Both intervals include zero. These comparisons hold the number of passes fixed. No tested condition qualifies for promotion.

The paired intervals resample 48 tables with replacement 4,000 times, holding each table's six questions and three seed outcomes together. These intervals are conditional on the trained seeds. Secondary contrasts are exploratory and unadjusted for multiple testing. The post-training selectivity replay was motivated by the similar results for D and G. This short screen cannot identify a learning ceiling or establish what longer training would do.

### Next discriminating test

Score the six candidate spans against one another. Compare the existing position loss with a loss normalized over just the six rows. Keep a value-only shifted-label control, score the correct key against all five distractors, and measure whole answers again with no labels. In a separate comparison mix in practice from the other skills to test whether it reduces the loss of previously correct answers. Use new development tables for confirmation. Keep blind items sealed.

The pilot contributes partial evidence for [92–100](RESEARCH.md). It measures attention probabilities, head pairs, individual interventions, assignment and two-pass training. The value target is a **position**. Direct supervision of the value and output projections, joint ablation, LoRA composition, arithmetic roles and context-dependent routing remain open.


## Registered screen

The primary comparison is D minus A on complete answers after two short practice rounds. Report the three seed differences separately. Compare D against G for alignment specificity. For loops compare F against I and H. Report retained and lost frozen answers across the other 20 skills alongside lookup. A lower spatial loss on its own cannot demonstrate a better answer. A plausible improvement must transfer beyond the training template and survive the negative control. No equivalence margin or promotion decision.

Use the [three sealed round-512 parents](dense512/sources.json) with their own AdamW states. Set the model rate to 0.0001375. Use FP32 throughout on the same RTX 3070. Update all 30,482,944 parameters. Each short round has 24 updates of 24 examples. Each practice table is presented with six different requests, unique initials and a training-only instruction suffix. Prespecify two rounds to screen immediate transfer and forgetting. This horizon cannot establish a ceiling. All arms get identical training IDs, sequence masks, order and step boundaries.

| Arm | Passes | Treatment |
| --- | ---: | --- |
| A | 1 | Token loss only |
| B | 1 | Also supervise head 1 on the two matching key positions |
| C | 1 | Also supervise head 2 on the first source value position |
| D | 1 | Both, equal weight |
| E | 1 | Learn a shared distribution over 56 distinct ordered head pairs |
| F | 2 | Key on pass one and value on pass two |
| G | 1 | Both on a different row, using a fixed cyclic derangement per table |
| H | 2 | Token loss only |
| I | 2 | Both on the final pass |

Number blocks and heads from zero. Observe block 4, with eight query heads sharing two KV heads. Use the final assistant role token immediately before the first answer character. Attention targets are derived exclusively from earlier characters. Mean token cross-entropy plus 0.10 times mean active target cross-entropy is the training objective. The key distribution is uniform on two positions. E uses 56 initially zero logits with AdamW at 0.05 and no decay. Its weights affect only the auxiliary loss. Both passes in F, H and I are differentiated. H and I isolate changed execution depth and the placement of the auxiliary gradient. This screen assigns no operator, operand or intermediate labels.

For assessment use the unchanged model with no positional labels, corrections, routing parameters or tools in its forward pass. The observer reads existing activations. For the intervention, zero one head immediately before its output projection, on every pass, keeping the other heads active. Evaluate 48 development tables with all six queries, the original 675 frozen items and eight fresh checks for each of 21 skills per round. The two training rounds and the initial state each have their own fresh panel. Previous successes are tracked on the frozen panel. Keep raw item IDs, weights and checkpoints private. No blind files are opened.

On each development table measure whole-answer success including the delimiter, correct first-character probability and advantage relative to asking the other five keys. Measure entropy, target cross-entropy, target mass, pairwise cross-entropy and Jensen–Shannon divergence in nats at the first answer decision. For causal evidence compare exact scores after muting heads 1, 2 and 7 separately. Treat tables as clusters, preserving the six related questions and paired seeds. Report hardware timing as shared with desktop graphics.

## Cost and verification

The 27 continuations committed 54 rounds, 1,296 updates and 31,104 practice presentations. Each round processed 71,424 tokens and 4,032 supervised answer positions. The six queries from each training table stayed together. There were 192 distinct practice tables across both rounds, shared across conditions. The diagnostic tables, frozen items and fresh probes supplied no optimization targets.

| Execution | Median training tokens/s | Median decode tokens/s | Peak training allocation | Peak evaluation allocation |
| --- | ---: | ---: | ---: | ---: |
| One pass, 36 rounds | 32,067 | 144.9 | 2,813,790,720 B | 1,638,629,888 B |
| Two passes, 18 rounds | 16,865 | 66.5 | 4,468,228,096 B | 1,899,189,760 B |

PyTorch 2.7.1+cu118 on an RTX 3070 shared with desktop graphics. Training took 156.6 seconds in measured regions. Assessment took another 368.1 seconds including starting assessments, head ablations and decode probes. These timings exclude loading, checkpoints, waits and the additional verification replay. Decode uses one greedy stream, full-prefix recomputation and 32 timed steps after two warmups. Phase peaks are separate PyTorch allocations. The largest individual phase peak was 4,468,228,096 bytes.

Resource checks interrupted the first seed between rounds. A, D and C continued from committed round-one states. Verification checked both checkpoints of every run, the full optimizer step counts, selection and history digests and item transitions. A separate GPU replay reloaded the 27 final models and checked the table scores and target masses before computing row selectivity. No blind or private training artifacts are distributed.

## Reproduce

For a public CPU-only check, use the aggregate files in this checkout. Choose a new writable path for the graphic. The [offline explorer instructions](README.md) build from the existing CPU fixtures. Choose **Fast screens**, then **Attention heads**. Select the arm, seed, round, pass and matrix. Round 0 is the unmodified starting model under the selected execution depth. Relative shares were observed at round 2 only.

```sh
python -m unittest sss_tests.test_ascii_head_links
python -m tools.residual.head_chart docs/residual/fixture-v1 "$NEW_SVG"
```

A full replay requires authorized access to the sealed bank and three matching parent directories named dense-4201-512-v1, dense-4202-512-v1 and dense-4203-512-v1. The source and sidecar checks reject other parents. The [trainer](../../sss_integration/ascii_head_screen.py) at commit 39b1d3c68ff7dc7647dbd2041c136108091ef64c used the same practice and probe generator as this release. The [verifier](../../tools/residual/head_receipt.py) and [selectivity replay](../../tools/residual/head_selectivity.py) were added at 01bcfec. Use a fresh, private output directory and one allocated GPU. Reserve about 20 GiB for the states plus 44 GiB of free space. Set GPU to the device UUID and UNTIL to the allocation end as Unix seconds. Keep source directories read-only. Run under the normal resource and device ownership checks.

```sh
set -eu
umask 077
export CUDA_VISIBLE_DEVICES="$GPU" CUBLAS_WORKSPACE_CONFIG=:4096:8
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir "$OUTPUT"
revision=39b1d3c68ff7dc7647dbd2041c136108091ef64c
run_attention_screen() {
    python -m sss_integration.ascii_head_screen "$BANK" "$PARENTS" "$OUTPUT" \
        --seed "$1" --arms "$2" --until "$3" --reserved-until "$UNTIL" --revision "$revision"
}
run_attention_screen 4201 AD 1
run_attention_screen 4201 ADGBCHEIF 2
run_attention_screen 4202 DGACBFEIH 2
run_attention_screen 4203 GADBECHFI 2
python -m tools.residual.head_selectivity "$OUTPUT" "$NEW_SELECTIVITY" --reserved-until "$UNTIL"
CUDA_VISIBLE_DEVICES="" python -m tools.residual.head_receipt "$BANK" "$OUTPUT" "$NEW_REPORT"
```

After a clean stop, use the same configuration and remaining arms with the new allocation deadline. A confirmed checkpoint resumes only after verification. Preserve partial attempts separately. Timing fields vary with hardware and load. Compare the candidate digests and matched outcomes before interpreting numerical differences.

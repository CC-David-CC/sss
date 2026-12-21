# Does the answer move with the key?

The 512-token exercise has 14 data rows. Across the original practice bank, present answers appeared only in rows **2, 3, 8, 9, 11 and 12** (156, 174, 168, 162, 160 and 170 examples). There were 165 absent keys. Validation used rows 2, 3, 8, 9 and 12. Training longer on the same bank cannot directly expose a target in the other eight positions.

## Reconstructing the earlier score

[All 512 rounds by seed and split](fixture-v1/needle-split.csv) reconcile against the original per-skill counts. For rounds 481–512 pooled across seeds, fresh present answers scored 132/672 and missing keys scored 31/96. Frozen scores were 375/2,880 present and 141/480 absent. These are repeated presentations. The missing-key response explains some successes, but the models did retrieve complete values.

## Paired intervention at round 512

Use 16 new synthetic tables with two answer swaps each. Keep the query, answer, length, row contents and ordering of non-target rows fixed within each comparison. Move the target and its one-digit distractor together, with the target first. Score the entire answer including termination. Compare rows 1, 7 and 13 to adjacent rows 2, 8 and 12 respectively. The adjacent follow-up was chosen after seeing the initial failures. All seeds use the same tables. Treat each table as a cluster. This is exploratory CPU FP32 replay, separate from the historical GPU scores.

[Initial placements](fixture-v1/needle-original.jsonl) and [one-row shifts](fixture-v1/needle-adjacent.jsonl) include the mean probability of the correct first character.

| Seed | Unpracticed rows / 96 | Practiced rows / 96 | First character on unpracticed rows | First character on practiced rows |
|---|---:|---:|---:|---:|
| 4201 | 0 | 34 | 7 | 38 |
| 4202 | 0 | 6 | 3 | 14 |
| 4203 | 0 | 0 | 7 | 23 |

Exact answers moved from 0/288 to 40/288. Correct initials moved from 17/288 to 75/288. The third seed improved on initials alone. Moving a row also shifts its neighbors and distance to the query, so this does not isolate a single internal mechanism. Only three unpracticed positions were tested.

## Next training comparison

Use the [opt-in practice transformation](../../sss/suites/ascii_school/needle_practice.py) on a separate fork, advancing the placement index per present pair and using the same index for both answer swaps. Retain lesson IDs separately, exclude any transformed overlaps, preserve missing examples and keep the original evaluation bank intact. Compare held-out retrieval across all 14 positions per update second against the unchanged schedule. Check regressions on all other skills. The generator is tested. Its effect on learning is unknown.

Reproduce on private, sealed archives with a fresh output path.

```sh
python -BS -m tools.residual.needle_split "$BANK" "$ARCHIVES" new.csv
python -B -m tools.residual.needle_move "$ARCHIVES" original
python -B -m tools.residual.needle_move "$ARCHIVES" adjacent
```

## Present keys and missing keys through round 576

The [expanded replay](dense576/needle.csv) reproduces the original round-512 export byte for byte when run with the earlier archive. Over all 576 rounds, seed 4203 retrieved zero of 4,032 present fresh values and zero of 17,280 present frozen values. It correctly reported 156 fresh and 685 frozen absences. Frozen observations repeatedly test the same items. These are counts of attempts.

| Fresh target present | Rounds 449–512 | Rounds 513–576 |
|---|---:|---:|
| 4201 | 178 / 448 | 202 / 448 |
| 4202 | 71 / 448 | 54 / 448 |
| 4203 | 0 / 448 | 0 / 448 |
| All seeds | 249 / 1,344 | 256 / 1,344 |

Meanwhile, absent-key hits fell from 70 to 55 per 192 attempts across seeds. The aggregate needle score fell even though the present-key total increased. Treat retrieval and absence detection as separate diagnostics alongside the unchanged exact-answer score.

Run `python -BS -m tools.residual.needle_split BANK ARCHIVES NEW.csv --end 576 --report docs/residual/dense576`. The optional end and report arguments select verified later checkpoints without modifying the historical evaluator.

## Does changing one key digit change the prediction?

At round 640, replay the early-position cases from 32 new deterministic tables. Exclude two with identical target and distractor initials before inference. Each remaining table has two adjacent keys differing by one digit. Ask for each key on the original table and again after swapping their values. The SSS oracle checks all targets. Each seed gets 120 prompts on 30 shared tables, with 60 paired comparisons per intervention. These are clustered observations.

| Seed | Correct initial /120 | Correct first four /120 | Exact /120 | First prediction changed with key /60 | Both initials correct with key switch /60 | First prediction changed with swap /60 |
|---|---:|---:|---:|---:|---:|---:|
| 4201 | 63 | 59 | 50 | 57 | 16 | 41 |
| 4202 | 20 | 17 | 10 | 0 | 0 | 22 |
| 4203 | 18 | 3 | 0 | 1 | 0 | 32 |

Seed 4203 predicted the distractor initial as often as the correct initial (18 each). No prediction matched the first eight bytes. Seed 4202 sometimes copied the right value despite an unchanged first prediction across every key switch. Only seed 4201 ever got both initials correct when the requested key changed. This suggests testing matched query changes in practice as a separate intervention from position coverage. First-byte decisions alone cannot establish whether the key changes later probabilities.

[Aggregate replay](dense640/query.jsonl) · [Probe code](../../tools/residual/needle_query.py). Run `python -B -m tools.residual.needle_query ARCHIVES 640` on CPU. Verify decoded weight identity and check first-position logits against prefix-only execution. Use the true preceding bytes to measure consecutive correct predictions until the first mistake. Exact answers include termination. No training, blind items or historical score changes.

## Practice contrast for requested-key sensitivity

Use `needle_practice.query_pair(left, right, keep, excluded)` on matched training pairs only. Choose the table to repeat by index 0 or 1. Change the requested key on the other lesson to retrieve its original label. Compare against the original value swap with identical label order and masks. This also changes which row supplies the value and repeats a table, so it cannot isolate attention alone. Reject missing targets, ambiguous rows and excluded IDs. Run `python -B -m unittest sss_tests.test_needle_practice` before generating a separate fork.

Both anchor choices passed the practice bank check across 495 pairs with 24,195 unique training IDs and zero frozen validation overlaps in each bank. No blind examples were used. This establishes fixture validity only. Existing training remains unchanged.

## Paired late-training screen

Use a sealed round 768 dense parent per seed. Start with 4203 as a diagnostic, then 4201 and 4202. Both arms inherit model and optimizer and use the same uniform selection from the parent cursors. Hold the rate and schedule unchanged. In the control, keep the original two value-swapped examples. In the query arm, choose one of those tables deterministically per pair and ask two different questions about it. The response tokens, lengths and masks are identical at corresponding positions. No absent example changes. Exclude the union of prompts across arms from fresh evaluation. The shared change to uniform selection means neither arm estimates the effect of continuing adaptive selection.

Use rounds 769–784 as a screening window. Compare mean whole fresh needle answers out of eight, split into present and absent, then fresh answers on the remaining 20 skills and frozen transitions. Inspect query sensitivity separately. Verify exposure counts, order after reversing the mapping, token counts, source digests and matching fresh panels before comparing. Three seeds are exploratory. Do not promote from this screen.

After verifying the source manifest against [the recorded pins](dense768/sources.json), use a new private destination per seed and mode. Use needle-control and needle-query as MODE. The first one-round invocation tests restart.

```sh
python -B -m sss_integration.ascii_fork "$SOURCE" "$SOURCE/slot0.pt" "$NEW" "$MODE"
python -B -m sss_integration.ascii_research "$BANK" "$NEW" --seed "$SEED" --table-practice "$MODE" --until 769
python -B -m sss_integration.ascii_research "$BANK" "$NEW" --seed "$SEED" --table-practice "$MODE" --until 784
```

The first cross-device restart was rejected before training. PyTorch 2.7.1 with CUDA 11.8 reconstructed a different initialization fingerprint from PyTorch 2.14.0 with CUDA 13.2 despite equal bank, tree, seed and shape. Preserve the continuation check and use the original training environment for this comparison.

For the paired screen use `python -B -m tools.residual.needle_match BANK OUTPUT SEED END`. The private layout uses `parents/SEED/slot0.pt` beside `output/SEED-control` and `output/SEED-query`. END is 768 for preflight, 769 after the first save or 784 after restart. The verifier reconstructs 16 rounds of source order, validates label tokens and masks and checks the committed prefix against the reconstructed treatment selections and fresh panels. At preflight seed 4203 had 672 scheduled replacements over 32,768 presentations. This checks exposure only.

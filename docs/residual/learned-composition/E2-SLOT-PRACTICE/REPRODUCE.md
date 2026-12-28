# Reproducing the instruction position comparison

Start with an isolated SSS checkout at the revision containing this note. The [reader register](../parents.json), [controller identities](../controller.json), [pairing](../slot-pairs.json) and [program bank](../banks.json) pin the comparison. The experiment used SSS's packet reader and its existing evaluator. Only the 24,648-parameter controller was trained here. Frozen reader checkpoints, optimizer state, bank contents, per-request traces and grants remain private.

## Reproduce the source identity

Use the instructions in [Reproduce the composition studies](../REPRODUCE.md) to make **two separate** private directories with the controller overlay `a56473069a987742bfb22da21606c322e008d2ec` over `dc16b6e32a0336a91c8027a3880f966f7d9a8c81`. Leave one as the control. Keep `tree` set to the second directory. From the analysis checkout, apply this exact file list to that second tree. It includes the test and size-study files present in the recorded Python map, even when the controller never imported them. Copying every module from a later checkout changes the run identity.

```bash
set -euo pipefail
umask 077
addition=67c5cba463f992bbe77ef5bdfb066cf4ec62433f
list="$PWD/docs/residual/learned-composition/E2-SLOT-PRACTICE/slot-delta-sha256.txt"
test "$(sha256sum "$list" | cut -d ' ' -f1)" = 6496ae693f637daeee1165e080e56c5733d5f1c17249affc1c3a97e824f0af17
mapfile -t changed < <(awk '{print $2}' "$list")
test "${#changed[@]}" = 17
git archive "$addition" -- "${changed[@]}" | tar -xf - -C "${tree:?}"
(cd "$tree" && sha256sum --quiet -c "$list")
```

The control contains 671 Python files under `sss` and `sss_integration`. The treatment contains 683. The list changes five files and adds twelve. Rebuilding the canonical map from the Git archives reproduced both hashes in [slot-pairs.json](../slot-pairs.json). The five extra E6 files let the map reproduce. No size-comparison training contributed to the position result.

## Training on verified inputs

The frozen field-only readers are seeds 7612–7614 at step 49,152 after 12,288 value and 36,864 field updates. Use the historical replay and census instructions in the linked guide. Verify each parent and all census checks before its controller. Use CPU PyTorch 2.7.1+cu118, deterministic operations, one CPU thread and hidden CUDA. Preserve the controller's 180,000 seed offset. The two runs share the starting fingerprint, training stream, reader census, evaluation items, clipping at norm 1 and constant-rate AdamW (0.001, 0.9 and 0.999, epsilon 1e-8, decay 0.01). The [original objective](../PLAN.md) and [position term](../E2-SLOT-LEARNING.md) specify the only learning difference.

Inspect each tree with its own private output root. For the control omit `--slot-loss` in both commands. For the treatment use the flag at every step. Confirm the printed source digest and registered run ID before assigning an independent allocation. Use the actual host grant for one reading at a time in order, at 0, 3,072, 6,144, 9,216 and 12,288. The second command below is one such reading. Use a new verified grant for each horizon and preserve the same root for successive readings of the same arm.

```bash
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B -m sss_integration.learned.train "$SEED" binary "$REPLAY_ROOT" "$POLICIES" --slot-loss --inspect
python -B -m sss_integration.learned.train "$SEED" binary "$REPLAY_ROOT" "$POLICIES" \
  --slot-loss --grant "$GRANT" --through "$STEP"
```

Each arm has 98,304 requests, eight per update. Practice includes AA, AB and BB only. The control uses its original verified history. A position target contributes a loss on calls the training policy actually reaches. Evaluation receives no position target.

## Regrade the paired receipts

Use the analysis checkout. Supply verified complete folders of the **same** seed in control, treatment order. Use a fresh destination file. The reducer loads the pinned records, regenerates six views, checks command and selection counts, validates the supervision schedule and intersects group identities. The initial decisions must match. Scores alone cannot reconstruct the comparison.

```bash
python -BS -m unittest sss_tests.test_learned_slot_report
python -BS -m tools.residual.learned.slot_learning "$ACTION_ONLY" "$POSITIONS" "$OUTPUT"
sha256sum "$OUTPUT"
```

The [published hashes](README.md) identify aggregate files from the original runs. Regrading those exact source receipts uses their stored timings. Training again changes timings and checkpoint bytes. Compare group IDs and outcomes separately. Per-table bootstrap samples keep one table's edits and keys together. The two independent reader panels use the same learned policy at a given save. A verified offline census still requires separate confirmation through real reader calls.

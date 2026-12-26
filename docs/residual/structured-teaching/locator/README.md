# Can the model use the fact it identified?

**The taught packet learner located the supporting fact on all 384 validation inputs in each practice schedule. Its ordinary read ranked that fact first on 1 of 48 originals. Forcing the identified row into the neural read recovered zero complete groups.** Even forcing the oracle row failed. The evidence supports learned location in the auxiliary head. Reliable use in the answer remains unresolved.

[Calibration](../calibration/README.md) · [Common design and learned controls](../README.md) · [Generator and oracle](../../../../sss/suites/ascii_school/structured_teaching.py) · [Replay](../../../../sss_integration/structured_locator.py) · [Intervention tests](../../../../sss_integration/test_structured_locator.py) · [Measurements](replay.jsonl) · [Audit](../../../../tools/residual/audit_structured_locator.py) · [Regression](../../../../sss_tests/test_structured_locator.py)

## What this test can distinguish

We specified this diagnostic after seeing the low auxiliary practice loss in calibration and before scoring the new probes. Seed 7310, 24 records, 48 validation families, eight inputs per family. Repeat and new share the first 96 updates. All 32 model digests at updates 0, 96, 384 and 768 matched calibration. Replay also checked practice losses, input identities, native answers and edits against the original records. Each probe checked weight identity on exit. No protected test, tuning, new checkpoint selection or change to the earlier tests.

* **Locate** the matching source and relation. Read the auxiliary support argmax at payload states and separately rank rows by native prompt attention. Sequence weights sum over four slots per row and may also attend outside the table. Packet keys come from the relation slot and values from the payload slot. The ordinary forward pass never reads the auxiliary score as its route.
* **Extract** the indicated row's payload directly and append stop in software. This diagnoses location only. Two incoming facts can carry the same payload, so a correct extraction can conceal a wrong row.
* **Use** the selected fact in the neural model. First run free generation. At update 768 take a row from the last unmodified stage, then replace the answer prompt's read in every block with that row's learned payload value. Generate the first token and feed it back to predict stop. All six patches use identical wiring. Permute rolls predicted indices by one family within each variant. Shift advances the predicted index modulo 24. Wrong advances the true index modulo 24, guaranteeing a different row. Only the explicit wrong and oracle diagnostics need the true index.

## Endpoint results

Counts out of 48 originals. Trace and native count correct row indices. Direct uses the trace index. Free counts ordinary whole answers. The last six columns count neural whole answers after forcing one row. **Every neural column, including all oracle patches, passed 0/48 strict groups in every run.** A strict group requires the original, all three meaningful edits and all four answer-preserving edits correct through stop.

| Learner | Practice | Trace | Native | Direct | Free | Force trace | Force native | Permute | Shift | Wrong | Oracle |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Sequence off | repeat |3|2|3|3|4|4|3|4|3|3|
| Sequence off | new |2|2|3|4|0|0|0|0|0|0|
| Packet off | repeat |2|1|3|4|4|2|5|4|2|4|
| Packet off | new |0|1|2|4|2|1|0|0|1|0|
| Sequence on | repeat |1|1|1|4|3|1|3|2|1|4|
| Sequence on | new |0|3|0|4|1|2|1|4|2|1|
| Packet on | repeat |48|1|48|0|0|0|3|0|0|0|
| Packet on | new |48|1|48|4|5|2|3|4|4|5|

For both taught packet runs the final trace located 0, 16, 48 and 48 originals across checkpoints. At 768 all four two-block stages identified 48/48. Native top counts by stage were 1, 2, 4, 1 on repeat and 0, 0, 1, 1 on new. Complete binary source-match vectors passed on 34 and 39 originals respectively, relation vectors on 48 each. A correct support argmax need not imply perfect classification of every other row.

The taught packet trace exceeded native location by 47 families (paired 95% bootstrap interval 45 to 48) and permuted location by 48 (48 to 48) on each schedule, clearing the five percentage point threshold. Direct trace extraction passed 48 groups each, all other cells zero. Intervals use 2,000 paired family resamples with seed 7310. They describe one validation panel conditional on training, with no estimate of seed variation.

Forcing the learned row matched the oracle patch exactly in the taught packet cells. On repeat it rescued no originals. On new it rescued two and lost one. Of 144 meaningful pairs, 24 and 62 flipped respectively, but only 0 and 1 pairs had both answers correct. Of 192 nuisance pairs, 25 and 46 flipped and only 0 and 15 were both correct. The five-point strict rescue criterion against free, permuted and wrong reads failed in every cell.

The solver and direct oracle passed all groups, and wrong selected zero true rows. Both learned single-record controls passed 48 groups in the original study. Constant, blind, changing-but-wrong and evidence-permuted controls passed zero groups on the full calibration. The patch changes the computation in every layer. It may disrupt decoding even with perfect location. These results leave poor value representations, underfitting and a readout untrained for the intervention open. They cannot establish a loss of previously learned dependence, architectural superiority or transfer. Replication needs fresh families, paired seeds and a positive neural use control.

## Reproduction

Use the [smoke environment](../README.md), Python 3.12 and torch 2.14.0+cu132. Calibration used `98bc797`, replay `cea8c8c`, public calibration identities `6d779b6`. Use separate empty private directories for CAL and REPLAY. OUT must exist. The checked-in aggregate omits individual masks and examples.

```sh
export CUBLAS_WORKSPACE_CONFIG=:4096:8 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 CUDA_CACHE_DISABLE=1
python -Bu -m sss_integration.structured_calibration "$CAL" --device cuda
python -Bu -m sss_integration.structured_locator "$CAL" "$REPLAY" --device cuda
python -BS -m tools.residual.audit_structured_locator --source "$REPLAY" "$CAL" --out "$OUT/replay.jsonl"
python -BS -m tools.residual.audit_structured_locator
python -B -m unittest sss_integration.test_structured_locator sss_tests.test_structured_locator
```

# A second pass with the reader's own decision

**Reusing an inferred row rescued whole answers in two grounded packet checkpoints.** The 7513 answer-only reader recovered all 48 additional-symbol validation groups. The 7512 taught reader recovered 24 with its final attention choice and all 48 with its auxiliary locator. Both answers include the generated stop. The reversed choices got zero. The corresponding controls without copy exposure also got zero, despite identifying all requested rows by final top attention. This is a frozen intervention on existing validation groups. It gives no estimate of a teaching effect across seeds.

[Protocol](../READBACK.md) · [Frozen checkpoints](GROUNDING.md) · [Generator and solver](../../../../sss/suites/ascii_school/reader_ports.py) · [Intervention](../../../../sss_integration/reader_readback.py) · [Measurements](readback1.jsonl) · [Audit](../../../../tools/residual/reader_readback.py) · [Tests](../../../../sss_tests/test_reader_readback.py)

## Where it worked

An ordinary pass chooses the row without a label, using either final mean attention by row or the helper logit. A second pass applies the same choice to the learned payload vectors at every layer's answer prompt. Hard selects the larger weight, soft uses both normalized weights. Each score requires all seven views. Direct counts a separate software operation that extracts the selected symbol and supplies stop. All rows below use the **48 additional-symbol validation groups**, distinct from confirmation.

| Reader | Copy exposure | Free | Hard | Soft | Helper | Forced true | Direct attention / helper |
|---|---|---:|---:|---:|---:|---:|---:|
|7511 sequence taught|Yes|0|0|0|0|0|0 / 48|
|7511 sequence taught|No|0|0|0|0|0|0 / 28|
|7512 packet taught|Yes|0|24|24|48|48|24 / 48|
|7512 packet taught|No|0|0|0|0|0|48 / 48|
|7513 packet answer only|Yes|0|48|48|0|48|48 / 0|
|7513 packet answer only|No|0|0|0|0|0|48 / 0|

Both reversed decisions, equal weighting, constant first row and forced wrong gave zero strict here. There were no ties on these views. With hard selection the grounded 7513 reader switched all 48 answers correctly. An irrelevant payload change and row reordering each preserved all 48. The 7512 reader solved 40 switched pairs, flipped eight answers under each nuisance change and solved 40 pairs on each. Both hard and soft reached the same group counts. A discrete decision alone cannot explain these gains. A frozen choice reused throughout changes how the model reads at earlier layers too.

## Regressions and computation

Base validation has **192 groups**. The hard columns show what happened to the same groups when switching from ordinary to two-pass generation. Seconds are for the 336 additional-symbol inputs. Extra time includes decision construction and decoding with fixed hard choices. Total wall time covers model loading, integrity checks and all interventions on both alphabets, excluding process launch and final output.

| Reader | Exposure | Base free | Hard kept / gained / lost | Soft | Helper | Free + extra s | Total s |
|---|---|---:|---:|---:|---:|---:|---:|
|7511 sequence taught|Yes|68|68 / 124 / 0|192|192|3.67 + 3.58|182.1|
|7511 sequence taught|No|120|0 / 2 / 120|0|108|3.65 + 3.59|176.3|
|7512 packet taught|Yes|192|160 / 0 / 32|192|192|3.66 + 3.80|186.6|
|7512 packet taught|No|192|108 / 0 / 84|192|192|3.61 + 3.79|184.0|
|7513 packet answer only|Yes|192|192 / 0 / 0|192|0|3.70 + 3.82|184.0|
|7513 packet answer only|No|192|192 / 0 / 0|192|2|3.66 + 3.82|183.2|

The 7511 control lost every previously correct base group. Reversal even beat hard selection there, 9 versus 2. An equal mixture solved all 192 base groups on the 7512 control. The base failures and these strong alternative reads limit interpretation. Free, oracle and wrong original, strict and stop counts matched the GPU totals on both panels for all six readers. This does not establish bitwise agreement on individual predictions. The protocol requires complete seeds, copy and negative controls and fresh replication. Eighteen checkpoints remain pending. No method advances on this block alone.

## Reproduction

Use `3dab40b` for the CPU evaluation, deterministic FP32, PyTorch 2.7.1+cu118, batch 64 and two physical cores per process. Use each seed, cell, curriculum and checkpoint SHA256 in [the training aggregate](ground1.jsonl). Call the first command after export once per file with a common empty output directory. Use this report revision for reduction.

```sh
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
python -Bu -m sss_integration.reader_readback "$ROOT/$seed/$cell-$mode" "$OUT/$seed-$cell-$mode.json" "$seed" "$cell" "$mode" "$SHA256"
D=docs/residual/reader-transfer/paired
python -BS -m tools.residual.reader_readback "$OUT/readback1.jsonl" "$D/ground1.jsonl" --block 1 --source "$OUT"
python -BS -m tools.residual.reader_readback "$D/readback1.jsonl" "$D/ground1.jsonl" --block 1
python -BS -m unittest sss_tests.test_reader_readback sss_tests.test_reader_grounding
python -B -m unittest sss_integration.test_reader_readback sss_integration.test_reader_ports
```

## Second rotation

[Same-kind validation scores](readback2.jsonl) · [Model and control identities](ground2.jsonl) · [Mixed competition](MIXED.md#second-rotation)

For the grounded 7511 packet reader, reusing its top row solved all
48 additional-symbol groups but lost 94 of 192 familiar groups. Its
helper solved all groups in both sets. On 7512, reversing the top
choice beat the choice itself on additional symbols and the unexposed
reader's familiar symbols. The unassisted answers, oracle and wrong
aggregate checks matched GPU scores on both panels throughout.

| Reader | Exposure | Base free | Hard kept / gained / lost | Extra hard / soft | Extra helper / oracle | Total s |
|---|---|---:|---:|---:|---:|---:|
|7511 packet taught|Yes|192|98 / 0 / 94|48 / 48|48 / 48|185.01|
|7511 packet taught|No|192|120 / 0 / 72|0 / 0|0 / 0|194.64|
|7512 sequence taught|Yes|64|18 / 55 / 46|0 / 0|29 / 29|172.59|
|7512 sequence taught|No|192|0 / 0 / 192|0 / 0|0 / 0|182.51|
|7513 sequence answer only|Yes|108|0 / 0 / 108|0 / 0|0 / 6|180.84|
|7513 sequence answer only|No|180|36 / 6 / 144|0 / 0|0 / 0|191.93|

All six scored zero strict on the 48 additional validation groups
without intervention. Under hard selection the grounded readers
got both switches right in 48, eight and zero pairs. Reversal solved
four additional groups on grounded 7512 and 180 familiar groups in
its control. Wrong forced reads and constant first scored zero throughout.
Repeat the commands above on the [second rotation](GROUNDING.md#second-rotation)
with `--block 2`, `readback2.jsonl` and `ground2.jsonl`.

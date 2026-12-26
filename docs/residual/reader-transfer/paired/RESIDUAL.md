# When does an edited answer travel with the prompt?

**No reader passed the preterminal exchange test.** On the one reader that solved all 48 validation families, changing only the answer prompt after block six carried the correct changed first symbol in both directions for 12–14 families. After blocks two and four it did so for none. Earlier helper success therefore does not establish that the prompt alone can supply a changed answer to the remaining blocks.

[Protocol](../RESIDUAL.md) · [Intervention](../../../../sss_integration/reader_residual.py) · [Generator and edits](../../../../sss/suites/ascii_school/structured_teaching.py) · [Block 1](residual1.jsonl) · [Block 2](residual2.jsonl) · [Block 3](residual3.jsonl) · [Audit](../../../../tools/residual/reader_residual.py) · [Checks](../../../../sss_tests/test_reader_residual.py)

## What moved

For each original and edit, exchange their final prompt states at the indicated depth. Keep the rest of each prefix unchanged. Run subsequent blocks on the resulting hybrids. Count a transfer only if **both** hybrids select their donor's target. Count retention only if both select their own prefix's target. A pair can fail both tests. Interventions score the **first symbol only**. No target or row ID is supplied to the model.

The 7311 taught packet reader on repeated practice scored 48/48 on each unmodified pair. Each table entry gives transfer / retention out of 48. Intervals are paired 95% bootstrap intervals in families for the change in transfers from block two to six, with 2,000 draws and seed 7611.

| Edit | Block 2 | Block 4 | Block 6 | Block 8 | Change |
|---|---:|---:|---:|---:|---:|
|Key|0 / 48|0 / 46|14 / 5|48 / 0|+14 [8, 21]|
|Relation|0 / 48|0 / 46|12 / 2|48 / 0|+12 [6, 18]|
|Needed fact|0 / 48|0 / 45|13 / 5|48 / 0|+13 [7, 19]|

For each of row order, ID renaming, irrelevant change and alternative valid path the answer stayed correct in both directions for 48/48 at all four cuts. At block eight the prompt goes directly to readout. Matching the donor there is a wiring check. The block-six gains clear the five-point follow-up criterion for the [credit experiment](../CREDIT.md). They fall short of the required 44/48 on every edit. The hybrid can also disrupt representations that normally work together. This experiment cannot show a necessary circuit or locate all evidence in one state.

## Failure controls

The first two score columns are ordinary free answers through stop on the 48 originals and the 48 complete groups. They matched the earlier GPU counts on all nine checkpoints, as did stop and diversity counts. This is an aggregate check. The next two columns are the largest bidirectional correct counts across the three relevant edits before intervention and after a prompt swap at any of blocks 2, 4 or 6. The files include all directions, margins, flips, distinct symbols and counts conditional on both unpatched answers being correct.

| Seed and training | Free | Strict | Best base | Best swap | Probe / total CPU wall s |
|---|---:|---:|---:|---:|---:|
|7311 packet taught repeat|48|48|48|14|108.6 / 112.8|
|7312 sequence taught new|4|0|0|0|130.8 / 135.1|
|7313 packet taught new|4|0|0|0|110.9 / 115.3|
|7311 sequence taught new|4|0|0|0|124.7 / 129.0|
|7312 packet taught new|4|0|0|0|110.0 / 114.5|
|7313 sequence taught repeat|3|0|0|0|118.8 / 123.2|
|7311 packet taught new|4|0|0|0|109.9 / 114.4|
|7312 sequence taught repeat|3|0|1|1|129.1 / 133.5|
|7313 packet answer only repeat|5|0|1|1|129.8 / 134.1|

All five new-stream runs got just four invariant pairs right per nuisance edit at every cut. A model that repeats one symbol can preserve that answer across edits. The near-zero unpatched counts make the other eight readers uninformative about where a working computation would transfer. These are repeated validation measurements with incomplete seed and curriculum coverage. No independent architectural effect is established.

## Reproduction

Use revision `8871ca9` for the intervention, PyTorch 2.7.1+cu118 on CPU in FP32, batch eight, and the [12,288-step training receipts](../../structured-teaching/delayed/README.md) for each seed, cell, mode and endpoint SHA256. Run the first command after export once per endpoint with an empty output directory shared across the nine calls. Use the report revision for reduction and checks. The replay checks require identical first symbols and logit tolerances of 1e-4 absolute and 1e-5 relative. Total includes loading and identity checks, excluding launch and external archival.

```sh
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=2 CUDA_VISIBLE_DEVICES=""
python -Bu -m sss_integration.reader_residual "$ROOT/$seed/$cell-$mode-main" "$OUT/$seed-$cell-$mode.json" "$seed" "$cell" "$mode" "$SHA256"
for block in 1 2 3
do
  python -BS -m tools.residual.reader_residual "$OUT/residual$block.jsonl" --block "$block" --source "$OUT"
  python -BS -m tools.residual.reader_residual "docs/residual/reader-transfer/paired/residual$block.jsonl" --block "$block"
done
python -BS -m unittest sss_tests.test_reader_residual
python -B -m unittest sss_integration.test_reader_residual
```

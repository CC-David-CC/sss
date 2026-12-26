# Does a familiar competitor displace a copy-only symbol?

Separate version 3 development branch, fixed after [six second-pass
results](paired/READBACK.md). The grounded 7513 reader solved all 48
additional-symbol validation groups after reusing its own row choice.
The 7512 taught packet reader solved half and lost base groups under
hard selection. All previous two-record assessments paired symbols of
the same kind. Test whether a reusable decision still works when the
candidate answers differ in training frequency. This does not change
the training, evaluation panels or eligibility rules of version 2.

## New families

Reuse the frozen 2,304-update readers, beginning with all six available
endpoints. Validate one base symbol against one copy-only symbol.
For base index i from 0 to 11, use the development symbol at 12 + (i
modulo three) within the extra triad. Cross orientation, queried side,
row order and ID assignment. There are 12 unordered pairs, 192 groups,
96 original questions of each demand type. Each base occurs equally
often. Each of three copy symbols occurs four times as often as each
base. Measure the two demands separately. Switch the instruction, swap
payloads, or replace the requested value by a distinct one of the
same kind. Independently replace only the irrelevant payload, exchange
the row order, or rename IDs. Replace a base with its cyclic successor
by three positions and an extra by one within its triad. Preserve length,
degree, marginal frequencies and one candidate of each kind. Verify
all edits against an independent parser. Some views recur across groups.

Use only development symbols, with no mixed practice. The other triad
is reserved. Require disjoint mixed inputs against both practice and
the original panels. Check constant, side, first-side, reversed, always
base, always extra and changing-wrong controls. The solver must pass
all groups. Every negative must fail every group. Reporting perfect
accuracy on one demand alone can hide a complete content shortcut.

## Fixed execution and limits

Use the same [two-pass interventions](READBACK.md), including the
unassisted model and each matched reverse. Add a count of base, extra,
other predictions and the true versus other-candidate margin on original
questions by requested kind. Scores through stop, direct software
extraction and first-token preferences are separate. The model sees
the unmodified two-row input, with no selector or target in free or
self-selected generation. Pin model and checkpoint before and after.
Use deterministic CPU FP32, batch 64, 10 minutes and 3 MB per reader.
Repeat the first run unchanged if interrupted and preserve partial work.

Primary contrast is hard self-selection minus free strict groups,
paired within endpoint. Report the changes on each seed and the
[version 2](PORTS.md) crossed sensitivity after the complete matrix.
Require at least 95% strict, a five-point gain over free, at least 95%
whole answers for each demand, both original copy positives, and at
most 5% strict for reverse, constant row and wrong. Include equal
mixtures, soft reads and helper alternatives. Report regressions and
never choose the better read separately per item. A repeatable benefit
requires all seeds and a fresh locked test on new weights and untouched
content. This diagnostic neither licenses a substitution stage nor
supplies a new confirmation result.

## Replay

[Generator](../../../sss/suites/ascii_school/reader_mixed.py) · [Panels and oracle tests](../../../sss_tests/test_reader_mixed.py) · [CPU assessment](../../../sss_integration/reader_mixed.py) · [Demand scoring tests](../../../sss_integration/test_reader_mixed.py)

Use the [grounding endpoints](paired/GROUNDING.md) and their seed, cell,
curriculum and checkpoint SHA256. Use the same [second-pass CPU
environment](paired/READBACK.md). Replay originals separately to measure
margins and check the original whole-answer count against all seven
views. Predictions called base or extra include any symbol in the
corresponding alphabet, even an incorrect symbol.

```sh
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
python -BS -m unittest sss_tests.test_reader_mixed
python -B -m unittest sss_integration.test_reader_mixed sss_integration.test_reader_readback
python -Bu -m sss_integration.reader_mixed "$ROOT/$seed/$cell-$mode" "$OUT/$seed-$cell-$mode.json" "$seed" "$cell" "$mode" "$SHA256"
```

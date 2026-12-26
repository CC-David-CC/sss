# Which reads need the decision?

Independent validation diagnostic, specified after the three grounded
[mixed-competition](MIXED.md) endpoints. On the untaught 7513 packet
reader, a second pass that forced its own final hard decision at every
layer solved all 192 mixed groups. Reusing its normalized weights
solved 74. The taught 7512 packet reader got 170 versus 166 and its
helper solved all 192. The 7511 sequence reader failed even with the
true row forced. All are single-seed observations. Answers to mixed
requests often favored the base alphabet regardless of instruction.

## Hypotheses and interventions

Does a learned final choice have to be available at every block? The
first pass remains ordinary. Select by its final mean attention, with
no labels. At the second pass, use the learned hard decision in only
the first four or only the last four blocks. Keep the standard learned
operation at the remaining blocks. Repeat each with the opposite
decision. Compare to an unaltered second pass, forcing the decision
at all eight, forcing its opposite at all eight, and forcing the
normalized mixture at all eight. Keep learned values, block parameters,
tokens and order frozen. Repeat the same prompt intervention in the
forward that predicts stop. No token from the first output enters
the second pass. No labels enter either pass.

To distinguish an early requirement from destruction by a later read,
also run conflicting schedules. Apply the self-selected row then the
opposite, and the opposite then self-selected, switching after block
four. Include a constant first-row choice and true and wrong forced
controls. A changed second-pass answer on its own is inconclusive.
An interference effect requires a loss relative to the matched
half-patch and a greater loss when the same wrong choice replaces
a helpful read. Count malformed generation as failure.

## Gate and measurement

On all six first-rotation readers use the 192 original mixed groups and
their six interventions, at the same two forward calls per generation.
Verify checkpoint and model identity before and after. Require exact
replay of free, hard, soft, reversed, first-row and both forced
aggregate outcomes against version 3 before interpreting layer
differences. Preserve numerical mismatches and failed controls.
Report whole groups correct in both conditions, gained and lost,
per-demand originals, switched and invariant pairs, timing and the
first wrong versus last wrong contrast. The primary comparison is
late-only minus early-only self-selection. Preserve reverse effects,
including plausible gains from wrong guidance. A half is a candidate
for simplification only if it loses at most 5 percentage points of
all-layer success, obtains 95% strict and beats its matched reverse
by at least five points, with 95% oracle success, no more than 5%
strict under wrong and first-row controls, and passing software checks.
Show 2,000 paired bootstrap draws over the 12 unordered pairs with
seed 7511. The 95% interval is descriptive, conditional on the
reader. This compares sufficiency in a full second pass. It saves no
transformer layers and it cannot establish an isolated mechanism,
necessity in ordinary execution, or a transferable architecture result.
A replicated benefit requires independent seeds, untouched content
and a separate lock. Budget 12 CPU minutes per reader, two physical
cores, deterministic FP32, batches of 64 and under 3 MB per output.

[Forward interventions](../../../sss_integration/reader_layers.py) · [Hook and interval checks](../../../sss_integration/test_reader_layers.py)

Use the [mixed study environment](MIXED.md), original endpoint, corresponding
single-reader mixed result and its SHA256. In the conflict conditions
`native_first` means the reader's own choice in the first half and
its reverse in the second. `native_last` reverses this order. Neither
name presupposes correctness.

```sh
python -B -m unittest sss_integration.test_reader_layers
python -Bu -m sss_integration.reader_layers "$ROOT/$seed/$cell-$mode" "$MIXED/$seed-$cell-$mode.json" "$MIXED_SHA" "$OUT/$seed-$cell-$mode.json"
```

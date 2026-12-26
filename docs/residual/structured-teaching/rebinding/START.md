# Does varying layout help when training starts from scratch?

The answer-only 7310 order fork retained 48 of 48 development groups
after changing layout. The taught fork solved 48 at each of its
first six readings when this follow-up was registered. The result
may depend on prolonged memorization, the initial weights, practice
hints or the packet architecture. Test layout from the first example.
Preserve the [existing delayed comparison](../delayed/PROTOCOL.md)
and the [post-fit forks](PROTOCOL.md) including all failures.

## From the same initial weights

Take three independent initialization and order seeds 7683, 7684
and 7685. Keep the original 768 practice examples, 24 rows, 48
development families, input conventions, stop token, 30,451,712
parameters, FP32, batch eight, eight blocks, AdamW, clipping, stage
measurements and token objectives from [structured teaching](../README.md).
Train the full two by two by two crossing separately on each seed.

* Conventional sequence or packet attention.
* Answer plus stop only or the same objective with intermediate
  supervision at weight 0.25 throughout practice.
* Original fixed layout or the [order](PROTOCOL.md) permutation,
  starting with epoch zero. No value change. Use the same streams
  across seeds so that changing the order of practice examples
  leaves each example's layout in that epoch fixed. Keep answers,
  inputs and auxiliary targets paired across architectures.

Run the same 12,288 updates per cell, 128 shuffled epochs and
9,830,400 input positions. Use the ordinary practice order obtained
by concatenating the first 128 permutations of 0–767 from Python
Random(seed). Rotate the following cell list to the left by three
places per successive seed, taking the same index across seeds
before advancing. In each architecture use taught fixed, taught
order, answer-only order and answer-only fixed, packet first.
Obtain both 96-step answer-only one-record learned controls per seed
on the same device before the main runs. No comparison to an unmatched
device or a selected subset. This creates 24 new runs and six short
controls. Leave the pending earlier schedules intact.

At steps 0, 96, 384, 768, 1,536, 3,072, 6,144, 9,216 and 12,288,
give practice fit on all original examples and the last layout
seen (epoch zero at initialization), original accuracy, complete
groups, gains, losses, retained groups, diversity, stops, positive
and negative controls, and the same causal and nuisance pairs as
the post-fit test. Include neural stages, location versus use,
forced correct and wrong row, margins, state and answer gradients.
Measure time, inputs, preparation, optimization, restart, probes,
peak memory and verified archiving. Require exact split restart,
model and schedule identities and full checkpoint receipts under
the existing guards. Bound each arm at 30 minutes and 400 MB of
checkpoint output. No accuracy or loss cutoff. Never practice on
any assessment table.

## Decision

Primary is order minus fixed for taught packet readers in strict
groups retained at both 9,216 and 12,288. Require at least five
percentage points pooled gain, positive on each seed and positive
lower 95% limit. Use 2,000 paired crossed draws of three seeds and
48 families from Random(7683). Report the other three layout effects
and interactions descriptively, including both controls at ceiling
or floor. Require at least 44 groups for each learned easy control,
solver 48 and blind, dynamic wrong, constant and permuted controls
at most two each. Withhold the corresponding inference for missing
or failed controls. Require both original and transformed fit of
730/768 at both readings for every arm in a comparison before
calling it a transfer difference at comparable fit. Separately
report acquisition and losses. Never rank architectures at floor.

An early effect of layout variability would show that prior high
fit is unnecessary for that effect. A null cannot show that long
training is necessary. A change in practice can cause rapid learning
without any spontaneous delayed change. These are reused tables.
Before an independent replication reserve a new panel, including
all negative arms. No shift to the fixed post-fit endpoints or
exposure of the protected bank.

## Reproduction

Use [the schedule](../../../../sss/suites/ascii_school/structured_layout.py)
and [trainer](../../../../sss_integration/structured_layout.py) from
`6978f34`. The original panel builder uses the default counts
and zero held-out groups. Each run pins the two panel digests,
initialization, order of practice, split restart and final model.
The order intervention uses the same deterministic practice transform
as the post-fit experiment. Here fixed means the original tables
throughout. Run in the [post-fit environment](PROTOCOL.md) with
one allocated GPU, a private output tree and protected archive
stream for each scheduled pair. Use a fresh process for each cell.

```sh
python -BS -m unittest sss_tests.test_structured_layout
python -B -m unittest sss_integration.test_structured_layout sss_integration.test_structured_rebinding
python -Bu -m sss_integration.structured_layout "$ROOT/results/$seed-$cell.jsonl" "$seed" "$cell" --checkpoint-fd "$FD"
python -BS -m tools.residual.structured_layout "$REPORT" --source "$ROOT"
python -BS -m tools.residual.structured_layout "$REPORT"
```

After independent archive readback, give the reducer a
`$seed-$cell.archive` record of SHA-256, bytes and seconds for each
endpoint. Keep the source measurements private. The [reducer](../../../../tools/residual/structured_layout.py)
computes paired changes before removing family indicators. Each
bootstrap draw samples three seeds, then 48 families, with replacement
in original index order using Python choices. Apply the same family
draw across all three sampled seeds. Report sorted indices 49 and
1,949 of the 2,000 differences, in groups out of 144. Divide by 144
for proportions. The aggregate audit checks transitions and bounds.
Recomputing resampling limits requires the private masks or a replay.
Only the taught packet contrast is primary.

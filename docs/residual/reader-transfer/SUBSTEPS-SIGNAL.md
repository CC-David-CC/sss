# Which teaching signal changes the handoff?

**Registered before scoring the new arms.** The [early replay](paired/substeps/SWITCH-EARLY.md)
already showed a drop in stopped B keys on all three readers
by the eighth composition update. Many responses still changed
when the key changed, even on [failed paths](paired/substeps/SWITCH-PAIRS.md).
This follow-up changes only the losses applied during those
first updates. The reference and the choice of time are informed
by earlier observations on the same development tables.

## Fixed forks

Use all three original 30,451,712-parameter packet readers at
49,152 updates, seeds 7612 through 7614. Verify the [parent pins](../../../sss/suites/ascii_school/reader_substeps_field_switch.py),
the [original trajectory](paired/substeps/SWITCH-49152-52224.md)
and the [early replay identities](../../../sss/suites/ascii_school/reader_switch_early.py).
For every fork independently restore the same model, AdamW buffers,
steps, CPU and GPU random states and practice cursor for its seed.
Use the same deterministic float32 stack as the original. Keep all
weights trainable, learning rate 0.0003, betas 0.9 and 0.95,
weight decay 0.01 and global norm limit 1.

Use exactly the first 128 composition batches in the previous
order, starting at composition cursor zero. Each batch has eight
examples from the 2,304 AA, AB and BB practice requests. This is
1,024 examples or 102,400 input positions per fork under the original
accounting. No single-read rehearsal, resampling, extra teacher at
inference or BA practice. No blind questions. Finish every fork
regardless of fit. Do not save updated weights.

Use the existing [ordered update](../../../sss_integration/reader_ordered.py)
and [answer and trace losses](../../../sss_integration/reader_compose.py).
All forks predict the answer and stop. The trace term is the mean
of the auxiliary row and matching-field losses over the four
readouts. Route terms train native attention on the first row at
block four and the second at block six.

|Fork|Trace weight|First and second route weights|Route targets|
|---|---:|---:|---|
|answer|0|0 each|None|
|trace|0.25|0 each|None|
|native|0|0.125 each|Correct|
|both|0.25|0.125 each|Correct|
|shift|0.25|0.125 each|Previous example in this batch, cyclically|

Shift retains **correct trace** supervision. Preserve all accidental
matches. Log per-update losses, preclip norm, the clipping factor
computed as min(1, 1 / (norm + 0.000001)), and the fractions of
matching shifted answers, first rows, second rows and joint rows.
Also record within-request row repeats. Identical batch statistics
are required across forks. Do not adjust learning rates to equalize
gradient norms. Effects include AdamW history and clipping.

## Observations and gates

Read at +0, +1, +8, +32 and +128. Repeat the [same external probes](SUBSTEPS-SWITCH-EARLY.md)
and all their controls on the identical eight table pairs per
panel. Keep validation and fresh separate. Each program has 96
originals per panel. BA remains excluded from native assessment
in this follow-up. The external caller joins standalone outputs
to score it, without issuing a BA prompt to the learner. Keep
the original six-view rule, changed key and instruction edits,
row reorder, alternative path, first location, restricted and
unrestricted decoding, toggled keys, true and swapped keys,
and the separate value bridge. Count a B success only for the
correct emitted key followed by a stop.

Also issue **familiar native** AA, AB and BB requests on these
tables. Use all twelve starts and both row orders. Feed the
generated answer back for the stop. For each original measure
symbol, stop, whole response, both native top rows separately
and together and both trace ranks at the same blocks. Score
response flips and paired correctness on the next starting key
and the reordered table. Count joint correctness on these three
views separately from the six-view external criterion.

* Run both first. Require its two-step split proof to match the
  original, then reload the parent. At every reading require the
  identical model digest and **all** external scores and available
  transition counts from the [eight-reading history](paired/substeps/SWITCH-EARLY.md).
  The original intermediate per-start masks were not retained.
  Do not claim exact comparison to unavailable masks or per-step
  optimizer digests. Reuse the verified boundary record instead
  of rerunning the full 48-table assessment.
* Verify every restored state and clock, the measured +2 model
  for both, and unchanged model, AdamW, gradients and random
  states around each observation. Require the same +0 observations
  and matched initial losses before the first step. Preserve all
  attempts. A broken check invalidates the seed for comparison.
  Missing runs have no score.
* Keep paired flags only in memory. For each pair of forks count
  retained, lost and gained starts for unrestricted B, A at the true
  key, the complete unrestricted BA path, the strict path and each
  native familiar answer. Publish aggregate counts only.

## Signed contrasts

The primary contrast is **both minus native** on stopped B keys
at +8. It measures adding trace supervision with correct native
routes. A negative difference means fewer retained B responses.
The directional negative control is **both minus shift**. Claim
a benefit of correct over displaced route targets only for a
positive difference. A shifted target can itself cause interference.
Also require **both minus trace** to be positive to claim a
benefit over omitting route supervision with trace present.

Report trace minus answer, native minus answer, both minus trace
and the interaction (both minus native) minus (trace minus answer).
Compare answer alone to +0 to see whether loss already occurs
without either auxiliary. Repeat all contrasts on both panels at
all offsets. Require strict agreement in sign across the three
seeds and both panels for any common direction. A tie fails that
test. Show each seed. The 96 starts share eight tables and the
panels do not constitute six independent training runs.

Beside the primary +8 result report B stops, A stops at the true
key, final stops after an accepted free handoff, the complete
free BA path and exact native AA, AB and BB counts. Show how each
contrast changes true-key A, free BA, strict BA and the three
familiar native tasks. Report costs to acquisition
alongside retention, including ties and reversals. The comparisons
describe short-run changes on these histories. They do not isolate
an additive gradient contribution or answer whether learning
would recover after longer training.

## Marginal cost

Use one context per seed. After both, run answer, trace, native,
shift in that order. Reuse only immutable inputs. Each observation
uses 120 external and 72 familiar native batches of 32 forwards
across both panels. Each reader therefore requires 4,800 forward
batches and 640 measured updates plus the split proof. From the
[earlier clocks](paired/substeps/SWITCH-EARLY.md#reproduction-and-cost),
estimate 73–78 seconds of updates and about 393 seconds of probes
per seed before setup and checks. Bound each attempt to 900 seconds.
Record setup, loading, split proof, restores, training, probes,
verification and total elapsed time. Include unsuccessful attempts,
dispatch, external checks and concurrent wall time separately.
Keep prior clocks unchanged. No new result is implied.

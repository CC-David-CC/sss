# Can a reader retain two skills long enough to combine them?

**Protocol before training.** In [SUSTAIN](paired/substeps/SUSTAIN.md)
the caller could still use some readers while reminders were present.
The combined prompt had poor familiar fit. Here we retain the original
[SWITCH](paired/substeps/TOTAL-73728.md) practice supervision in every
arm and keep reminders active through 24,576 composition updates.
The [decision rules](SUBSTEPS-REHEARSE-GATES.md) distinguish acquisition,
delayed learning, single-read loss, caller success and autonomous BA
transfer. Earlier development findings informed this design. No blind
assessment enters the study.

## Equal composition practice, three different uses of reminders

Start each arm from the same verified [field checkpoint](paired/substeps/P4-49152.md)
within each seed. Restore all 30,451,712 parameters, AdamW including
moments and step, RNG and cursor. Use the original deterministic FP32
P4 stack and initialization. Run the three waves below, holding device
fixed within seed. Report failed attempts as well as completed ones.

|Wave|7612|7613|7614|
|---|---|---|---|
|0|sham|target|swap|
|1|target|swap|sham|
|2|swap|sham|target|

Use the first 27,648 composition batches of the seeded
[direct stream](../../../sss/suites/ascii_school/reader_substeps.py).
Use eight examples each, AA, AB and BB on the 64 practice tables.
Check the first 24,576 against the original late switch. For all
updates use [both](../../../sss_integration/reader_ordered.py), the
answer and stop plus the practice-only fact loss weighted by 0.25
and two native location losses weighted by 0.125 each. The learner
receives no true location, route or next key during free assessment.

Through +24,576 repeat the pinned 3,072-batch
[field stream](../../../sss/suites/ascii_school/reader_sustain.py)
eight times in order. Each batch uses eight single requests on
practice tables, four per operation. In **target**, rehearse B's
next key and A's value. In **swap**, rehearse B's value and A's
next key on the same rows. The prompts differ but the answer and
stop histograms match within batch. In **sham**, compute the target
forward and gradient, then discard the field gradient. Otherwise add
that gradient at weight one to the composition gradient before the
single global norm clip at one and the single AdamW update. Never
supply a BA training request.

At +24,576 remove field practice from every arm. Continue the same
optimizer and composition stream for 3,072 further updates, even if
fit or retention has collapsed. No score changes the schedule. The
inactive interval measures what follows withdrawal. Its changes also
include more composition learning. No arm continues reminders during
that interval. Relative to SUSTAIN both the objective and reminder
duration have changed.

Each arm costs 27,648 updates, 52,224 forward and backward passes at
batch size eight, 221,184 composition examples and 196,608 field
examples, or 41,779,200 training positions including discarded work.
Charge checks, probes, storage, waiting and any retries separately.
Report verified throughput on wall time as well as training time.

## Readings from the same trajectory

Read at the following offsets from 49,152. At the boundary, score
the state **after** the last reminder and **before** any more learning.

|Period|Offsets|
|---|---|
|Concurrent|0, 8, 16, 128, 512, 1,536, 2,944, 3,072, 6,144, 9,216, 12,288, 15,360, 18,432, 21,504, 24,448, 24,576|
|Composition alone|24,577, 24,584, 24,592, 24,608, 24,704, 25,088, 26,112, 27,648|

Reuse [SUSTAIN's measurements](SUBSTEPS-SUSTAIN.md#what-to-measure)
on the same eight table pairs per validation and fresh development
panel, 12 keys each. The denominator is **96 starts per program
per panel**. Measure AA, AB, BB and omitted BA with their own
denominators. Measure practice only on the first eight practice
tables in original order, 96 per familiar program. Keep all twelve
success histories, their paired transitions and the two intersections
of caller and native answers. Strict means correct with generated
stop on the original plus every edit. Report correct paired responses
and flips for changing key, first or second instruction, row order
and alternative path. A raw flip alone earns no credit.

At +24,576 and +27,648 also run the [external rewrite](SUBSTEPS-RELABEL.md)
on those same 96 BA groups per panel. Apply policy `to_ab` separately
to every view. Only when the instructions are BA, exchange A and B in
both instructions and every table tag. Keep keys, values, row order
and answer unchanged. Score exact, strict, both row probes separately
and jointly, joint rows and answer, and paired edits. Count kept,
lost and gained starts from direct to assisted separately for exact
and strict. Recompute shortcuts on rewritten inputs. This is assistance
by the caller. Neither correct locations nor success with the rewrite
establishes spontaneous use.

Verify a split restart against uninterrupted updates, all parent
identities and the sham model digest at each original SWITCH boundary
through +24,576. Every probe must preserve model, moments, gradients
and RNG. A failed integrity check invalidates the affected measurement.
A frozen replay only reads a state. It does not advance the training
cursor. Preserve original checkpoints and verify new continuation
states independently before reuse. Never expose per-example flags,
raw inputs or checkpoint data in the public record.

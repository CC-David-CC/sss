# After memorization, what has to vary for a read to transfer?

Independent 30M practice intervention after [2,560](../post-fit/FIT2560.md)
and [3,072 epochs](../post-fit/FIT3072.md) of repeated practice.
Both arms reached 768/768 practice and failed to solve any complete
validation group through 294,912. Earlier separate readers showed a
strong effect of software record alignment and a weak effect of
exchanging read weights. Those results suggest testing two distinct
ways a learner might identify a remembered table. Does it need stable
positions, or a stable binding from destinations to values?

Keep all prior runs and the [locked post-fit blocks](../post-fit/BLOCKS.md)
unchanged. Fork the **same archived 294,912 states** independently
of the ongoing 344,064 and 393,216 continuations. Never promote a
fork to the main trajectory. This is development on the same
initialization and validation families. Fresh confirmation on a
separate panel is a later experiment.

## Matched practice

Use 7310, 30,451,712 weights, FP32, PyTorch 2.14.0+cu132, batch eight,
the same continuing AdamW counters, RNG, order and 768 original
practice tables. Apply the same factorial to both previously taught
and answer-only full-tuning histories. Keep each history's supervision
and optimizer unchanged. The full-tuned model shares the first 768
taught updates. Do not compare the histories as a pure hint effect.

Each fork gets 49,152 updates (512 epochs, 39,321,600 positions).
Reuse the normal question, graph, length, degree, endpoint frequency
and exact answer rule. All changes are on practice inputs and practice
targets only. For each epoch and canonical practice index, use a
dedicated deterministic random stream, independent of parameters,
optimizer and validation. Draw a uniform permutation of all 24 rows
and a separate uniform permutation of all 12 payload symbols. Preserve
source, relation and destination. Move all fields together in the
row intervention. Apply a payload permutation consistently to both
occurrences of every destination and to the answer. Recompute support
and helper targets on the transformed practice question. Include
chance fixed points and log accidental matches. Draw both permutations
for every arm. Only the enabled permutations act.

| Arm | Shuffle records | Rebind values |
|---|---|---|
| Replay | No | No |
| Order | Yes | No |
| Binding | No | Yes |
| Joint | Yes | Yes |

A fresh draw for every table at every epoch prevents a common new
codebook or layout becoming a replacement table identifier. Use
Python Random seeded separately by `rebinding-1/order/{epoch}` and
`rebinding-1/value/{epoch}`, epochs 0–511, sample full permutations
in canonical table order before applying the shared practice shuffle.
Run both replay arms first, then order, binding and joint. Alternate
which history starts each condition, taught first in replay. Use
identical gather operations for the identity arms. Require bitwise
model and behavioral replay at each of the eight common readings
against the unmodified 344,064 studies. A mismatch invalidates the
comparison. Keep every failed attempt. No loss or accuracy stopping.

## Measurements and decisions

Use the same whole-answer grader including stop and the original
seven edits on all 48 development families. Use the same solver,
dynamic wrong, constant, permuted, blind and wrong-location controls.
Keep the 7311 successful learned repeat and its new-stream failure
as external task checks only. Require solver 48, strict negatives at
most two groups and working learned and replay controls. No architecture
ranking. Never use a location or answer as input to free inference.

At the boundary verify the archived model, optimizer, RNG, schedule
prefix and final reading. Check deterministic split restart on two
transformed practice batches. Measure every 6,144 updates. Report
original fixed practice fit, transformed practice fit on the last
epoch just seen, original validation answers, strict groups, paired
gains and losses, location, read interventions, margins, state,
logits, flips and both-correct by edit. Preserve the complete time
series. Record preparation, training, measurement, save and archive
costs separately. Keep within 30 minutes and 400 MB endpoint per arm
with the prior stream and capacity guards.

Primary contrast is joint minus replay in complete validation groups
correct at **both** 337,920 and 344,064. Also compare each single
change to replay and joint to each single change. Report paired
2,000 family draws seeded 7630, holding edits and arms together.
Report differences on each history separately. Give retained groups
per elapsed second, per position and at common elapsed times of 300,
600 and 900 seconds using the two most recent completed readings in
the fork. Mark missing pairs explicitly. Require at least five points
gain, positive lower interval and at least 730 transformed practice
answers correct at both readings in both histories for a lead beyond
underfitting. Show lost original fit separately. Any apparent late
transfer still requires the earlier independent criteria, evidence
after fit and fresh replication. Sensitivity to augmentation alone
cannot identify a learned implementation.

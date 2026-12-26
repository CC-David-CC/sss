# Separating answer symbols from generated stops

## Locked offline diagnostic

The [7613 Both failure](paired/BA24576-4.md) motivated this
exploratory check. Its whole-response counts and the original
stop totals were already known. Register before any symbol
replay. Test whether the BA failure is confined to termination
or also affects the first answer symbol. Separate the two outputs
for every original and edit. Preserve all six-view strict scores,
timers, retention definitions and thresholds.

Use only existing verified development endpoints. Freeze the
[12,288 cohort](paired/BA12288-8.md) of 24 and the first 18
sealed runs at 24,576 in the same rotation order. Their combined
JSONL file digests, one per horizon, are

```
d0a56ab3aae9fbfc400a4fe686eefd8d6117c4cc01ebd8c183c7bf413744f66d
db52a28432927f802e1ad4deb275ea6f1c3d0a7841b9a0c4dd3a510605f077cd
```

At 24,576 the final three scheduled architecture pairs were
unavailable at registration. Keep them outside this snapshot.
No picking substitute checkpoints or comparing unmatched seeds.
At 15,360, 18,432 and 21,504, the runners saved aggregate probe
records without intermediate weights or individual symbol pairs.
Unobserved symbol results there remain **unknown**. In particular,
there is no trained replay of the zero-stop 18,432 checkpoint.
Do not recreate intermediate models by training.

## Comparisons

First evaluate the 7613 Both packet and sequence pair at both
saved steps. Next evaluate the same seed's Trace and Shift pairs
at both steps, then the remaining registered pairs in rotation
order, including Answer. Report all controls, unavailable and
failed cells. Use the same initialization, order, supervision
and step within each architectural pair. For a change over time
use only the same arms at both endpoints. The full 12,288
comparison stays separate. Retain the [one-step gate failures](paired/BA-ACCESS.md).
Require the exact solver, constant, input-blind and shifted-table
checks and retain all original shortcut controls.

Use [the same generator](../../../sss/suites/ascii_school/reader_address.py)
and [oracle](../../../sss/suites/ascii_school/reader_compose.py).
Count familiar AA, AB, BB and omitted BA by original program.
Keep familiar and omitted separate on practice tables (2,304
and 768 originals) and validation tables (1,728 and 576).
Preserve the original repeated-edge population and grouping.
Do not add a new data split or access blind material.

For blocks 2, 4, 6 and 8, feed each block's own free symbol into
its stop pass. Never give a correct prefix. On every view report
the two marginal hits and the four disjoint cells below.

|First symbol|Generated stop|Cell|
|---|---|---|
|Correct|Correct|Both, identical to exact|
|Correct|Incorrect|Symbol only|
|Incorrect|Correct|Stop only|
|Incorrect|Incorrect|Neither|

Compare the original to changed key, first instruction and
second instruction (the target must change), and reordered rows
and alternative path (the target must stay fixed). Count symbol
flips regardless of stop, flips of the second token, both tokens
changed, changes confined to each token and unchanged outputs.
Report symbol flips among pairs with both stops correct, with
that denominator. Count both symbols correct and both responses
correct for each edit. A correct invariant pair requires two
correct symbols. A flip alone is insufficient.

Primary descriptive contrast is the loss of original symbol
accuracy versus the loss of stop accuracy on BA for the matched
7613 Both readers, alongside familiar results. Compare with Shift,
Trace, Answer and the software controls. Give paired edit counts
on the same requests and rates with denominators. Report other
seeds separately and keep single-seed results descriptive. No
mechanism or architecture claim from differential stop failure.

## Execution constraints

No new training, intervention, changed decoding or checkpoint
writes. Use a separately timed offline assessment only when
an exclusive original-stack slot is available outside all training,
transfers and reserved work. Require the original P4 runtime,
deterministic FP32, batch 32, one immutable verified stream at
a time and a one-hour bound per assessment. Keep all host,
capacity, inference and archive guards. Defer on any conflict.

Require the pinned public trajectory, seed, cell, step, checkpoint
size and SHA-256, model identity, split and order. Reconcile the
private memberships and native scores at every available block
including controls and original edit counts before accepting any
new metric. A mismatch fails the assessment. Keep raw responses
in memory only and restore RNG state. Save aggregate counts and
timing separately. No replay performance enters the training
clocks. This plan supplies no new trained evidence.

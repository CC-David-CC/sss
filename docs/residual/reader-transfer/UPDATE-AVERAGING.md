# Can per-step averaging across seeds teach invariant structure?

**Proposed by David (CC-David-CC) · Matched-view screen complete**

[RTX 3070 capacity check](paired/substeps/AVERAGING-CAPACITY.md) — all six
scratch runs fit. The [six trained-parent continuations](paired/substeps/AVERAGING-STUDY.md)
compare averaging before and after AdamW on matched views with a falling
rate. The familiar-order advantage varied by parent and neither method
reliably solved an omitted order. The independent draws, fixed rates and
sampling checks below remain proposals.

Would averaging proposed updates at every step help a 30M reader
learn which facts matter across changes of names and row order?
Would the resulting reader behave reliably on a user's machine?

The [existing staged results at 49,152 updates](paired/substeps/STAGED.md#what-changed-after-the-first-composition-checkpoint)
show why acquisition and transfer need separate scores. The three
readers (7612, 7613 and 7614) answered 2,288, 410 and 310 of
2,304 familiar practice requests correctly. None retained a complete
six-view group across the last two checkpoints on fresh BA, the
operation order omitted from practice. Those runs did not test averaging.

## Compare two updates from the same weights

Fork each independent [24,576-update packet parent](paired/substeps/FIELDS.md)
separately. At each step split the same 24 training examples into
three draws of eight. Start each draw at the same weights. Use the
same loss and cap each draw's gradient norm at one in both arms.

| Arm | Proposed step |
|---|---|
| Mean gradient | Average the gradients by example count. Apply one AdamW update with one inherited moment history. |
| Mean signed change | Give each replica its own copy of the parent's AdamW moments and step counter. Compute three weight changes (proposed minus current), average them by example count and apply once. Synchronize weights every step while keeping each replica's evolving moments separate. |

Count weight decay once. Averaging full deltas already includes
decay. Record clipping rates and compare with clipping once after
pooling gradients. Keep ordinary batch-eight training separate.
Report comparisons at equal examples, optimizer steps and elapsed
time separately. The three draws form one replication per parent.

**Independent initializations ask a different question.** If
different starting weights all receive the same signed change,
including any decay, their pairwise differences stay fixed in
exact arithmetic. Applying decay separately to each model changes
that property.

## Test what should stay invariant

Use only familiar training chains. Compare ordinary draws with
matched views of a chain, including shuffled rows and bijective
renaming of keys and payloads. Rename consistently through both
reads and map predictions back. Compare grouped views with the
identical augmented examples in randomized order. Keep BA and
all evaluation data out of training.

On fresh tables require both stopped answers correct after
renaming or reordering. Also change the requested key or operation
so the oracle answer must change. Score both-correct contrasts,
agreement, familiar acquisition, single-read retention, unseen
BA and newly retained complete groups per second, including
synchronization costs.

Cross each update rule with fixed 0.0003, a proposed linear
decline from 0.0003 to 0.000075, and a constant rate equal to
the decline's stepwise mean (0.0001875 with both endpoints).

## Test deployment separately

Freeze one checkpoint at a time. Replay identical inputs greedily
while varying device and precision separately. Record exact response
flips, correctness and the gaps between the top two logits for
the answer and stop. Vary sampling seeds only when sampling is
enabled. Keep sampling randomness separate from initialization,
training draws and numerical variation.

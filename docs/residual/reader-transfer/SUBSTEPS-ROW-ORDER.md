# Can a reader keep the answer when the facts change places?

**Proposed follow-up on all three original 30M packet readers.**
At [122,880 updates](paired/substeps/LAG-122880.md), reader 7613
answered 2,292 of 2,304 familiar practice requests. For a changed
key, it got both answers right on 2,280 pairs. After rearranging
the same facts, only 363 pairs remained correct. The two other
readers solved 2,267 and 2,301 such pairs.

At 135,168 the first two original readers had been measured when
we specified the comparison. The corresponding counts for 7613
were 2,301 originals, 2,298 key pairs and 352 rearranged pairs.
This updates the motivation. There are no training results for the
new branches. We will keep the known histories and any regressions.

## A different kind of order

[Rotating whole batches](SUBSTEPS-ORDER.md) changes which update
comes first. Here every update retains the same requests, batch
partners and order in the batch. Only the positions of the 24
whole records inside each table can change. The question, both
operations, each record's four internal fields, both semantic
lookups and the required answer remain identical. Recompute
location labels and field matches on the presented table. Never
supply the answer or a row label as an extra input.

Keep seeds 7612, 7613 and 7614. Start each arm from the same
verified 147,456-update staged packet checkpoint for its seed.
Require the exact parent digests before launch. Preserve AdamW,
random states, precision, recomputation, all supervision weights,
eight requests per update, the original unrotated stream and
its partial passes. Use the same fixed development probes for
all arms. Keep the earlier, longer and rotated studies intact.

|Arm|Presentation of a practice table|
|---|---|
|Original|Keep the existing order. Reuse the corresponding unchanged continuation after checking identity.|
|Fixed|Use a single different permutation per table throughout this fork.|
|Varying|Use that same permutation for the first partial pass, then a different permutation per table on every new pass.|

Both changed arms start with **identical inputs through update
147,552**. Composition began after 24,576 updates. Each pass uses
288 batches. At the fork 426 passes are complete and the next
has 96 batches left. At 147,553 only the varying arm switches.
Count passes by the absolute training cursor, even at restarts.
The same deterministic table permutations apply across seeds.
Use a private random generator for positions so the sampling
stream stays independent. Reject any collision with the original
order, the evaluation reorder or another varying order for that
table. Keep the existing held-out table sets and blind bank out
of training. Practice is still AA, AB and BB. It never includes BA.

## What will distinguish the explanations?

Follow the paired readings at 159,744, 172,032, 184,320 and
196,608. The first two give an interim report. Use all seeds
and conditions through the final horizon, even after an early
loss or reversal. The two additional arms cost 24 more blocks,
235,929,600 input positions in total. Require the existing
resource and archive checks, including deterministic recovery
and replay of each incoming boundary. Accept only complete
matched comparisons. Keep blocked cells pending.

The primary comparison is varying minus fixed in **fresh
familiar original and reordered pairs** out of 1,728 at 196,608.
Report the signed difference for each seed and its value at
184,320, counting ties. A consistent improvement requires a
positive difference at both readings. Give the same comparison
on validation separately. Report fixed minus original and varying
minus original at all readings so that recovery from a fixed-order
regression is visible. These contrasts are paired descriptions on
known tables, with no independent replication claim.

Check the [standard controls](SUBSTEPS-LAG.md) and measure the
following outcomes separately on practice, validation and fresh
tables. An improvement on the practice reorder alone is evidence
about the familiar facts. A positive fresh difference accompanied
by fewer correct original answers or fewer correct changed-key
pairs is a trade-off. A reader repeating a constant wrong answer
can preserve its output perfectly under row permutation.

* Correct originals with stop, both correct after a changed key,
  both correct after reordering and changed responses on each edit.
* First and second locations, both correct, and both locations with
  the correct stopped answer. Report each even when answers stagnate.
* Strict groups correct on all six views, their gains, losses and
  retention. Use the original 90% retention rule on both development
  panels. Keep the familiar and withheld BA families separate.

The same table order appears repeatedly in the fixed arm and can
be learned anew. Improvement there alone does not establish a rule
that works across many arrangements. No conclusion about execution
inside the network follows from location rank alone.

# Can a reader learn the parts before combining them?

Register this separate development study before the first new
update. At 2,304 updates, the [7612 packet reader](paired/ADDRESS.md)
found the right row on 1,148 of 1,152 originals but answered
only 190. The [7613 and 7614 readers](paired/BA-ACCESS.md)
answered 1,144 and 1,145. The [ongoing two-read study](BA-LONG.md)
has its own checkpoints, gates and clocks. Preserve all of them.
This study starts again from initialization, including the weak
seed. No result from it is available at registration.

## Equal total training

Use the same [30,451,712 parameter reader](../../../sss_integration/reader_compose.py)
in packet and ordinary causal sequence modes, the same starting
weights per seed, FP32, batch eight, the original AdamW, clipping
and 100 positions per example. Use seeds 7612, 7613 and 7614.
Keep one execution stack within a paired comparison. Test and
start the staged packet reader on 7612 first, then 7613 and 7614.
Run sequence counterparts and direct controls for every seed.
Give each reader **49,152 updates**, 39,321,600 input positions.
Add a third schedule with identical examples to staged, interleaved
in time, to separate ordering from the change in task mix.

Use [the same practice tables](../../../sss/suites/ascii_school/reader_address.py)
and [request semantics](../../../sss/suites/ascii_school/reader_compose.py).
Let V denote one read, F field practice and C internal composition.
Draw full permutations of the corresponding practice census using
a separate Random(seed) per task. Continue partial permutations.
No validation table, probe output, predicted or true validation
key goes into training.

|Schedule|First 24,576 updates|Final 24,576 updates|
|---|---|---|
|Staged|12,288 V then 12,288 F|C|
|Direct|C|C|
|Interleaved|Repeat V, F, C, C for all 49,152 updates|Continue the same cycle|

* **V** uses the existing 1,536 requests, both operations,
  every key and 64 tables. Keep the [row objective](../../../sss_integration/reader_address.py)
  including the original trace, native block-four row and generated
  value and stop. Verify the first 2,304 updates' example order.
  This gives 64 epochs of practice before varying the field.
* **F** uses every V request in three modes. Keep the prompt
  token 26 for the value, use 29 for the third field (destination
  ID) and 30 for the fourth field recoded as the next key. The
  third field is **not** the next key. If the row is (k,r,d,v)
  the targets are v, d and v−14 respectively. All require stop.
  Change only the final prompt and the practice answer. Use the
  same row loss as V. Each mode has the same frequency over a
  full 4,608-example permutation. Count accidental d = v−14
  separately, and report selection on the conflict subset.
* **C** uses the 2,304 AA, AB and BB examples, never BA.
  Use the existing [Both objective](../../../sss_integration/reader_ordered.py)
  and original [BA ordering](../../../sss/suites/ascii_school/reader_ba_long.py).
  Match the first 24,576 C updates by example across schedules.
  Compare both after 24,576 C updates and at equal total cost.
  A staged advantage over direct alone cannot identify a benefit
  of *order*. Require the interleaved comparison for that claim.

Probe at 0, 96, 288, 576, 1,152, 1,728, 2,304, 3,072, 4,608,
6,144, 9,216 and 12,288, then every 3,072 through 49,152.
Never stop on training fit, helper accuracy, an isolated rise,
a flat curve or a failed gate. Keep the same weights, AdamW
moments, RNG and order across task and save boundaries. Verify
the incoming bytes, model and order, reproduce the boundary,
test a two-update split and roll back before continuing. Archive
independently checked endpoints at each 12,288 updates. Limit
each launch to 30 minutes and 400 MB per checkpoint. Preserve
partial attempts separately. Report setup, checks, updates,
probes and save/transfer time separately. Count actual wall time
as well as positions. Do not pool timings across devices.

## Independent tests of location, selection and use

At every reading score V on all 64 practice tables and the 48
existing unseen address validation tables. These are replayed
development panels. Add a fresh 48-table validation panel generated
by the same graph and encoding functions from indices 240000–240047.
Reject topologies already in either address split, the original
composition screen or earlier draws. Use the first valid attempt,
at most 100. Permute rows independently and preserve row contents.
Count 1,536 practice and 1,152 originals per validation panel.
Keep all panels separate. At the four save boundaries also score
F, C and external reuse on these same tables, even for arms that
have not practiced the task. No blind access or stage selection.

1. **Identify.** At blocks 2, 4, 6 and 8 count whether the
   highest-weight record has the right source key, operation
   and joint row, and score the trace head separately. Report
   native mass, output margin, and changes in the prompt state
   and route on edits. Neither location nor helper success counts
   as an answer. These estimates do not identify a causal path.
2. **Select and copy.** Report the first generated symbol,
   generated stop, both and neither, and exact given a correct
   block-four row versus a missed row. Feed each block its own
   free symbol for stop. Check paired F destination and next-key
   requests on conflicts. Count both correct and symbol changes.
   Compare value and next-key responses after recoding. Report
   raw and recoded correctness separately.
3. **Reuse.** For each program, run V or next-key F on the
   first operation and feed only that reader's emitted key into
   a second V call. Require two correct stopped responses for
   path success. Invalid keys or missing stops fail the path.
   Report first success, final success, both and failure after
   a correct first call. Compare with shifting the emitted key
   by one modulo twelve, and with the learned single read applied
   to the original key. Report the extra call cost. External
   sequencing measures a supplied control flow. Keep native C
   separate, with no routing, row, intermediate or stop hints.
4. **Compose.** Score native C on familiar (2,304 practice,
   1,728 per validation panel) and omitted BA (768 and 576)
   separately, preserving repeated edges. Count both native
   locations at blocks four and six, helper locations, full
   answers, and losses after a correct first location.

Use the same key, changed instruction, order and alternative-path
edits as the address and BA studies. For F apply the single-read
edits, which preserve a destination iff they preserve its value.
Check every oracle with the independent permutation solver.
Count both-correct contrasts, correct invariance, symbol and
whole-response flips, and exact success on **all** views. Include
constant, identity, input-blind, shifted-table, wrong-key and
single-operation shortcuts. The solver must be perfect. A shortcut
matching the learned gain or an oracle mismatch blocks a transfer
claim. Report dominant response share and diversity to distinguish
collapse from low fit. Compare native success after reordering
to the same original requests. Keep original groups for retention.

## Interpretation fixed before training

Use the last two readings in V for the first retained comparison.
Report the intersection of strict successes and losses and gains
at each reading. For boundary-only probes use adjacent boundaries.
A learned positive requires at least 90% retained strict on **both**
validation panels, by seed. Apply the same gate separately to field
selection on conflicts, two-call paths and native C, keeping
familiar and omitted separate. Failure of a substep does not
shorten any other measurement.

Call a rise delayed in V only if the reader first fits at least
95% of practice originals for two consecutive readings, stays
below 50% strict on fresh validation at both, then first attains
the retained validation gate at least 3,072 updates after the
second fit reading and maintains it through the V endpoint.
Report early transfer, late loss and unresolved cases separately.
After switching, track loss of each earlier skill. Keep delayed
V transfer distinct from recovery under a new objective. Compare
staged minus direct and staged minus interleaved in retained
familiar and omitted native C at the last two boundaries, alongside
practice fit, cost and seed range. Require replication on all
three seeds for a general statement. Repeated tables and edited
views are paired observations, not independent replications.

## Rebuild the panels and compare schedules

The [generator](../../../sss/suites/ascii_school/reader_substeps.py)
draws fresh graphs in index order. Within F, enumerate all requests
in V order for prompt 26, then 29, then 30, before shuffling.
The destination differs from the next key on 1,424/1,536 practice,
1,054/1,152 original validation and 1,072/1,152 fresh requests.
The [tests](../../../sss_tests/test_reader_substeps.py) verify
topology exclusion, oracle edits, earlier practice order, equality
of each shuffled task stream within the staged and interleaved
schedules and preservation of the direct BA practice stream.

```sh
python -BS -m unittest sss_tests.test_reader_substeps sss_tests.test_reader_address sss_tests.test_reader_ba_access
python -BS -c 'from sss.records import digest; from sss.suites.ascii_school.reader_substeps import panels; print(digest(panels()))'
```

Expected panel digest
`8bf63e4620ab4e5770d10b668e86cea0bc38cbaa62693000005603eda595610e`.
These are generator checks. The training cells are pending.

## Implementation and the original 7612 failure

The [first-block runner](../../../sss_integration/reader_substeps.py)
and [scorer](../../../sss_integration/reader_substeps_eval.py)
use the [split and end-to-end tests](../../../sss_integration/test_reader_substeps.py).
The first 7612 attempt at `c601762` exceeded its 788 MiB allocator
cap during diagnostic replay. It made no measured update and saved
no endpoint. Keep that interruption. Starting with `b5526e1`,
recompute layers 1, 2, 3 and 5 during backward in every measured
arm. The first two reference updates use the original implementation.
Require a full-state match after replaying the second with
recomputation, then a matching model digest after the first two
measured updates. The actual clock includes that comparison.

The reuse test joins exhaustive free single-call responses by the
reader's own emitted address, operation, table and row order.
This reuses the V census for the second call and checks alignment
with the original two-step inputs. It is a two-call behavioral
simulation. Charge a second logical call for each usable first
response. No separately timed online latency follows from that
join. Invalid addresses and missing stops fail the path. The
original-key shortcut runs independently of bridge validity.

On the new execution stack 7612 had already outperformed the
earlier P4 result at 2,304. The archived P4 and fresh histories
are different experiments. Preserve the failed trajectory itself
in a **separate** one-read continuation registered here, before
resuming any P4 address model. Use all three original packet
row readers, each on its original P4. Repeat the original native
2,304 reading exactly before making any update. Restore the
original model, AdamW buffers and clocks, RNG, order and practice
identity from the verified archive. Apply the original row update
without recomputation. Keep the V schedule above from 2,304
through 12,288. Add an intermediate save at 6,144 for capacity.
Include fresh-panel measurements at 2,304 and all later probes,
the full field and composition diagnostics at 12,288 and the same
30-minute bound per launch. Compare paired retention within each
trajectory. No inference about an early fresh rise on P4 before
2,304 is possible. A cross-stack difference cannot establish a
cause. No P4 reader contributes to the staged versus direct
comparison on the newer stack.

### First-block reproduction

Use the original deterministic environment and an unused private
output directory. Descriptor 7 must feed a fresh guarded archive
sink which returns its independently verified SHA-256, size and
elapsed seconds in the receipt. Keep the private readings local.
The [aggregate verifier](../../../tools/residual/reader_substeps.py)
reconstructs exposure and replaces private flags with their counts
and paired transitions.

```sh
python -B -m unittest sss_integration.test_reader_substeps sss_integration.test_structured_continuation
python -BS -m unittest sss_tests.test_reader_substeps sss_tests.test_reader_substep_report
python -Bu -m sss_integration.reader_substeps "$RUN" 7612 packet --checkpoint-fd 7
python -BS -m tools.residual.reader_substeps "$OUT/7612.json" --source "$RUN" --archive "$RECEIPT"
```

### Continue the archived address states

Use the P4 environment from [the original study](paired/ADDRESS.md)
and the original seed-to-device assignments. Each parent directory
contains the verified private run, readback and archive acknowledgment.
Use a fresh directory per output. Stream the corresponding sealed
parent on descriptor 8. Send descriptor 7 to a separate in-memory
holder. Recheck the complete stream on CPU against the saved record
before offload. The first segment repeats the original reading,
including its private memberships, and measures the fresh panel
before resuming. The second repeats the full 6,144 boundary.
Training and metrics start again from zero elapsed at each segment.

```sh
python -B -m unittest sss_integration.test_reader_substeps_p4 sss_integration.test_reader_ba_readback
python -Bu -m sss_integration.reader_substeps_p4 "$NEW" "$PARENT" 7612 2304 "$PIN" --source-fd 8 --checkpoint-fd 7
python -B -m sss_integration.reader_substeps_readback "$NEW" "$PARENT" 7612 2304 < "$HELD_STREAM"
```

Use the same commands with each matching seed and again with
6,144 as the parent step, after checking the preceding archive.
The [test](../../../sss_integration/test_reader_substeps_p4.py)
compares five uninterrupted miniature updates with two original
and three resumed updates. It checks weights, moments, RNG, the
original reading and rejection of a truncated checkpoint or
altered shuffle. The [continuation](../../../sss_integration/reader_substeps_p4.py)
and [CPU readback](../../../sss_integration/reader_substeps_readback.py)
check the full-size histories separately.

### Field practice after 12,288

The [field runner](../../../sss_integration/reader_substeps_fields.py)
restores a verified V checkpoint and repeats its full endpoint
assessment. Field practice uses the same loss as V with only the
registered change of prompt and target. A fresh order stream for
F starts at the first batch of its own permutation. AdamW and
the model continue from update 12,288. Check the first two field
updates against an uninterrupted reference and load a second
identical parent frame for rollback. Keep both frame reads and
the endpoint assessment on the clock. The boundary uses the
original validation families and the same 48 additional tables.

Supply two copies of the verified input on descriptor 8 followed
by EOF, and the same type of fresh sink on descriptor 7. The
[tests](../../../sss_integration/test_reader_substeps_fields.py)
check the complete 4,608-request census, reject extra, truncated
and altered frames, and compare a miniature switch with four
uninterrupted updates.

```sh
python -B -m unittest sss_integration.test_reader_substeps_fields
python -Bu -m sss_integration.reader_substeps_fields "$NEW" "$RUN" "$RECEIPT" 7612 packet "$PIN" --source-fd 8 --checkpoint-fd 7
```

The first 7612 field restart at `ef3d4a7` yielded on the host
memory reserve after 76 seconds, before any recorded field update.
Preserve this interrupted attempt. For all three field restarts,
decode the second verified frame on the original devices once
the split optimizer buffers are released. As in the earlier
[post-fit replay](../structured-teaching/post-fit/BLOCKS.md),
restore independent moment buffers for comparison. Keep both
parent reads, all guards and the measured updates unchanged.

### Internal composition and order controls

Use the [comparison runner](../../../sss_integration/reader_substeps_compare.py)
for staged blocks ending at 36,864 and 49,152 and all four
blocks of the direct and interleaved controls. Keep the earlier
V and F entry points for both staged architectures. Use a new
directory and new archive sink per block. For the first direct or
interleaved block omit all parent arguments. For every later block
supply the exact previous run, its verified receipt and digest, and
two frames from that archive as in F. The original free V, F,
two-call and native C boundary readings must all reproduce.

```sh
python -B -m unittest sss_integration.test_reader_substeps_compare
python -Bu -m sss_integration.reader_substeps_compare "$BLOCK" 7612 packet staged 36864 --checkpoint-fd 7 --source-fd 8 --parent "$FIELDS" --receipt "$RECEIPT" --pin "$PIN"
python -Bu -m sss_integration.reader_substeps_compare "$DIRECT" 7612 packet direct 12288 --checkpoint-fd 7
python -Bu -m sss_integration.reader_substeps_compare "$MIXED" 7612 packet interleaved 12288 --checkpoint-fd 7
```

Reconstruct the stream from initialization at every boundary,
including partial permutations. Check the C subsequence against
the original BA order. Each interval records the number of updates
and mean training statistics separately for each task present.
Use [row credit](../../../sss_integration/reader_address.py) for
V and F and [Both](../../../sss_integration/reader_ordered.py)
for C. No teacher runs during scoring. Check the split with native
updates before measured recomputation. Count the host-to-device
batch transfer in training time. The original V bank resides on
the device. This implementation detail and the separate startup
costs also matter when comparing elapsed times.

Comparison runs keep one compressed JSON per reading. The private
manifest contains the digest of each decoded row in step order.
Use `read_report` to reassemble the history and check these
identities. The archive includes the full record alongside the
model, optimizer and RNG. Lossless packing of the private local
copy does not change the contents of that checkpoint. Report
archive readback separately from the runner clock. The
[tests](../../../sss_integration/test_reader_substeps_compare.py)
compare split and uninterrupted miniature chains, reject changed
streams and check full-size order and exposure counts. Only
measured runs can establish learning.

### Pair the final schedule readings

The [schedule audit](../../../tools/residual/reader_substeps_schedule_pairs.py)
compares staged practice separately with direct and interleaved
practice within each architecture. All arms use 49,152 updates.
Only staged versus interleaved also matches exposure to every
task at that point. The curricula contain the same ordered
minibatches for each task. They differ in when each occurs.

Count a group as retained if all six responses pass at both
36,864 and 49,152. Count it as new retained if it also failed
at 24,576. This last measure can include recovery from an earlier
loss. Report group intersections, paired table wins, ties and
losses, and the sample standard deviation of differences in
retained counts per table. Report staged minus control for each
seed and its full range. Each rate uses that reader's cumulative
runner seconds, including restoration, evaluations and saves.
The relay can overlap a save. Report it separately. These rates
cannot measure the wall time of the entire experiment.

Keep the [acquisition diagnostic](SUBSTEPS-STALLS.md#when-to-investigate)
on its own clock. The last two full multiples of 12,288 composition
updates occur at total updates 24,576 and 49,152 for interleaving
and at 36,864 and 49,152 for staged and direct practice. This
does not change the retention interval.

For each reader and control, supply a private JSON map from seed
strings to schedule names to the three original directories in
ascending order, starting at 24,576. Require verified originals.
The reducer uses the recorded group flags before removing them.
It exports aggregate counts, checkpoint identities and digests
of the two final native readings with adjacent turnover. Public
replay checks those digests, margins and table bounds. Margins
alone cannot recover the private group assignments.

```sh
out=docs/residual/reader-transfer/paired/substeps
(set -C
python -BS -m tools.residual.reader_substeps_schedule_pairs "$ARCH" "$CONTROL" --paths "$MAP" > "$out/schedule-pairs-$ARCH-$CONTROL.json")
python -BS -m tools.residual.reader_substeps_schedule_pairs "$ARCH" "$CONTROL"
python -BS -m unittest sss_tests.test_reader_substep_schedule_pairs
```

The [fixtures](../../../sss_tests/test_reader_substep_schedule_pairs.py)
use artificial masks. No additional training or evaluation is
needed for this audit.

### How much of the practiced computation survives edits?

This descriptive check was added after the 36,864 reports
and the first two direct packet endpoints. Keep every registered
six-view score and gate. Two thirds of [familiar groups](paired/BA-VIEWS.md)
contain a BA request after an operation edit. To distinguish
a failure to use AA, AB or BB from a failure on that edit,
also examine the original, changed key and reordered table.
These three views keep the requested program fixed.

The [edit audit](../../../tools/residual/reader_substeps_schedule_edits.py)
uses the [existing bounds](../../../tools/residual/reader_substeps_program.py)
at 36,864 and 49,152. Both key and order successes must be
original successes. Their overlap contains all six-view
successes. Kept three bounds how many groups passed those
three views at both readings. For staged minus control,
subtract the upper bound of the control from the lower bound
of staged for a conservative lower bound. Reverse the choices
for the upper bound. If zero is included, these bounds alone
cannot resolve direction. They express missing information
about group identity. They do not estimate sampling uncertainty.

Count key flips where both answers were wrong separately
from correct contrasts. Count unchanged wrong answers after
reordering separately from correct invariance. Also report
the [reordering check](../../../tools/residual/reader_substeps_middle.py)
on all four programs together. This audit uses only saved
development aggregates and requires no extra model calls.

```sh
python -BS -m unittest sss_tests.test_reader_substep_schedule_edits
python -BS -m tools.residual.reader_substeps_schedule_edits "$ARCH" "$CONTROL"
```

### Do both calls stay correct?

The [two-call audit](paired/substeps/CALLS-49152.md) compares
strict retained BA groups with correct final answers after a
wrong intermediate response. It checks both the translated
value and explicit next-key prompts, with shifted and original
keys as controls. Keep external sequencing separate from native
operation selection.

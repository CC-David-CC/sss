# Does longer field practice help the reader compose two operations?

**Prospective comparison on the original three P4 histories.**
The [46,080 reading](paired/substeps/P4-46080.md) showed strong
single-field scores and supplied paths but no strict native BA
solutions. The readers had yet to practice two-operation requests.
Use a fork at a fixed update, independent of how well any seed
performs. Preserve the separate [field-only endpoint](SUBSTEPS-FIELDS.md).

## Two forks per seed

Use 7612, 7613 and 7614, each on its original device. Both histories
share the same 12,288 single-read updates and 12,288 field updates.
The early fork switches to composition at 24,576 total updates.
The late fork uses the same verified prefix, then the next 24,576
field updates already scheduled before switching at 49,152.
Use each archived field parent exactly as saved, including AdamW
moments, clock, RNG and cursor. Additional training can change all
of these. This contrast measures the effect of continuing field
practice as a whole. It cannot isolate an effect of weights alone.

|Fork|Single reads|Field batches|Composition batches|Total updates|
|---|---:|---:|---:|---:|
|Early|12,288|12,288|49,152|73,728|
|Late|12,288|36,864|24,576|73,728|

Reuse the [original panels, generator, oracle and Both objective](SUBSTEPS.md).
Keep the 30,451,712-parameter packet reader, FP32, batch eight,
100 positions, clipping, optimizer and native P4 execution without
recomputation. Each fork starts the same seeded AA, AB, BB stream
at its beginning. Match every example and partner through the
first 24,576 composition batches. Never include BA, development
or blind cases in training. Use no oracle at inference.

One wave per 3,072 composition updates, with all three seeds.
Alternate early and late within each exposure pair, starting
early for odd pairs and late for even pairs. Finish the first
eight pairs before the remaining eight early waves. No stops on
loss, fit, transfer, failures of a behavioral gate or first success.
Preserve attempts separately and mark unavailable cells pending.
A later wave requires verified parentage. Apply the [field
restart and readback checks](SUBSTEPS-FIELDS.md#fixed-history)
and all capacity checks. Use the same 30 minutes and 400 MB
per checkpoint, at most 72 new checkpoints or 28.8 GB. Separate
the two archives at overlapping absolute steps.

## Comparisons fixed before the switch

1. **Equal composition exposure.** Count strict fresh successes
   retained across 12,288 and 24,576 composition updates in each
   fork. Compare late minus early on the same 1,728 familiar and
   576 omitted groups separately. The late reader has spent
   19,660,800 more positions at each comparison.
2. **Equal total training budget.** Compare retained groups at
   61,440 and 73,728 total updates. This matches training positions
   and the interval between readings. The early reader now has
   twice as much composition practice at the endpoint.
3. For both contrasts report shared, early-only, late-only and
   neither by seed, the full range of paired differences, table
   wins and losses, and the original validation panel separately.
   Require the same sign in all three seeds for a directional
   result across seeds. A learned positive still requires at least
   90% retained strict on each panel per seed. A familiar gain
   alone cannot establish transfer to BA. Repeated tables and
   shared prefixes are dependent observations.

Repeat the entire free assessment at each wave. Keep these
3,072-step trajectories distinct from the 12,288-step intersections
above. Apply the [acquisition diagnostic](SUBSTEPS-STALLS.md#when-to-investigate)
at consecutive 12,288 composition readings. Separate practice
fit, fresh and replay, symbol, stop, both row locations and exact
given both. Report trace and native evidence at every measured
depth, margins, response diversity and dominant share. Require
both-correct key and operation edits, order and alternative-path
invariance, and report flips independently of correctness.
Preserve repeated edges. Track losses of value reads, field
selection and supplied paths. Include the solver, learned single
read, shifted bridge, blind, constant, identity, one-read and
reversed controls. A failed control blocks the corresponding claim.

Report each fork's training, full evaluation, restart, save and
archive costs. Show the field prefix cost, the incremental cost
of each continuation and retained groups per second separately.
Count shared prefix work once in total resource accounting.
Exclude no failed attempts from the resource ledger. Keep this
stack separate from the [direct comparison](paired/substeps/DIRECT-PAIR.md).
No new protected evaluation. All cells pending at registration.

The [generator](../../../sss/suites/ascii_school/reader_substeps_field_switch.py)
specifies each wave. The [schedule tests](../../../sss_tests/test_reader_substep_field_switch.py)
verify both prefixes, every shared minibatch and both time bases.

```sh
python -BS -m unittest sss_tests.test_reader_substep_field_switch
```

## Reproduce a switch block

Use the [training adapter](../../../sss_integration/reader_substeps_p4.py)
and [independent CPU verification](../../../sss_integration/reader_substeps_readback.py)
with the same explicit field endpoint. Select the next pair of
FIELD_END and START from the registered wave order. Use each
seed's original field directory at the switch and the previous
composition directory for the same fork thereafter. The six
initial parent hashes are pinned in the generator. These are
the [early](paired/substeps/p4-24576.jsonl) and
[late](paired/substeps/p4-49152.jsonl) receipts.

Follow the [previous streaming procedure](SUBSTEPS-FIELDS.md#reproduction).
Use separate destinations by field endpoint, total updates and
seed. Require the same saved data and assessment at replay,
reproduce the split restart and validate the held checkpoint
before archival. The small CPU fixture shortens both field
prefixes identically and checks that split composition updates
match uninterrupted AdamW. It cannot measure a field-budget effect.

```sh
python -B -m unittest sss_integration.test_reader_substeps_p4 sss_integration.test_reader_ba_readback
python -Bu -m sss_integration.reader_substeps_p4 "$NEW" "$PARENT" "$SEED" "$START" "$PIN" --field-end "$FIELD_END" --source-fd 8 --checkpoint-fd 7
python -B -m sss_integration.reader_substeps_readback "$NEW" "$PARENT" "$SEED" "$START" --field-end "$FIELD_END" < "$HELD_STREAM"
```

## Audit each three-seed wave

The [wave audit](../../../tools/residual/reader_substeps_field_switch.py)
reads one file per completed wave, named `switch-FIELD_END-END.jsonl`
in [substeps](paired/substeps/). Pass the actual field endpoint and
total updates, for example 24576 and 27648 for the first wave.
This requires the complete preceding history for that fork.
The [fixture](../../../sss_tests/test_reader_substep_switch_report.py)
uses field readings to test the accounting and supplies no
composition evidence.

```sh
python -BS -m unittest sss_tests.test_reader_substep_switch_report
python -BS -m tools.residual.reader_substeps_field_switch "$FIELD_END" "$END"
```

Read strict kept, lost and new relative to the preceding 3,072-step
reading. Use the field endpoint as the first reference. Only the
specified pairs of milestones count toward the two primary contrasts.
Practice denotes originals on the practice tables. BA prompts on those
tables are still excluded from updates. Replay uses the original
validation tables. Fresh uses the additional unseen tables.

The native readings save stopped exact and correct stop counts.
If all stops are correct, exact also gives the symbol count. Otherwise
the possible symbol count ranges from exact through exact plus the
number of missed stops. Response flips include the stop. Symbol-only
flips and individual intermediate keys are unavailable from these
aggregates. No additional hints enter the free run.

## Reconstruct the two primary contrasts

The [paired reducer](../../../tools/residual/reader_substeps_switch_pairs.py)
checks the SHA-256 of each original run against its recorded digest
before aggregating the group flags. Keep the original digest printed
at training completion as `archive.run_sha256` in the wave receipt.
Recheck the endpoint, saved reading and aggregate. Swapping cases
can preserve adjacent totals while changing cross-fork retention.
The [tests](../../../sss_tests/test_reader_substep_switch_pairs.py)
cover that failure and use constructed examples for both clocks.

For each program family and panel, count the 16 strict success
patterns in early-first, early-second, late-first, late-second
order, with the earliest bit most significant. Compare groups that
pass at both readings within each fork. Take late minus early
within each table of 36 familiar or 12 omitted requests. Store the
histogram in increasing order from minus the table width to plus
the table width. Wins, ties and losses count tables. The minimum
and maximum differences use the three seeds. A tie within even
one seed precludes a consistent direction.

Use the four wave directories in bit order, each containing one
directory per seed with the original packet records. Without
`--sources` the command checks the saved aggregate and renders
the tables. Use `composition` or `total` for `MATCH`. Both
contrasts remain pending until all their inputs have been checked.

```sh
python -BS -m unittest sss_tests.test_reader_substep_switch_pairs
python -BS -m tools.residual.reader_substeps_switch_pairs "$MATCH" --sources "$EARLY1" "$EARLY2" "$LATE1" "$LATE2"
python -BS -m tools.residual.reader_substeps_switch_pairs "$MATCH"
```

The [shared prefix clock](paired/substeps/P4-PREFIX-CLOCK.md)
accounts for field practice, interrupted attempts, verification
and overlaps before the two forks. It begins at the original
2,304-update models and keeps calendar time separate from the
sum of the three runner clocks.

## Measuring time through verified archival

The [switch clock](../../../tools/residual/reader_substeps_switch_clock.py)
uses whole seconds relative to the final acknowledgement of the
49,152 field block. It checks timing for all three seeds against the
[shared prefix](paired/substeps/P4-PREFIX-CLOCK.md), then follows
the registered wave order. Keep the field directory first, then one
directory per composition wave in execution order. The source checks
use the original run digest, checked aggregate, ready record and
acknowledgement of verified archival. Only relative times and
identities leave the source directories.

Wave time runs from the first launch through the last acknowledgement.
Charge concurrent seeds once. Report the gaps between waves and
include them in the overall elapsed time. For a fork-specific rate,
charge only that fork's parent cost and its completed wave spans.
This excludes between-wave gaps and the other fork. Summing the two
fork costs would count the common parent twice.

Kept is the number of fresh strict groups that passed at the previous
and current wave endpoints. The first reference is the field endpoint.
New and Lost compare the same two readings. Count each seed separately
before summing over seeds for throughput. The same group can recur
across waves. Never sum the kept column as unique learning. These
adjacent rates leave the two primary retention comparisons unchanged.

Use COUNT for the number of completed three-seed waves. In a fresh
output location, generate an aggregate file once, then check the
report from the aggregate alone. Later snapshots use a new COUNT.
The [clock tests](../../../sss_tests/test_reader_substep_switch_clock.py)
include swapped forks, missing time and overlapping waves.

```sh
out=docs/residual/reader-transfer/paired/substeps
(set -C
python -BS -m tools.residual.reader_substeps_switch_clock "$COUNT" --sources "$FIELD_49152" "${directories[@]}" > "$out/switch-clock-$COUNT.jsonl")
python -BS -m tools.residual.reader_substeps_switch_clock "$COUNT"
python -BS -m unittest sss_tests.test_reader_substep_switch_clock
```

### Cost of retaining the same groups at both milestones

Use the saved paired counts and the clock through exactly 16 waves
for equal composition exposure or 24 waves for equal total training.
The [paired audit](../../../tools/residual/reader_substeps_switch_pairs.py)
counts a fresh group once per seed if strict at both registered readings
of that fork. It reports rates per second of composition waves alone
and with the field prefix. A pass at both readings can include a loss
and recovery between them. These rates do not measure first acquisition.

```sh
python -BS -m tools.residual.reader_substeps_switch_pairs "$MATCH" --rates
```

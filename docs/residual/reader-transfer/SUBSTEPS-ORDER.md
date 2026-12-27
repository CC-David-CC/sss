# Did the order of two-read practice matter?

**Registered diagnostic.** See the [three frozen replays](paired/substeps/ORDER-REFERENCES.md)
for the original readers and the [single-read results](paired/substeps/ORDER-12288.md)
and [field results](paired/substeps/ORDER-24576.md) for the two new histories.
The [staged
comparison](paired/substeps/STAGED-PAIR.md) showed persistent
acquisition stalls for two packet readers. The first continuation
of 7612 also lost its strict BA successes. These observations
motivated this test. The reference readers and development panels
are known. All off-diagonal comparisons below are prospective.

Run only after the [registered continuations](SUBSTEPS-STALLS.md)
and the original matched controls. Keep the original 49,152
benchmark intact. This separate study changes neither the resource
plan nor the stopping rule.

## A within-parent change

Start each 30,451,712-parameter packet reader from its own verified
[24,576 field endpoint](paired/substeps/SELECTION.md). Keep the
model, AdamW moments and clock, RNG state, example identities,
minibatch partners and order within each minibatch unchanged.
Use the same AA, AB and BB composition practice with the Both
objective, FP32, batch eight and no BA practice. The only intervention
is **when** an intact minibatch is used.

A complete epoch has 288 batches. A reading occurs every 3,072
updates, sometimes partway through an epoch. Changing the random
seed alone could change which examples have appeared by that
reading. Instead split the stream at every epoch end and every
reading. Within each resulting window rotate the minibatches
left by zero, one third or two thirds of its length. All windows
have 96, 192 or 288 batches. The three phases have identical
exposure at every probe, including incomplete epochs. This tests
sensitivity to those two shifts. It cannot rule out other order
effects or isolate a single influential minibatch.

Use all three phases on each original parent. Phase zero uses
the already verified original histories. Compare each shifted
phase with zero on the **same parent**. These three parents
differ in their entire training history. Comparisons between them
do not isolate initialization.

## Separate initialization from earlier practice

Use the first listed seed, 7612, as the common order throughout
all stages. Its outcomes are already known. From scratch train
two additional prefixes with the original 7613 and 7614 initial
weights and the identical 7612 order for single reads and fields.
Verify each initial model hash against the original for its seed.
Require matching non-weight random state at the start of updates,
or mark initialization-only inference unavailable. Do not swap
learned weights into another model's optimizer. Continue each new
parent in all three phases of the same 7612 composition stream.

|Initial weights|Practice stream|Phases|Purpose|
|---|---|---|---|
|7612|7612|0, 1, 2|Shared reference|
|7613|7613|0, 1, 2|Original parent|
|7614|7614|0, 1, 2|Original parent|
|7613|7612|0, 1, 2|Common order|
|7614|7612|0, 1, 2|Common order|

The common-order grid crosses three initializations with three
timings. Holding phase fixed isolates initialization under that
schedule. The 7612 row is shared by both analyses and counts
once. The [schedule generator](../../../sss/suites/ascii_school/reader_substeps_order.py)
enumerates 15 histories, including three historical references.
Its [tests](../../../sss_tests/test_reader_substep_order.py)
check original order hashes, every partial epoch, prefix equality
and the absence of an initialization effect on the common stream.

## Measurements and limits

Follow [SUBSTEPS](SUBSTEPS.md) for the generator, oracle, stack,
restart and checkpoint checks, replay and fresh panels, losses,
teaching, probes, timing and all controls. Finish each 12,288-update
block for the cohort before the next, in generator order. Restore
the same prefix independently for each phase. Verify first steps
and boundary scores, register both seeds and phase in each receipt
and record complete order digests. Use 30 minutes and 400 MB
per block, with at most 28 new blocks across all prefixes and
continuations. Keep failed attempts and pending cells visible.
Finish every scheduled reader regardless of fit. No validation
or blind material enters the stream.

At 36,864 and 49,152 use the existing [stall and acquisition
criteria](SUBSTEPS-STALLS.md#when-to-investigate). The primary
within-parent estimates are each phase minus zero on fresh
familiar original stopped answers at 49,152, out of 1,728.
Show both-correct, gained, lost and neither by pairing the same
requests. Also report original practice fit out of 2,304, replay,
strict retention at both readings on each panel, omitted BA
separately, location and output, key and operation contrasts,
nuisance invariance, margins, earlier skill losses and supplied
loop performance. Keep positive solver, learned single reads,
shifted, blind, identity and constant controls and the original
gates. A stall clearing alone does not establish acquisition.

Show all nine common-order cell counts, row means, column means
and cell minus row mean minus column mean plus grand mean.
Use descriptive contrasts and ranges over all three initializations.
Do not count the phases as independent seeds. Charge training,
replay, probes, verification, saving and archive time, distinguishing
shared prefixes from marginal work. A change in optimizer state,
teaching or replay frequency belongs in a separate contrast.

```sh
python -BS -m unittest sss_tests.test_reader_substep_order
```

## Recovering the phase-zero reference

The historical group flags require all six views to pass. They cannot
identify which originals alone were correct. Before pairing, use the
[frozen replay](../../../sss_integration/reader_substeps_order_replay.py)
once per [pinned 49,152 checkpoint](../../../sss/suites/ascii_school/reader_substeps_extension.py).
This is a planned inference check with no optimizer updates. Use the
original runtime and a private stream on descriptor 8. Supply the
original report directory, checksum and size receipt, seed and a new
private output path outside Git.

```sh
python -Bu -m sss_integration.reader_substeps_order_replay "$PARENT" "$RECEIPT" "$SEED" "$NEW_PRIVATE_HITS" --source-fd 8
python -B -m unittest sss_integration.test_reader_substeps_order_replay
```

Require exact reproduction of every saved native composition score
on each development panel, including strict flags and controls. Compare
both generated tokens for every request across the two replay paths.
Check the final model and random states, then seal original correctness
bits in generator order with a checksum and owner-only permissions.
Charge replay time separately. If any check fails, leave the paired
counts unknown. The [tests](../../../sss_integration/test_reader_substeps_order_replay.py)
include a reader that passes individual requests but fails every group.

## Checking the shared stream

The [block list](../../../sss/suites/ascii_school/reader_substeps_order.py)
names each cell by initialization, stream, phase and endpoint.
It excludes the historical phase-zero runs. The first four blocks
build the two new prefixes. Every later block uses a pinned
original field checkpoint or the specified earlier block. All
three phases of a new parent share the very same field checkpoint.

The [initialization check](../../../sss_integration/reader_substeps_order.py)
creates the reader and empty optimizer from the initialization
seed. For a different stream, it then reproduces the random state
after the reference initialization, discarding the reference weights
and optimizer. Check CPU and accelerator generator hashes against
the original 7612 trajectory and require that the deterministic
updates preserve those hashes. A mismatch makes the initialization
contrast unavailable. Restoring an existing parent must restore
its own random state and optimizer as well as its weights.

The [CPU tests](../../../sss_integration/test_reader_substeps_order.py)
check all three full-size weight identities and the next random
draws for the two new prefixes. They do not validate accelerator
replay or measure the effect of order.

```sh
python -BS -m unittest sss_tests.test_reader_substep_order
python -B -m unittest sss_integration.test_reader_substeps_order sss_integration.test_reader_substeps_order_replay
```

## Reproduce a training block

The [order runner](../../../sss_integration/reader_substeps_order_train.py)
uses the original [update and assessment code](../../../sss_integration/reader_substeps_compare.py).
Supply a new private output directory, the two seed labels, the
phase and the total update count. The checkpoint sink on descriptor
7 must verify the saved stream. As in the original comparison, supply
two consecutive copies of the parent checkpoint on descriptor 8 for
the initial restore and rollback. Use the original report directory
and a verified archive receipt with the SHA-256 digest, byte length
and transfer time. Check each new receipt before continuing.

```sh
python -B -m unittest sss_integration.test_reader_substeps_order_train
python -Bu -m sss_integration.reader_substeps_order_train "$NEW" 7613 7612 0 12288 --checkpoint-fd 7
python -Bu -m sss_integration.reader_substeps_order_train "$NEXT" 7613 7612 0 24576 --checkpoint-fd 7 --source-fd 8 --parent "$NEW" --receipt "$SEAL" --pin "$SHA"
```

For later blocks use the [registered predecessor](../../../sss/suites/ascii_school/reader_substeps_order.py)
and the same continuation arguments. Only the two new 12,288
prefixes start without a parent. At 49,152 the extra inference
pass checks both generated tokens and saves original hits for the
within-parent comparison. Its duration is recorded separately
from training and ordinary assessment. These flags and all group
masks stay private. The [small restart tests](../../../sss_integration/test_reader_substeps_order_train.py)
compare model parameters, optimizer state and RNG against native
uninterrupted updates for a new prefix and a restored field parent.
They provide no full-size learning evidence.

## Audit a saved block

Use the [receipt checker](../../../tools/residual/reader_substeps_phase.py)
after each verified transfer. Use the frozen replay record for
the **stream** seed. Both common-order prefixes must match the
random generator states from 7612 even when their initial
parameters come from 7613 or 7614. Check each private replay
against its recorded digest before use. For public checks, supply
the same replay metadata with the private hits removed.

Use the original predecessor directory during reduction and its
checked aggregate during replay. Omit the entire parent option
for a fresh prefix. Always write a new report file.

```sh
python -BS -m tools.residual.reader_substeps_phase "$REPORT" "$REPLAY" --source "$NEW" --archive "$SEAL" --parent "$PARENT"
python -BS -m tools.residual.reader_substeps_phase "$REPORT" "$REPLAY_METADATA" --parent "$PARENT_REPORT"
python -BS -m unittest sss_tests.test_reader_substep_phase sss_tests.test_reader_substep_order
```

The checker rebuilds the exact batch order, checks the predecessor,
restart and measurement schedule and reconstructs adjacent turnover.
At 49,152 it also checks that original successes sum to stopped
answer totals and cover every strict hit. It exports a digest of
those flags. Aggregate replay checks consistency of the recorded
counts and identifiers. Independent verification of individual
successes still requires the private recordings. The [test
fixtures](../../../sss_tests/test_reader_substep_phase.py) use
artificial metadata with historical score shapes and provide no
evidence about new training.

## Pairing and time accounting

The [pair checks](../../../tools/residual/reader_substeps_order_pairs.py)
join each rotation to phase zero on the same 24,576 checkpoint.
Use `anchor` with both verified composition blocks. For historical
phase zero, also supply the corresponding replay receipt. Use
`reduce_pair` on private original-success flags from the two
49,152 readings in generator order. Require both flag digests,
including the digest from the historical replay where applicable.
For a newly trained phase zero, use its measured flags.

The resulting counts cover both correct, gained, lost and neither
for each panel and instruction family. Positive changes favor
the rotation. The public `rows` check requires agreement with
both published totals. It reports how many tables improved,
tied or regressed and the sample standard deviation of the
differences in correct requests per table. Tables contribute
36 familiar or 12 omitted requests each. These statistics describe
variation within the panel. They cannot establish replication
across independent readers. Use `common_grid` on the nine fresh
familiar counts for the common stream only.

The [turnover audit](../../../tools/residual/reader_substeps_order_turnover.py)
binds the full grid before the private reduction. Use the 49,152
aggregates and clocks in the public tree for `bind` and `check`.
For `reduce`, pass fifteen private sources in the exact order
of the manifest. The first three are historical replay files in
seed order. The rest are final block directories. Keep each
original run manifest and compressed per-step readings together.
The two output paths must be new. Only the paired counts and
their public identifiers belong in the report. The [fixture](../../../sss_tests/test_reader_substep_order_turnover.py)
checks a tie on every table with no correct request in common.

```sh
python -BS -m unittest sss_tests.test_reader_substep_order_turnover
python -BS -m tools.residual.reader_substeps_order_turnover bind "$BINDINGS"
python -BS -m tools.residual.reader_substeps_order_turnover reduce "$PAIRS" --manifest "$BINDINGS" --sources "${SOURCES[@]}"
python -BS -m tools.residual.reader_substeps_order_turnover check "$PAIRS"
```

The [cost audit](../../../tools/residual/reader_substeps_order_cost.py)
uses two timestamps for each block, taken before process launch
and after the final verified archive readback. Pass the private
logs in registration order through a complete cohort of 2, 4, 16
or 28 blocks. Each log needs those two UTC timestamps at nanosecond
resolution and a single verification line beginning with
`Verified`, the order block name, checkpoint digest and byte count,
then the relay duration. Charge each prefix once. Streamed saving
and receipt verification can overlap. Use their combined wall
clock when comparing rates. Keep preflight, independent audits
and failed attempts separate.

```sh
python -BS -m tools.residual.reader_substeps_order_cost "$NEW_CLOCKS" --logs "$FIRST" "$SECOND"
python -BS -m tools.residual.reader_substeps_order_cost "$NEW_CLOCKS"
python -BS -m unittest sss_tests.test_reader_substep_order_cost sss_tests.test_reader_substep_order_pairs
```

The [pair fixtures](../../../sss_tests/test_reader_substep_order_pairs.py)
include unchanged totals with different successes, broken parent
links and invalid within-table counts. The [clock fixtures](../../../sss_tests/test_reader_substep_order_cost.py)
check overlapping costs, reversed time and duplicate claims. The
fixtures do not measure any rotated training outcome.

## Reading the complete rotation grid

Use the [grid report](../../../tools/residual/reader_substeps_order_grid.py)
only after the [cost audit](../../../tools/residual/reader_substeps_order_cost.py)
has all 16 or 28 new blocks for the corresponding endpoint. It joins
the three historical runs to the twelve new histories, checks each
parent and requires the preceding clocks to remain unchanged. For
each phase, compare fresh stopped answers with phase zero on the same
field checkpoint. These marginal differences alone do not identify
which requests changed. At 49,152 use the separate paired audit above
for the intersections, gains and losses.

At 36,864 only one composition reading exists. Leave acquisition,
persistent stalls and sustained single-read loss open until 49,152.
Low V then flags fewer than half of the 1,152 strict single reads
at both composition boundaries, conditional on an earlier single-read
pass. The BA gate uses retained strict groups on both development
panels. A change in [auxiliary trace location](TRACE-VISIBILITY.md)
has a different interpretation from a change in native attention
or an answer.

Read the fresh `edits` and `flips` tables together. The first
counts requests correct on both the original and the edit.
The second counts any change in the two emitted positions,
including a change in the stop. A changed response can be
wrong twice. For a row shuffle or an equivalent path, an
unchanged wrong answer also fails the paired test.

In the two-read summaries each correct stopped response fixes
the first symbol as correct, and each stop-only success fixes
it as wrong. The remaining symbols are unresolved. The lower
bound counts exact answers and the upper bound adds every
missing stop. When all stops were correct, the two bounds
coincide. Neither a symbol-only flip count nor the intersection
of correct symbols across edits can be inferred in general.

The [tests](../../../sss_tests/test_reader_substep_order_grid.py)
copy historical scores to synthetic rotations to check that every
within-parent difference vanishes. Those fixtures supply no evidence
about the effect of changing practice order.

```sh
python -BS -m unittest sss_tests.test_reader_substep_order_grid
python -BS -m tools.residual.reader_substeps_order_grid 36864
python -BS -m tools.residual.reader_substeps_order_grid 49152
```

The [rotation chart](../../../tools/residual/reader_substeps_rotation_chart.py)
uses those same checked histories. Read the three rows in each block
against one field checkpoint. A positive fresh difference gives the net
change in correct responses including the stop. The row-location count
uses native attention ranks. Ranking both rows first does not establish
that the model used either payload. The [chart tests](../../../sss_tests/test_reader_substep_rotation_chart.py)
check denominators and both endpoints. To create a new figure and check
it byte for byte, use an unused output path and substitute `49152` for
`36864` at the second endpoint.

```sh
python -BS -m unittest sss_tests.test_reader_substep_rotation_chart
python -BS -m tools.residual.reader_substeps_rotation_chart 36864 "$FIGURE" --write
python -BS -m tools.residual.reader_substeps_rotation_chart 36864 "$FIGURE"
```

# Can the learner assemble two native reads?

The [external relay](paired/RELAY.md) exchanged independently learned
readers successfully when software issued the intermediate request.
The [576-update internal screen](paired/COMPOSE.md) failed even its
one-operation controls. In [7611](paired/CREDIT.md), targeting native
attention at the fourth block helped a packet reader on one operation.
Test the dependency directly. Can a model learn both operations in one
forward pass without having the intermediate key supplied to it?

This is an independent development branch. No reader is promoted from
a failed branch. Use the paired 30,451,712-parameter models with exact
gradients, original token layout, instruction positions, stop, shared
readout and eight blocks. Train each from scratch. Keep the full regular
table. No oracle, cache, generated intermediate symbol or auxiliary
head connects the two instructions at inference.

## Inputs, schedule and positive control

Use the [address replication](ADDRESS.md) practice and validation tables
and seeds 7612–7614. Reuse is deliberate. Compare to the same seed,
same table one-operation results and their controls at 2,304 updates.
These validation tables are development data. Never train on them.
Keep the 64 practice and 48 validation tables disjoint. Use the
[composition task](COMPOSE.md) and all four possible omitted programs.
Start with BA omitted, then AB, AA and BB. Keep AA and BB because
repeated operations allow shortcuts that disappear for mixed order.
Keep repeated edges even when both trace targets coincide.

For one fold, practice every key of the three included programs.
Use a fresh Python Random(seed) and sample a full permutation of
the canonical 2,304 queries on each of eight epochs. All conditions
share initial parameters, batch eight, schedule, FP32, AdamW and
1,843,200 input positions. Probe at 0, 96, 288, 576, 1,152, 1,728 and
2,304. Save exact state including optimizer, RNG, order, cursor and
model identity and verify split restart. Budget one hour and a 400 MB
checkpoint per arm. Complete every scheduled step.

The single-operation native-row arm of the address study is the
learned positive at matched steps and positions, with its shifted
and baseline negatives. Apply that gate separately for each learner
and seed. Failure precludes a mechanism claim on that learner. Keep
all failed cells regardless. Retain the separate address crossing
instead of using the best-performing single-operation hint.

## Gradient interventions

All cells include the final token and stop objective. Compute the
same two-step trace hint loss at all four stages and mean native
head probability on the support record. Sequence mass sums the four
field tokens and retains the non-record denominator. A packet read
uses its native row weight. Use the original 1e-12 log clamp. Add
0.125 times negative log attention mass for each targeted read.
Use block four for the first and block six for the second. Unless
explicitly disabled add 0.25 times the original trace loss. Shift
both locations as one pair by one example within each batch when
using shifted signals. Report the collisions per read and jointly.

| Arm | Trace | Block four | Block six |
|---|---|---|---|
| Answer | Off | None | None |
| Trace | Correct | None | None |
| Both | Correct | First | Second |
| Shift | Correct | Shifted first | Shifted second |
| First | Correct | First | None |
| Second | Correct | None | Second |
| Reversed | Correct | Second | First |
| Native only | Off | First | Second |

Use this order, alternating packet then sequence per arm, rotating by
one arm per seed within each fold. Run first the four paired arms
through Shift for BA, then the additional four arms on BA. These
are intermediate milestones. Report partial blocks explicitly if
capacity prevents completing all folds. Keep independent tests moving
if a gate fails. Distinguish differing supervision amounts in single
signal arms from the matched assignment control.

## Evidence and criteria

Use the existing permutation and scan oracles, full six-view groups,
key, first and second relation edits, alternate path and order controls.
A contrast may cross the omission boundary. Assign each group to
the program of its original. Show original accuracy separately so
an omitted-operation failure cannot be hidden. Each validation fold
has 1,728 familiar and 576 omitted groups. Each practice fold has
2,304 familiar and 768 omitted groups. Require the solver at 100%
and blind, shifted-table and constant at most 5% strict. Show first,
last, identity, fixed and reversed controls including cases where
they are valid. Compare AB versus BA on equal and different endpoints.
Report the first incorrect location, top row and mass for each request,
helper, free answer, stop, true margins and state changes by stage.
Check whether native location precedes output improvement and whether
gains persist when the requested path changes.

Primary outcome is complete omitted groups retained at 1,728 and
2,304 on validation. Give gains and losses, costs, time and positions
per retained group with nonzero denominator, fit and all other strata.
For each fold contrast Both with Shift, Trace and Answer. Require at
least five percentage points over all three, at least 90% retention,
working controls and the corresponding learned positive on each seed.
Estimate descriptive intervals as in address, resampling seeds and
tables in 2,000 crossed draws with seed 7612. Keep folds separate
and summarize only after all four are available. No confirmatory
claim after this search. A failure on every practice program is
under-acquisition. Failure only at the omitted order after strong
familiar performance motivates a changed order representation.
Failure under recoding or editing despite high original accuracy
motivates targeted evidence substitutions. A positive result still
requires a new independent confirmation and withdrawal of training help.

## Execution

[Fold and schedule](../../../sss/suites/ascii_school/reader_ordered.py) · [Learner and objectives](../../../sss_integration/reader_ordered.py) · [Assessment](../../../sss_integration/reader_compose_eval.py) · [Tests](../../../sss_integration/test_reader_ordered.py)

Use the address environment, one GPU per seed and a new directory for
each fold. Within each four-arm half rotate packet/sequence pairs by
one arm per successive seed. The two halves stay separate. Run
`rotation(seed)` in that order. Native and helper first misses count
block-four top locations on originals. Second misses require correct
first location and wrong block-six top location. Both means both
locations correct. Each group includes its final correct count.
These associations cannot establish causal use. Aggregate changed
inputs separately with the original [composition grader](COMPOSE.md).
The dedicated checkpoint descriptor is optional.

```sh
python -B -m unittest sss_integration.test_reader_ordered sss_integration.test_reader_compose
python -Bu -m sss_integration.reader_ordered "$ROOT/$fold/$seed/$cell" --seed "$seed" --fold "$fold" --cell "$cell" --device cuda
```

## Audit one omitted program at a time

[Reducer](../../../tools/residual/reader_ordered.py) · [Rotation, repeated edges and dependency counts](../../../sss_tests/test_reader_ordered.py)

Use eight rotations for the first BA comparison and 16 for the
complete fold. Retain each seed's 48 table counts of successes shared
by both final readings. Crossed draw totals have denominator 1,728
per fold. Each seed difference has denominator 576. Audit checks
the omitted program, training order, both shifted row collisions,
joint collisions and repeated-edge rate by interval. It also checks
the census of equal and changed answers under order reversal, the
path partitions against both top-location marginals and scored
answers, and the retained sum against turnover. This can reject
inconsistencies in aggregates. Recomputing intersections requires
the original readings. The printed control status covers the
software and input controls only. Report learned positives separately
using the same seeds from [address training](ADDRESS.md).

```sh
python -BS -m unittest sss_tests.test_reader_ordered sss_tests.test_reader_address_report sss_tests.test_reader_compose
python -BS -m tools.residual.reader_ordered "$OUT/BA8.jsonl" --fold BA --rounds 8 --source "$ROOT"
python -BS -m tools.residual.reader_ordered "$OUT/BA8.jsonl" --fold BA --rounds 8
```

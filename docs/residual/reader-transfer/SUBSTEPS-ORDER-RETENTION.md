# Which gains survive two more blocks of composition practice?

**Registered follow-up on development tables.** In the
[practice-order study](SUBSTEPS-ORDER.md), initialization 7612
on its own stream with a two-thirds rotation went from 6 to 428
correct BA originals on 576 fresh requests between 36,864 and
49,152 updates. Strict successes rose from 0 to 283. On validation
they rose from 0 to 274. The first reading is in the
[36,864 tables](paired/substeps/ORDER-36864-TABLES.md). The
49,152 checkpoint with SHA-256
`805a186fdce31933b44829d1b16d65cf8155c4547e56c04d85c490736ed694a2`
motivated this follow-up. Do not interpret a single rise as
sustained generalization.

We know the [three original histories through 73,728](paired/substeps/EXT-73728.md)
and some rotated scores through 49,152. The two later readings on
the twelve new histories are prospective. BA stays absent from
practice. No development case goes into an update. No blind bank
or additional confirmation panel is used.

## Keep the complete comparison

Finish and verify the original rotation grid and keep all
[post-fit continuations](SUBSTEPS-LAG.md) ahead of new training
here. Before launch bind the complete set of 49,152 checkpoints
to the checked reader identities, stream and phase. Exclude
no reader for low fit, regression or prior success.

|Initial weights|Practice stream|Historical phase|Phases to continue|
|---|---|---|---|
|7612|7612|0|1, 2|
|7613|7613|0|1, 2|
|7614|7614|0|1, 2|
|7613|7612|—|0, 1, 2|
|7614|7612|—|0, 1, 2|

Use the existing original phase-zero readings, masks and timings
without retraining them. The 7612 row occurs once. Complete every
new 61,440 block in the same order as the 49,152 cohort. Then
do the same at 73,728. Keep failures and attempt receipts. If
verification fails, leave that reading and any dependent contrast
pending. No stopping on loss or performance.

Resume each 30,451,712-parameter packet reader from its own full
state, including the AdamW clock and moments, random generators and
example cursor. Check the incoming model hash, exact batch-prefix
digest, predecessor scores, split restart and first two measured
updates. Compare the unrotated stream to the [original extension](../../../sss/suites/ascii_school/reader_substeps_extension.py).
Continue the existing shift through the remaining partial epoch.
Cut every window at each 3,072-update probe and each epoch end,
then rotate intact batches within it by zero, one or two thirds.
Verify exact exposure equality within each stream at every probe.
Keep the original FP32 stack, recomputation, Both objective,
eight examples per update, 100 positions per example, training
AA, AB and BB only. Preserve all limits including 30 minutes
and 400 MB per block and verified archive readback.

## Primary outcome

For each history, count the **same fresh BA groups** passing all
six views at 49,152, 61,440 and 73,728. Include the complete set
of 576 requests, including those never answered correctly.
Compare each rotation to phase zero from the same 24,576 parent.
Show both passing, rotation only, phase zero only and neither on
identical groups. Give the signed difference in successes and
percentage points. For the 48 paired tables report improved,
tied and worse, and sample standard deviation of the differences
in successful groups per table. Report validation independently
on its own 48 tables.

Separately, among groups passing at 49,152, show the number that
also passed both later readings, only the first, only the second
or neither. A zero starting count gives no conditional retention
rate. Preserve the 36,864 flags to distinguish newly gained hits
from earlier successes. Also show final-pair successes absent
at 49,152. Count a return after a loss separately from an
uninterrupted success. No interpolation between readings.

Use the original 90% retention gate on **both** development
panels at the last two readings for BA and familiar orders
separately. A reader can retain some of the initial rise while
failing this gate. Do not call a failure at a finite horizon
a permanent limitation.

## Distinguish transfer, forgetting and a shortcut

- Rebuild the four-reading strict histories from the original
  private masks in generator order. Verify every endpoint,
  membership count and adjacent intersection before releasing
  aggregate counts. Do this for practice tables, validation and
  fresh, separating familiar orders and BA. BA on practice
  tables is evaluation only.
- Preserve unassisted stopped answers, stop counts and bounds
  on first-symbol accuracy, first
  and second native locations, both locations with a correct
  answer, auxiliary traces and true-answer margins. Report
  both-correct counts and response flips for changed keys and
  operations, shuffled rows and equivalent paths. Retain edits
  crossing between familiar and omitted orders. Report bounds
  for unavailable intersections. Check single reads every
  3,072 updates and the full panels every 12,288.
- Keep positive solver and earlier learned single-read results,
  external two-call loops, shifted keys, blind, identity,
  constant, fixed and reversed controls. Report regressions
  in old skills separately from composition gains.
- Charge each new block once, including training, assessment,
  setup, restart and verified saving. Record wall time separately
  from overlapping save and transfer times. Show fresh strict
  gains, losses and retention per training and wall second.
  For the two new blocks combined also give primary surviving
  groups per elapsed second. This last rate conditions on
  earlier training. Keep historical costs separate.

Within a parent, only the timing of intact minibatches changes.
On the common stream, compare the three initializations at each
phase and show all nine scores with row and column means.
Summarize ranges across the three initializations. Do not count
phases or shared prefixes as independent replications.

## Check the schedule

The [continuation generator](../../../sss/suites/ascii_school/reader_substeps_order_retention.py)
replays all fifteen orders. Its training list contains only the
twelve new histories per milestone. The [tests](../../../sss_tests/test_reader_substep_order_retention.py)
check the partial epoch, original order through 49,152, every
probe and exact batch partners. These are schedule checks only.

```sh
python -BS -m unittest sss_tests.test_reader_substep_order_retention sss_tests.test_reader_substep_order
```

The [retention audit](../../../tools/residual/reader_substeps_order_survival.py)
uses a 16-bin histogram per history, panel and family. The four
bits indicate strict success in chronological order, starting with
36,864. Bins 0111 and 1111 together give the primary count. Pair
these successes in the original table and request order before
discarding the individual observations. Public checks can match
the four marginal totals and three adjacent intersections, but
cannot reconstruct all sixteen bins from those numbers. The
[small examples](../../../sss_tests/test_reader_substep_order_survival.py)
include equal adjacent totals with different persistence.

```sh
python -BS -m unittest sss_tests.test_reader_substep_order_survival
```

## Reproduce a continuation

Use the [registered checkpoint digests](../../../sss/suites/ascii_school/reader_substeps_order_pins.py)
for the twelve new histories. Each key gives the initialization,
practice stream and phase, in that order. Run the whole grid to
61,440 before starting 73,728. The [runner](../../../sss_integration/reader_substeps_order_retention.py)
reuses the original update and split-restart code. The original
training command still rejects endpoints beyond 49,152.

Supply the immediate predecessor's run directory, SHA-256 and
three-column receipt (digest, byte count, archive seconds).
Descriptor 8 supplies two consecutive copies of that checkpoint.
Descriptor 7 writes a new checkpoint to a verified sink. Keep
the incoming model, optimizer, random state and partial epoch.
The second block also checks its 49,152 ancestor. Use a new
directory for each attempt. Keep failed attempts separate.

```sh
python -B -m unittest sss_integration.test_reader_substeps_order_train
python -BS -m unittest sss_tests.test_reader_substep_order_extension
python -B -m sss_integration.reader_substeps_order_retention "$OUT" "$INIT" "$STREAM" "$PHASE" "$END" \
    --parent "$PRIOR" --pin "$DIGEST" --receipt "$RECEIPT" --source-fd 8 --checkpoint-fd 7
```

The [CPU fixture](../../../sss_integration/test_reader_substeps_order_train.py)
compares miniature split and uninterrupted runs, including AdamW
buffers and random state. A successful fixture cannot establish
full-size restart equivalence. Check the measured split and
checkpoint readback separately for each run.

For [aggregate verification](../../../tools/residual/reader_substeps_order_extension.py),
use the original reference for the practice stream. Reduction
takes the private predecessor directory. Replay takes the
preceding public aggregate. The [checks](../../../sss_tests/test_reader_substep_order_extension.py)
cover the binding to the original order and the registered
checkpoint.

```sh
python -BS -m tools.residual.reader_substeps_order_extension "$REPORT" "$REFERENCE" "$PRIOR" \
    --source "$OUT" --archive "$NEW_RECEIPT"
python -BS -m tools.residual.reader_substeps_order_extension "$REPORT" "$REFERENCE" "$PRIOR_REPORT"
```

## Reproduce the paired counts and elapsed costs

After all four readings, the [replay tool](../../../tools/residual/reader_substeps_order_replay.py)
binds the public native scores to each history. On the machine
holding the original runs, give `reduce` one `--sources` argument
per history in [grid order](../../../sss/suites/ascii_school/reader_substeps_order.py).
Each argument takes five directories in chronological order,
from the field parent at 24,576 to the endpoint at 73,728.
The field parent supplies the preceding group flags for checking
the first transition. Keep private flags and input paths local.

The [timing tool](../../../tools/residual/reader_substeps_order_time.py)
accepts 12 or 24 complete logs in continuation order. Use the first
12 for the interim check. The last command below requires all 24.
It reports how many groups stayed correct across three readings
per second spent in the two new blocks. Historical readers are
comparators and contribute no new runtime.

```sh
python -BS -m unittest sss_tests.test_reader_substep_order_replay sss_tests.test_reader_substep_order_time
python -BS -m tools.residual.reader_substeps_order_replay bind "$MANIFEST"
python -BS -m tools.residual.reader_substeps_order_replay reduce "$PAIRS" --manifest "$MANIFEST" "${SOURCE_ARGS[@]}"
python -BS -m tools.residual.reader_substeps_order_replay check "$PAIRS"
python -BS -m tools.residual.reader_substeps_order_time "$CLOCKS" --logs "${LOGS[@]}"
python -BS -m tools.residual.reader_substeps_order_time "$CLOCKS" --survival "$PAIRS"
```

## Reproduce the development panels

The [outcome audit](../../../tools/residual/reader_substeps_order_outcomes.py)
includes all 15 histories, with one row per reading, program family
and panel. Each `readings.csv` row separates the two native top
locations, their intersection, exact answers in that intersection
(`joint`) and exact answers elsewhere. The auxiliary trace ranks
are separate. `symbol_min` and `symbol_max` bound first-symbol
accuracy where stopping failed. `key_order_min` and
`key_order_max` bound the count correct on the original, changed
key and shuffled order together. For each edit, `both` requires
two exact answers. A response flip alone need not be correct.

The `skills.csv` rows measure field 26 every 3,072 updates. Empty
field 29 and 30 entries mean no reading at that probe. The
`controls.csv` rows include conflict selection and strict external
loops by field. The two gate columns require retained strict
groups on both development panels. Counts in `common.csv` share
the practice stream of 7612. The means average three phases
or three initializations. The low and high values span the
three initializations at a fixed phase.

At 73,728, `survival.csv` partitions 49,152 successes. The fraction
is blank for an empty starting set. `pairs.csv` compares the same
surviving groups between each rotation and phase zero. Dispersion
is the sample standard deviation across tables. `common_survival.csv`
uses three-reading successes in place of endpoint counts.

```sh
python -BS -m unittest sss_tests.test_reader_substep_order_outcomes
python -BS -m tools.residual.reader_substeps_order_outcomes 61440
python -BS -m tools.residual.reader_substeps_order_outcomes 73728 --pairs "$PAIRS"
```

Results remain pending until each full cohort is checked.
For the first export supply `--write --out` and a new directory.
Without `--write` the commands compare existing files byte for byte.

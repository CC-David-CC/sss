# Reproduce the practice row-order branches

Use the [registered design](SUBSTEPS-ROW-ORDER.md). Keep the
[original runs through 196,608](paired/substeps/LONGER-196608.md)
as the unchanged controls. The [existing exercise generator](../../../sss/suites/ascii_school/reader_substeps_row_order.py)
at `67d4265` fixes table permutations, batch identities and when the
changing branch first diverges. The changed branches have separate
reports, checkpoints and denominators. Neither branch supplies a
continuation for the original reader.

## Start from the common checkpoint

Follow the [longer study](SUBSTEPS-LONGER-REPLAY.md) through the
incoming checks at 147,456 for each of 7612, 7613 and 7614. Keep
the same source, device class, optimizer settings, restart test
and evaluation schedule. The only intervention is the order of whole
records in the practice inputs. Recompute the location and matching
targets from the presented rows. Preserve the original order of the
evaluation tables and their existing edits.

Run the four endpoints 159744, 172032, 184320 and 196608 in that
order. Within an endpoint keep both changed presentations for each
seed together. Alternate which arm runs first by seed and reverse
the order at the next endpoint. Use the exact [schedule and
checks](../../../tools/residual/reader_substeps_row_check.py).
Report the interim comparison at 172032. Complete all branches
regardless of that reading.

The [adapter](../../../sss_integration/reader_substeps_row_train.py)
takes one block per invocation. The command below assumes the
resource owner has supplied an exclusive guarded allocation with
two file descriptors. The source supplies the verified parent twice.
The sink must complete the original archive, checksum and readback
procedure before the new run is accepted.

```sh
python -B -m sss_integration.reader_substeps_row_train \
  "$ARM" "$NEW_DIR" "$SEED" "$END" \
  --parent "$PRIOR_DIR" --pin "$PRIOR_SHA256" --receipt "$PRIOR_RECEIPT" \
  --source-fd "$SOURCE_FD" --checkpoint-fd "$SINK_FD"
```

Use `fixed` or `varying`. At the first endpoint the parent is the
unmodified lag checkpoint. Thereafter it is the preceding endpoint
of that same arm. A block records both the original example stream
and its presentation manifest. Verify the incoming checkpoint and
its preceding chain, the prior model, optimizer and RNG restore,
boundary replay and split proof. The first two measured updates
must reproduce the proof. Require identical initial split model
hashes between arms within each seed. At later boundaries a
different arrangement can produce a different update.

## Preserve and verify results

```sh
python -BS -m tools.residual.reader_substeps_row_check \
  "$ARM" "$REPORT" "$PRIOR_REPORT" \
  --source "$NEW_DIR" --earlier "$PRIOR_DIR" --receipt "$NEW_RECEIPT"
python -BS -m tools.residual.reader_substeps_row_check \
  "$ARM" "$REPORT" "$PRIOR_REPORT"
```

The first command uses private memberships to count the same groups
at adjacent readings. It exports aggregates only. The second command
checks the resulting report against its predecessor. Compare methods
at equal updates and examples. Report the work of encoding and moving
the rearranged records as part of training time. Preserve gaps and
failed attempts. Do not charge the historical control as new work.

## Compare both new branches with the original

Use `END=172032` for the interim comparison and `END=196608` for
the final comparison. Place each aggregate beside the original
reports as `rows-SEED-ARM-STEP.json`. The [comparison](../../../tools/residual/reader_substeps_row_report.py)
checks the paired fork, branch membership and request stream. Its
consistency table appears only at the final reading. A tie at either
of the last two readings fails the sustained improvement test.

```sh
python -BS -m tools.residual.reader_substeps_row_report "$END" --write
python -BS -m tools.residual.reader_substeps_row_cost "$END" --logs "$LOGS"
python -BS -m tools.residual.reader_substeps_row_report "$END"
python -BS -m tools.residual.reader_substeps_row_cost "$END"
```

The [cost check](../../../tools/residual/reader_substeps_row_cost.py)
reads the accepted dispatch logs in schedule order from
`rows-SEED-ARM-STEP.log`. Keep the two UTC timestamps at nanosecond
precision around each verified run, including archive readback.
Preserve the retry suffix on the verification line. If the first
block retried, add `--first-attempt` with the original UTC start.
Only relative times and aggregate receipts enter the report.
Per-arm rates use successful wall intervals. The combined rate
also charges every intervening gap, including retries and other
work between blocks. Familiar and omitted rows share that clock
and those requests. Retention counts are transitions across adjacent
readings, so one group can contribute more than once.

## Local checks

```sh
python -BS -m unittest sss_tests.test_reader_substep_row_order \
  sss_tests.test_reader_substep_row_check sss_tests.test_reader_substep_row_report \
  sss_tests.test_reader_substep_row_cost
python -B -m unittest sss_integration.test_reader_substeps_row_order \
  sss_integration.test_reader_substeps_row_train
```

The miniature CPU fixture takes four actual minibatches at the
start of each changed block. It compares resumed updates with an
uninterrupted reference, including the optimizer and random state.
The full-stream tests cover the 96 remaining batches before the
first permutation change. Neither check is an accuracy measurement.

## Follow-up from six distinct checkpoints

For the [recovery study](SUBSTEPS-ROW-RECOVERY.md), keep the earlier
reports unchanged. Verify all three [original histories](paired/substeps/LONGER-245760.md)
and both [changed layouts](paired/substeps/ROW-196608.md) for every
seed. Use the same commands above for individual blocks. The first
input for each branch now has to match the corresponding 196,608
[checkpoint and model](../../../sss/suites/ascii_school/reader_substeps_row_recovery.py).
Keep the original batch cursor even though the presentation manifest
now names a separate protocol. Do not start a new epoch on resume.

List the 24 new invocations in order with

```sh
python -BS -c 'from tools.residual.reader_substeps_row_check import schedule
for seed, arm, end in schedule(recovery=True):
    print(seed, arm, end)'
```

Use the original examples, generation and evaluation procedure.
At each block only the last probe includes a full two-operation
assessment. The three earlier probes record single-read scores and
training intervals. Never substitute one of those for a missing
two-operation score. Recovery time can only be resolved to the
next complete reading, 12,288 updates apart.

For the aggregate commands above use `END=221184` for an interim
report and `END=245760` for the final one. Use only the recovery
logs for the cost calculation. The reports verify earlier blocks
but tabulate the four new endpoints separately and charge only
the new training runs. Each seed reuses one original history as
its control. Each final retained count is the intersection of strict
successes at 233,472 and 245,760. For each new history divide by
39,321,600 additional input positions and by the sum of that
history's four wall times. Keep the inclusive combined clock with
all gaps separate. The rates table sums consecutive transitions
and can count one group multiple times.

The [supplement](../../../tools/residual/reader_substeps_row_recovery.py)
reports returns to each reader's 184,320 level, later losses,
the four training intervals per block and the partition of failed
order pairs. The interim report leaves the final decision blank.
A fixed control getting worse can change the comparison without
returning the varying reader to its prior score.

```sh
python -BS -m unittest sss_tests.test_reader_substep_row_recovery \
  sss_tests.test_reader_substep_row_followup
D=docs/residual/reader-transfer/paired/substeps
python -BS -m tools.residual.reader_substeps_row_chart "$END" "$D/rows-$END/fresh.svg"
python -BS -m tools.residual.reader_substeps_row_chart "$END" "$D/rows-$END/fresh.svg" --check
```

## Did the same requests recover?

This additional [counting check](../../../tools/residual/reader_row_returns.py)
was proposed after inspecting the first recovery reading. It leaves the
registered comparison unchanged. For an endpoint at or after 208,896
count starts with three properties.

1. Both the original and the shuffled table gave a correct stopped
   answer at 184,320.
2. The pair failed at 196,608. Separate the
   [four kinds of failure](paired/substeps/ROW-LOSS.md).
3. Both views passed at **every** full reading from 208,896 through
   the endpoint. A new failure breaks this sequence, even after a
   return to the old total.

A row's lower bound subtracts the total number of misses at all
required successes from the size of the failed set, clipping at zero.
The upper bound takes the smallest count among the failed set and
each required success. A second range also requires both native row
rankings correct on the original at every successful reading. Both
events at a successful reading are subsets of correct originals.
Use that smaller population to bound their overlap before intersecting
across time. No rankings on the shuffled table are inferred.

These bounds reflect missing item identities. The original-error
row combines three categories. Do not
add bounds across categories. Use the same END as for the layout
report, after all histories for that milestone are present.

```sh
python -BS -m unittest sss_tests.test_reader_row_returns sss_tests.test_reader_row_first
python -BS -m tools.residual.reader_row_returns "$END"
```

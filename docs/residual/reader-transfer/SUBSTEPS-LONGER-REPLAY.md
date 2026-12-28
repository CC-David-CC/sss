# Reproducing the longer three-reader comparison

The [registered protocol](SUBSTEPS-LONGER.md) follows the
[147,456-update results](paired/substeps/LAG-147456.md).
It preserves the earlier outcome. Complete the separate
[rotation study](SUBSTEPS-ORDER-RETENTION.md) first. The longer
study starts from the three original unrotated readers.

## Check the starts

The [history pins](../../../sss/suites/ascii_school/reader_substeps_longer_pins.py)
cover 98,304 through 147,456 for each seed. The
[schedule](../../../sss/suites/ascii_school/reader_substeps_longer.py)
reconstructs the first 147,456 updates before extending the same
practice stream. Its [tests](../../../sss_tests/test_reader_substep_longer_plan.py)
check the old boundaries, the next partial epoch, the full budget
and rejected substitutions. The [CPU fixture](../../../sss_integration/test_reader_substeps_compare.py)
compares a miniature chain of split runs to uninterrupted updates
through the last block. This fixture cannot validate an actual
30M checkpoint.

```sh
python -BS -m unittest sss_tests.test_reader_substep_longer_plan sss_tests.test_reader_substep_longer
python -B -m unittest sss_integration.test_reader_substeps_compare.Comparison.test_longer_chain_against_uninterrupted_updates
```

## Run a continuation

At each boundary from 159,744 to 245,760 in increments of 12,288,
run seeds 7612, 7613 and 7614 in sequence. Start a fresh output
directory for each attempt. Use the [same training procedure](../../../sss_integration/reader_substeps_lag.py)
through the [new entry point](../../../sss_integration/reader_substeps_longer.py).
Read two consecutive copies of the same verified parent through
descriptor 8. Send descriptor 7 to a guarded checkpoint sink.
Both the parent and new receipts record the SHA-256 digest, byte
count and archive seconds. Verify the stored bytes independently
before continuing. Keep failed attempts and every clock.

```sh
python -Bu -m sss_integration.reader_substeps_longer "$OUT" "$SEED" "$END" \
  --parent "$PRIOR" --receipt "$PRIOR_RECEIPT" --pin "$PRIOR_SHA" \
  --source-fd 8 --checkpoint-fd 7
```

## Check each measurement

The [reducer](../../../tools/residual/reader_substeps_longer_check.py)
checks the incoming report and immediate private predecessor.
Use the original `lag-SEED-147456.json` for the first parent
report, then `longer-SEED-END.json` from the preceding block.
Keep the question flags and raw training records private.

```sh
DIR=docs/residual/reader-transfer/paired/substeps
REPORT="$DIR/longer-$SEED-$END.json"
python -BS -m tools.residual.reader_substeps_longer_check "$REPORT" "$PRIOR_REPORT" \
  --source "$OUT" --earlier "$PRIOR" --receipt "$NEW_RECEIPT"
python -BS -m tools.residual.reader_substeps_longer_check "$REPORT" "$PRIOR_REPORT"
```

Once all three histories reach a milestone, use the
[aggregate analysis](../../../tools/residual/reader_substeps_longer.py)
at that boundary. Run with `--write` only for a first export.
Omit it to compare the saved tables byte for byte. The two
milestones require their own completed cohorts.

```sh
python -BS -m tools.residual.reader_substeps_longer 196608
python -BS -m tools.residual.reader_substeps_longer 245760
```

## Account for interruptions

The [clock audit](../../../tools/residual/reader_substeps_longer_cost.py)
uses the successful launch logs in registered order. Each log named
`longer-SEED-END.log` contains two UTC timestamps and one verified
receipt. An accepted retry keeps its attempt suffix in the receipt.
The audit checks the archive digest and size, transfer duration,
training duration, measured runtime and peak allocation against the
corresponding aggregate. It rejects overlapping clocks.

Wall time for one accepted attempt runs from dispatch through
verification on the training host. The prior gap measures the time
from the preceding verified endpoint to this dispatch. It includes
intervening checks, delays and any failed attempt, even if that
attempt produced no endpoint. The rate denominator sums these
nonoverlapping intervals, starting at the first accepted dispatch.
It excludes earlier training, initial preparation and work after
the final verification. Do not add transfer or failed-attempt time
again. Report the cause and last checked step of each interruption
separately.

Only verified blocks contribute training examples. For each family
the numerator counts fresh six-view groups retained, gained or lost
at successive readings. A group can contribute at multiple boundaries.
Rates describe this serial schedule and include the cost of all
three readers. They do not estimate independent successes.

Use `--logs` only for the first export to a new path. The public
clock records contain durations and gaps, without machine paths or
absolute timestamps. Run the [tests](../../../sss_tests/test_reader_substep_longer_cost.py)
and check either completed horizon with its own records.

```sh
python -BS -m unittest sss_tests.test_reader_substep_longer_cost
python -BS -m tools.residual.reader_substeps_longer_cost "$END" "$CLOCKS" --logs "$LOG_DIR"
python -BS -m tools.residual.reader_substeps_longer_cost "$END" "$CLOCKS"
```

# Replay and verify SUSTAIN

Use the [fixed experiment](SUBSTEPS-SUSTAIN.md) and revision
`c914972`. The [earlier check](SUBSTEPS-PREVENTION-REPLAY.md)
explains the inherited single-read models. The [history analysis](SUBSTEPS-SUSTAIN-TIMELINE.md)
compares the same starts within each reader. This page describes
execution and verification only.

## Rebuild the streams

Run from the repository root. The standard-library checks include
independent table lookups, the practice-only graph split, binary
membership alignment and a complete fictional report.

~~~sh
python3 -BS -m unittest sss_tests.test_reader_sustain sss_tests.test_reader_sustain_join sss_tests.test_reader_sustain_verify
~~~

The [generator](../../../sss/suites/ascii_school/reader_sustain.py)
binds the three sets of composition draws and six reminder banks
to ordered digests. The field bank includes the target for each
prompt and the stop. Each of 32 cycles uses one row order. Cycle
numbers start at zero. Cycle 1 and the even cycles from 2 through 30
use the second order. All other cycles use the first. The opening
and closing 16 batches match the first window of the short study.

With PyTorch installed, also run the practice-only adapter tests.

~~~sh
python -B -m unittest sss_tests.test_reader_sustain_probe sss_tests.test_reader_sustain_torch
~~~

## One arm at a time per reader

Each column is a separate reader with its own immutable input.
Restore that input for each wave. Verify the sealed checkpoint,
archive receipt, metadata and execution stack each time.

|Wave|7612|7613|7614|
|---|---|---|---|
|0|sham|target|swap|
|1|target|swap|sham|
|2|swap|sham|target|

Use the following payload only within the existing resource guard.
Set SEED and WAVE from the table. PARENT is the verified run directory,
SNAPSHOT the corresponding read-only checkpoint, and OUT a new
owner-only directory in temporary memory. Keep outputs separate
for every attempt. Charge elapsed time including startup, checks
and interruptions.

~~~sh
set -euC
umask 077
D=docs/residual/reader-transfer/paired/substeps
timeout -k 5 1630 python -Bu -m sss_integration.reader_sustain \
  "$D" "$SEED" "$WAVE" "$PARENT" "$OUT/bits" --source-fd 3 \
  3<"$SNAPSHOT" >"$OUT/aggregate.json" 2>"$OUT/errors"
python3 -BS -m tools.residual.reader_sustain "$SEED" "$OUT/aggregate.json"
~~~

The [adapter](../../../sss_integration/reader_sustain.py) verifies
an uninterrupted versus restored two-step update for the assigned
condition. It reloads the field checkpoint after the test. The
measured second update has to match that model. The initial 16
updates must reproduce the corresponding short arm, including its
losses, gradient norms before clipping and model digests. The
scale gives the single clip factor. Later intervals
retain means, counts and a digest after individual event checks.
The sham also checks composition updates through +128. Ignored
field losses after +16 may change as the draws diverge.

The [probe](../../../sss_integration/reader_sustain_probe.py)
uses 32 requests per forward batch. For each panel it scores the
same 96 starts for all four combined programs, including every
edit. It reuses identical requests across views. There are 60
single-read forward batches and 48 combined forward batches per
panel. Familiar practice fit adds 18 forward batches per reading.
The two panels and practice together cost 234 batches per reading,
3,744 per arm. The solver and fixed shortcuts use no network calls.

## Verify the comparison

Only after all three arms for one seed pass their own checks,
verify their original digests and use their separate W0, W1 and W2
directories on the training host. Bind each file to its own wave.
Use absolute directory names without symbolic links or parent
components. Use a fresh REPORT file for the public aggregate candidate.

~~~sh
set -euC
python3 -BS -m tools.residual.reader_sustain "$SEED" \
  "$W0/aggregate.json" "$W1/aggregate.json" "$W2/aggregate.json" >"$REPORT"
python3 -BS -m tools.residual.reader_sustain "$SEED" "$REPORT" --public
~~~

Each private bits file is exactly 36,864 bytes. It holds one
zero or one per reading, panel, metric and start, in that order.
The [join](../../../tools/residual/reader_sustain_join.py) checks
the binding to seed, condition, input digests and ordering. It
requires identical initial membership across arms and checks both
calls on the same start before counting a path. It intersects
native and external successes before counting their shared
histories. Keep the binary records local. The joined report
contains only aggregates and provenance.

The [verifier](../../../tools/residual/reader_sustain.py) can check
the public aggregate without access to the binary files. It checks
the registered inputs and earlier observations, measured counts,
joint runs, edit bounds, costs and consistency across tables. The
public totals do not reconstruct the original memberships or prove
that every possible rearrangement of individual outcomes is excluded.

## Check practice, controls and edits

With all three reports present, regenerate both tables on demand.
The [control scorer](../../../tools/residual/reader_sustain_controls.py)
verifies the reports first. The [tests](../../../sss_tests/test_reader_sustain_controls.py)
use fictional counts.

~~~sh
python3 -BS -m unittest sss_tests.test_reader_sustain_controls
python3 -BS -m tools.residual.reader_sustain_controls scores
python3 -BS -m tools.residual.reader_sustain_controls edits
~~~

The 1,152 score rows each cover 96 starts on one program and
panel. The practice count uses 96 original questions on practice
tables. It repeats across development panels and stays blank for
BA. Symbol only and stop only exclude exact responses. A correct
stop after a wrong symbol goes in stop only. The two row ranks and
the two trace predictions are separate diagnostic counts. If both
rows rank first on R originals and E originals have the right
stopped answer, the number with both rows right and the answer
wrong lies between max(0, R − E) and min(R, 96 − E). These bounds
require no assumption about the overlap.

Control columns count six-view successes. Subtract the strongest
fixed shortcut on the same program and panel from the combined
prompt score and separately from the external path score. A tie
fails the strict advantage test. The shortcuts always emit a
stopped answer. A path also requires a correct stopped intermediate,
so this comparison is more demanding of the external reader.
Inspect the solver, both margins and the absolute counts together.

Each of the 5,760 edit rows pairs an original with one other view.
For native answers, a flip means any change in the two-token
response. For a change in the key or either instruction, expected
behavior is a flip. For reordering or an alternative route to the
same intermediate it is an unchanged answer. Behavior alone
excludes pairs with both responses correct. An unchanged wrong
answer can pass this behavior check. The [external decomposition](../../../tools/residual/reader_prevention_pairs.py)
counts rejected calls separately and compares final responses only
when both calls were admitted. Supplied keys, vocabulary restrictions
and toggled requests are diagnostics. They never count as free paths.

## Limit of the late rise test

The [short study](paired/substeps/PREVENTION.md) already measures
the starting point. On strict external BA paths the three readers
start at 96/96 each on fresh tables and 92, 96 and 96 of 96 on
validation, in seed order. A strict increase above the prior high
in **all six** comparisons is therefore impossible for that
interface. Keep the registered result visible. It cannot rule out
[later recovery](SUBSTEPS-SUSTAIN-RECOVERY.md) of paths lost after the switch. Check the combined
BA prompt separately.

# Checking the timing of single-read practice

The [registered comparison](SUBSTEPS-PREVENTION.md) holds the optimizer
history, composition examples and update count fixed. One condition
changes the gradient at steps 1–16 and another at steps 17–32.
A matched active control changes which single operation must emit
a key. The sham condition computes the additional losses but always
discards their gradients.

## Regenerate the inputs

Use revision `fcfdd17` or the matching [schedule](../../../sss/suites/ascii_school/reader_prevention.py),
[verifier](../../../tools/residual/reader_prevention.py) and
[adapter](../../../sss_integration/reader_prevention.py).
From the repository root run the standard-library checks.

~~~sh
python3 -BS -m unittest sss_tests.test_reader_prevention sss_tests.test_reader_prevention_verify
python3 -BS -m unittest sss_tests.test_reader_prevention_timeline sss_tests.test_reader_prevention_figure
~~~

The [practice checks](../../../sss_tests/test_reader_prevention.py)
read the answer directly from each table. They check every target,
the A and B table split and both prompts for each seed. Each of
the 24 possible field answers occurs five or six times in a window
of 128 extra examples. The six digests in `FIELD_PINS` bind the
ordered inputs and targets to the original practice tables.
Window two repeats window one. No B and A reminders share a table.
The separate composition stream still uses all 64 practice tables.

To check the training path with PyTorch, run the
[small practice tests](../../../sss_tests/test_reader_prevention_torch.py).
These supply both probe slots from practice only. They compare the
shared update with separate backward passes and one clip, verify
the first 16 delayed steps against sham and require the paths to
diverge at activation in the fixture.

~~~sh
python -B -m unittest sss_tests.test_reader_prevention_torch
~~~

## Replay a reader

Use the same verified 49,152-update field parent, sealed input
descriptor and runtime as the [AdamW replay](SUBSTEPS-COAST-REPLAY.md).
Run once per seed 7612, 7613 and 7614 inside the existing guard
with a fresh private output directory. Keep the 840-second inner
timeout and 900-second attempt limit. The example shows the payload
and the separate readback check.

~~~sh
set -euC
D=docs/residual/reader-transfer/paired/substeps
out="$PRIVATE/prevention-$SEED.json"
timeout -k 5 840 python -Bu -m sss_integration.reader_prevention \
  "$D" "$SEED" "$PARENT" --source-fd 3 3<"$SNAPSHOT" >"$out"
python3 -BS -m tools.residual.reader_prevention "$out" --root "$D"
~~~

Every fork reloads the original model, AdamW and RNG state. Compare
sham against the five [answer-only readings](paired/substeps/SIGNAL.md)
and all 128 original update records. Inserting +16, +48 and +64
changes which readings are adjacent. The adapter therefore recounts
the original intervals in memory for the anchor check. The main
timeline always reports the new, shorter intervals.

A field loss is present for the first 32 steps, even in sham.
Only `applied` tells whether that gradient entered the step.
The logged preclip norm covers the gradients that entered the step.
Compare the prefix model digests of sham and both delayed arms
at every step through +16. Require identical new observations
through that reading. Use the [timeline checks](SUBSTEPS-PREVENTION-TIMELINE.md)
for the 70 success histories, 1,120 same-time comparisons and 84
equal-lag comparisons per reader. A history counts success on the
same starts at repeated readings. The raw per-start masks stay in
memory. Public totals cannot reconstruct individual predictions.

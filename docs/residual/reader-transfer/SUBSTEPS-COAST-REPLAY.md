# Replaying the AdamW controls

Use the [six registered conditions](SUBSTEPS-COAST.md) for seeds
7612, 7613 and 7614. The [earlier answer-only runs](paired/substeps/SIGNAL.md)
supply the reference for each seed. The new comparison asks how
much of the early change could occur without applying new gradients.
All panels here are development panels.

## Public checks without weights

From the repository root at `ff333a2`, the following tests check
the identities of all three reference files, reconstruct the
practice order, verify the registered clocks and exercise the
[verifier](../../../tools/residual/reader_coast.py) on synthetic
records with and without deliberate errors.

~~~sh
python3 -BS -m unittest sss_tests.test_reader_coast sss_tests.test_reader_coast_verify
python3 -BS -m unittest sss_tests.test_reader_coast_contrasts sss_tests.test_reader_coast_figure
~~~

The [schedule](../../../sss/suites/ascii_school/reader_coast.py)
uses the [same draws as SIGNAL](SUBSTEPS-SIGNAL-REPLAY.md).
Regenerate 128 groups of eight from the original 2,304 practice
requests. For each group keep the exact seed-specific order, including
all repeated positions and coincidences. Only AA, AB and BB occur.
Within one seed these are six exposures to the same prefix under
different conditions, never six independent seeds.

The optional [practice tests](../../../sss_tests/test_reader_coast_torch.py)
compare three steps against scalar AdamW equations, reject absent
gradients and check 128 repeated float32 decay products. They use a
small reader to check the [intervention](../../../sss_integration/reader_coast_step.py)
against an uninterrupted answer-only path, including rollback and
deliberately changed order and restart identities.

~~~sh
python -B -m unittest sss_tests.test_reader_coast_torch
~~~

## Replay with a sealed field parent

Use the [adapter](../../../sss_integration/reader_coast.py) at
`5c2f462` for the original measurement. Each seed requires its own
verified 49,152-update field weights, AdamW and random states in
`SNAPSHOT`, plus the original `run.json`, `ready`, `archive.ok`
and `aggregate.checked` in `PARENT`. Use the existing resource
guard with one visible device, float32, deterministic PyTorch
2.7.1+cu118 and `CUBLAS_WORKSPACE_CONFIG=:4096:8`. The commands
below describe the payload inside the 900-second cap. Use a fresh
private output directory and set `SEED` to the matching reader.
Verify the source and output digests on readback. Retain incomplete
attempts separately.

~~~sh
set -euC
D=docs/residual/reader-transfer/paired/substeps
out="$PRIVATE/coast-$SEED.json"
timeout -k 5 840 python -Bu -m sss_integration.reader_coast \
  "$D" "$SEED" "$PARENT" --source-fd 3 3<"$SNAPSHOT" >"$out"
python3 -BS -m tools.residual.reader_coast "$out" --root "$D"
~~~

No weights are written. Within each seed, the adapter checks
the answer-only restart in memory at +1 through +2. It then
reloads the parent before **each** condition. Each reading
checks the model, random states and optimizer before and after
assessment. The answer-only anchor must reproduce the historical
update records and five observations. A model digest identifies
the weights, while the separate RNG digests identify random states.
The reference files do not give a historical optimizer digest for
every batch.

The [paired analysis](SUBSTEPS-COAST-CONTRASTS.md) checks
1,050 comparisons per seed. Public totals allow checks of matching
marginals and bounds. Recounting exactly which starts changed
requires replay because the individual flags stay in memory.
Read the optimizer clock alongside the exposure count. At +128,
frozen still has step 49,152, reset has step 128 and the four other
conditions have step 49,280. The recorded norm and clip factor
describe the gradient computed before intervention. Only answer,
no_first and reset apply it. Report movement from the parent and
the actual correct paths separately.

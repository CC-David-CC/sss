# Replaying the first 128 composition updates

The [experiment](SUBSTEPS-SIGNAL.md) has three independent starts
and five matched forks per start. Each reader gets the same first
128 composition batches under each loss. Within one seed the five
forks share a starting point and **do not count as five replications**.

## Rebuild the draws and check the controls

From the repository root, these checks use the standard library.
The [schedule](../../../sss/suites/ascii_school/reader_signal.py)
rebuilds the [composition bank](../../../sss/suites/ascii_school/reader_compose.py)
from the [original tables](../../../sss/suites/ascii_school/reader_substeps.py).
It verifies the ordered inputs and all parent and child bindings.

```sh
python3 -BS -m unittest sss_tests.test_reader_signal sss_tests.test_reader_signal_verify
```

The tests independently draw a seeded permutation of 2,304 practice
indices and match its first 1,024 entries against the stored design.
Rolling each group of eight by one preserves these counts out of
1,024. First and second are **record positions**. A coincident
position need not refer to the same content on different tables.
Repeat counts requests whose own two locations coincide.

|Seed|Same answer|First|Second|Both|Repeat|
|---:|---:|---:|---:|---:|---:|
|7612|84|32|51|0|58|
|7613|95|46|48|2|61|
|7614|76|46|37|3|60|

No labels were removed or redrawn. Shift changes only the route
labels. The [practice tests](../../../sss_tests/test_reader_signal_torch.py)
also check uninterrupted updates against restored forks, a
reversed batch order, generated stop inputs and random-state drift.

```sh
python -B -m unittest sss_tests.test_reader_signal_torch sss_tests.test_reader_switch_probe
```

## Rerun from original sealed inputs

The [adapter](../../../sss_integration/reader_signal.py) at
`ea6bc33` requires the verified 49,152 field checkpoint,
its original receipt directory and the [earlier replay](paired/substeps/SWITCH-EARLY.md)
aggregates. The 52,224 child verifies the history through the
published records. Its parameters never enter a fork. Reproducing
the updates requires the original weights. Aggregate results
alone support the arithmetic checks below.

Run once per seed in 7612, 7613 and 7614 under the original
resource guard with one visible device, deterministic PyTorch
2.7.1+cu118, float32 and `CUBLAS_WORKSPACE_CONFIG=:4096:8`.
Set `SEED`, `PARENT`, `SNAPSHOT` and a fresh `PRIVATE` directory
for each invocation. The parent directory must contain the original
`run.json`, `ready`, `archive.ok` and `aggregate.checked`.
The commands show the payload inside the 900-second attempt limit.

```sh
set -euC
D=docs/residual/reader-transfer/paired/substeps
out="$PRIVATE/signal-$SEED.json"
timeout -k 5 840 python -Bu -m sss_integration.reader_signal \
  "$D" "$SEED" "$PARENT" --source-fd 3 3<"$SNAPSHOT" >"$out"
python3 -BS -m tools.residual.reader_signal "$out" --root "$D"
```

Keep failed attempts separately. An interrupted aggregate is
incomplete. Verify input and result digests before and after
readback. The only model input stream is read-only. Split testing
uses memory, and each fork restores a separate copy of the original
AdamW state. Probes reuse outputs only for assessment.

## Check a completed aggregate

The [verifier](../../../tools/residual/reader_signal.py) requires
the exact five anchor scores and model digests on the reference
fork. It checks all 640 updates against the regenerated coincidence
counts and checks the clipping factor computed from each reported
norm. The [probe](../../../sss_integration/reader_signal_probe.py)
keeps the individual success flags in memory to derive 700 paired
counts per seed. Public checks can verify marginal and intersection
constraints. Recounting individual paired transitions requires
rerunning the instrumented forks.

Use the [comparison instructions](SUBSTEPS-SIGNAL-CONTRASTS.md)
at `d4b48de` or later for the six tables and both panels. Inspect
native AA, AB and BB acquisition alongside the two-call BA path
and strict counts. Free BA here always involves an external caller.
No combined BA prompt enters native scoring.

# Replaying the frozen key comparison

Follow the [registered comparison](SUBSTEPS-KEY-RANK.md) with all six
[locked identities](../../../sss/suites/ascii_school/reader_key_rank.py).
The three field readers come first, followed by their own children
after composition practice. Keep the same order on validation and
fresh. Do not substitute the other switch at the same update number.

## On the assessment host

The [replay adapter](../../../sss_integration/reader_key_replay.py)
at `4047a1c` reads a single verified checkpoint and the corresponding
original run folder. That folder includes the unchanged manifest,
ready and archive receipts and the original checked aggregate.
Use the original deterministic FP32 runtime with one visible GPU
and the same resource checks as the source study. Use a fresh
private directory and exclusive output per index, zero through five.

```sh
D=docs/residual/reader-transfer/paired/substeps
mkdir "$PRIVATE/reader-$INDEX"
python -B -m sss_integration.reader_key_replay "$FOLDER" "$D" "$INDEX" \
  --source-fd 3 3<"$SNAPSHOT" >"$PRIVATE/reader-$INDEX/private.json"
```

Keep the private output on the assessment host. Check its digest
before and after reduction. Require unchanged model and source
identities and full native replay. Failures or missing cells block
the complete comparison. Never use evaluation outputs for practice.

## Building and checking the tables

The [verifier](../../../tools/residual/reader_key_verify.py)
checks counts against free calls and recomputes every within-reader
path intersection from the aligned private flags. The [exporter](../../../tools/residual/reader_key_tables.py)
also joins parent to child by seed, program, first-call method,
panel and start. Use an empty output folder. The second command
rechecks the export against the private data.

```sh
python -BS -m tools.residual.reader_key_tables "$OUT" --source "$PRIVATE" --write
python -BS -m tools.residual.reader_key_tables "$OUT" --source "$PRIVATE"
```

The following checks operate on aggregate data only. They check
the timing fields, both source histories, all saved totals and
transition arithmetic and reproduce the CSVs byte for byte. Exact
membership across the switch requires the private replay.
The [unit tests](../../../sss_tests/test_reader_key_tables.py)
include equal totals with no individual success retained.

```sh
python -BS -m unittest sss_tests.test_reader_key_rank sss_tests.test_reader_key_verify sss_tests.test_reader_key_tables
python -BS -m tools.residual.reader_key_tables "$OUT"
```

## Reading the columns

* **decoding** counts key identity before and after requiring a
  regenerated stop. The conflict columns compare the destination
  symbol and the key on requests where they differ. **controls**
  applies the two count comparisons and the location test separately.
* **calls** distinguishes a correct first response, a correct final
  response, both and a complete six-view path. The strict column
  alone scores finals. For a path use `path_strict`. Edit columns
  distinguish correct final pairs, complete path pairs and flips.
  Flips among accepted pairs exclude cases with an invalid handoff.
* **utility** requires the restricted Self caller to beat each
  comparator on both complete originals and complete groups.
  Each delta subtracts the strongest comparator for that measure.
* **joint** uses four bits in the order correct first rank, correct
  restricted key, stop, correct independent second answer at the
  predicted key. The fourth bit is measured even if the stop fails.
  Only cells 0111 and 1111 complete a path.
* **pairs** compares callers at fixed weights. **retention** compares
  the same caller before and after the switch. The latter contains
  480 intersections across three seeds, two panels, four programs,
  ten callers and two path criteria.
* **timing** measures work in each replay. Source staging and external
  verification are separate. The caller reuses an exhaustive census.
  These times do not estimate latency per request.

## Separating first and second failures

This [descriptive breakdown](../../../tools/residual/reader_key_components.py)
uses the same starts and adds no pass criterion. It compares a stopped
first answer with an independent second value call given the true key.
When the first call is correct, that second call is exactly the one
used by the caller. The count where both succeed is therefore the
complete original path count. Subtract it from the two marginal counts
to obtain the two cases with just one success. The remaining starts
fail both components. A correct final response after an incorrect
first result cannot establish success at the true key.

The [tests](../../../sss_tests/test_reader_key_components.py) check that
every complete path also passes with the true key supplied to the
second call, including on edits. A correct full-vocabulary path must
survive restricting the key alphabet, and opposite handoffs cannot
both be correct. The figure shows BA with the reader's own first
attention and the restricted decoder. The table includes all four
programs and eight callers that use the first response.

After checking the tables above, run the following from the same tree.
The first export creates two new files. The last command compares
both to the checked summary.

```sh
python -BS -m unittest sss_tests.test_reader_key_components
python -BS -m tools.residual.reader_key_components "$OUT" --write
python -BS -m tools.residual.reader_key_components "$OUT"
```

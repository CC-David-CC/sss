# Can the reader choose both records to rewrite?

The first [selective rewrite](paired/REFRESH.md) recovered the row
reader with one predicted location, while Repeat needed the oracle
current and previous locations together. Test whether the helper
trained to identify evidence can supply both addresses on fresh
requests. Compare it with the model's native attention. Keep all
four frozen packet readers including both failures. This tests
assisted memory reuse. The writer receives an external command to
rewrite and the two request headers are available.

## New development panel

Use 48 new validation families at indices 249000–249047, rejecting
topology collisions with the address and composition screens, the
original structured teaching panels, recovery practice and validation,
and each other including edits. Use the first permissible attempt
within 100. Apply the [crossing](CROSSING.md) construction with
codebooks at the same new indices. Use both orders, both payload
dictionaries and both directions for key and relation changes. Require
every original placement twice, answer four times and relation 24
times. Keep all 16 calls per family together. No protected data.

## Selection

Generate both sets of addresses in one ordinary forward on the
original request and the old writer's request, each on its own table.
Compare block-four native top mass with the final auxiliary location
logit. The latter was trained on practice only. All predicted policies
use just these scores. First choose the current top. Then choose the
previous top excluding that index. Break ties by lowest index. Count
raw collisions, each correct top, both correct ordered and unordered,
and complete location families. No correct location or value is an
input to these policies. The previous request is available even if
its value will be discarded.

Recompute selected records with the current request as in
[refresh](REFRESH.md). For each selector compare current alone,
both, and current plus an offset of the selected second address.
Increment the latter cyclically, skipping the selected first. Include
both chosen records with the stale header as a wiring check. Separately
measure true current alone, true current and previous, true current
and unrelated third, free, all stale and all recomputed. Only the
three true-location interventions can use the support oracle.
Selection and the extra writes cost time. Match writes exactly for
the offset comparisons. Preserve raw generation through stop.

## Decision rules

Require scan 48 and source, blind, constant and shifted controls
at most two complete families. Require exact full and stale-header
replay and identical checkpoint and frozen weight identities before
and after. Require free and recomputed at least 44 for interpretation.
Show both correct, flips, invariance, margins, gains and regressions
and 2,000 paired family draws using crossing settings.

* Primary on Repeat is the helper pair. Require at least 44/48 and
  an advantage of three groups with positive lower limit over each
  of stale, helper single and helper offset. Require the same oracle
  pair advantage over true single and true plus unrelated. Report the
  identical native comparison and direct difference between selectors.
* On Row test the previous one-record finding independently. Require
  at least 44/48 with native single and the same advantage against
  stale and native single shifted one row cyclically. Test the
  helper single with its own shift too. Give the secondary two-record
  results even at ceiling.
* Report both checks on the two previously ineligible controls.
  Failures remain failures. No pooling across readers or selecting
  the best block. The selectors share the same trained network.
  Differences cannot identify a training effect.

Use CPU deterministic FP32 PyTorch 2.7.1+cu118, two threads per
reader, batch eight, at most 45 minutes and 4 MB of aggregate output
per endpoint. Record identity checks, preparation, selection, arm
times and total time. This is a development replication and an
exploratory mechanism test, with no deployment or speed claim.

## Execution

[Generator](../../../sss/suites/ascii_school/reader_retarget.py) ·
[Selector and intervention](../../../sss_integration/reader_retarget.py) ·
[Projection tests](../../../sss_integration/test_reader_refresh.py) ·
[Location and collision tests](../../../sss_integration/test_reader_retarget.py) ·
[Panel tests](../../../sss_tests/test_reader_retarget.py)

Use the same endpoint arguments as [refresh](REFRESH.md#reproduction)
and a new empty output directory. The original panel digest identifies
the parent run. The field `fresh` identifies the new panel. The scan
compares each current request directly with the donor records.
`previous` counts the second chosen address after collision resolution.
The raw previous top count equals the current top count by pairing.

```sh
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
python -B -m unittest sss_integration.test_reader_retarget sss_integration.test_reader_refresh sss_integration.test_reader_crossing
python -BS -m unittest sss_tests.test_reader_retarget sss_tests.test_reader_recovery sss_tests.test_reader_refresh
python -Bu -m sss_integration.reader_retarget "$ROOT" "$OUT/$seed-$cell-$mode.json" "$seed" "$cell" "$mode" "$SHA256"
```

The [audit](../../../tools/residual/reader_retarget.py) matches all four
original checkpoints to their pinned training results and regenerates
the panel. It checks both location marginals, collision counts, correct
pairs and consistency with oracle rewrites when addresses coincide.

```sh
python -BS -m tools.residual.reader_retarget "$OUT/retarget1.json" --source "$OUT"
python -BS -m tools.residual.reader_retarget "$OUT/retarget1.json"
```

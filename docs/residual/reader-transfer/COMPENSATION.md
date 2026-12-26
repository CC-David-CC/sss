# Where does the recovered answer depend on a read?

The [7611 row reader](paired/RECOVERY.md) solved 48/48 fresh
development families after practicing without the fourth prompt
read. Restoring that read cost 12 families. Joint removal during
practice ended lower. This could reflect different optimization
histories. Test the need for each contribution at **fixed weights**.

## Lock before probing

Use the packet row, packet baseline and sequence row 7611 parents,
plus the independent 7311 repeat parent once its recovery evidence
is sealed. No selection on 7311 outcomes. Replay the sham and
four-removed practice histories from [recovery](RECOVERY.md)
on disposable clones. Same generator, practice permutation and
96 exact updates, with no change to supervision. Verify split restart
and the complete step-96 model identity against the corresponding
recovery receipt before testing. Reproduce the active and restored
scores on the original recovery fresh panel. Retain failures. Never
substitute another checkpoint.

For each final model cross normal versus zero prompt contribution
at blocks four and six, giving sham, four, six and both. Intervene
only on the indicated projected read including the stop forward.
Use no additional optimization. Evaluate on the recovery fresh
panel and separately on 48 previously unused development families.
Use validation indices 254016–254063 and the same first legal
generation rule and exclusions as recovery. Also exclude all
recovery practice and assessment topologies including edited graphs, the
two-address development panel and the 96-table post-fit transfer panel.
Check matched order, key, relation, needed value, identifier,
irrelevant value and alternative-path edits. Verify before and after
weight hashes. Report original exact with stop, strict groups, all
paired edits, margins, output concentration, native block four
location, losses and gains, timings and retained fit on the first
48 practice items under each wiring.

## Tests

Let S be strict families with all reads, F without four, L without
six and B without both. In each training history measure F−B and
S−L. Their difference measures additional sensitivity to six when
four is disabled. The primary on the new panel is **F−B after
four-removed practice minus S−L after sham practice**, in the
7611 packet row reader. This compares each history under the
wiring it practiced. Require F and S respectively at least 44,
solver 48 and blind, constant, dynamic wrong and permutation at
most two in every wiring. Require at least three extra families
lost and a positive paired lower limit. Show all four counts in
each history to expose floors. A positive result locates a
dependency on a contribution under this intervention. It cannot
identify the exact computation or establish that it is unique.

Separately ask whether adding four back hurts the adapted reader
more than the sham-trained reader. Compare F−S across histories
with the same paired rule. Report S−F, S−L and F−B separately
even when the primary fails. Use 2,000 resamples of 48 family
indices with replacement using Random(7686). Reuse the same
indices across histories and wirings and give sorted indices 49
and 1,949. Keep original and new panels separate. Show 7311 and
the two failed learners descriptively. Failures at floor give no
evidence for redundant reads. These intervals condition on the
trained parents, practice stream and exploratory choice of blocks.

Bound each replay and eight probes at 45 minutes, two CPU threads
and 4 MB of private measurements in the recovery environment.
Retain only aggregate evidence and digests in the report. The
existing recovery gates remain unchanged.

[New panel and exclusions](../../../sss/suites/ascii_school/reader_compensation.py) ·
[Paired estimates](../../../tools/residual/reader_compensation.py) ·
[Positive, negative and cancellation fixtures](../../../sss_tests/test_reader_compensation.py)

The development fingerprint is
`26e0e7f055bea0d77aad59b53534a8036667efa91a8d2282bd98ee050be7c778`.
The restoration contrast can be positive even if returning the
read is harmless after adaptation, because the sham reader may
still need it. Always give the absolute loss F−S in the adapted
reader when interpreting this contrast.

## Execution

Use [replay and fixed intervention code](../../../sss_integration/reader_compensation.py)
from `183c0b0` and the [recovery environment](RECOVERY.md#reproduction).
Use the two histories sham and four for each of the four readers.
Each source receipt digest identifies its complete six-policy
recovery aggregate in the paired directory. The adapter verifies
the archive identity, optimizer cursor, split, initial, 24-step
and 96-step models, then checks both the original and the trained
wiring scores against the earlier aggregate. It checks the original
reader again after probing. Never use the development outcomes to
update the clone. Keep the eight individual run files private.

```sh
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
python -B -m unittest sss_integration.test_reader_compensation sss_integration.test_reader_recovery
python -BS -m unittest sss_tests.test_reader_compensation sss_tests.test_reader_recovery
python -Bu -m sss_integration.reader_compensation "$ROOT" "$OUT/$reader-$history.json" "$reader" "$history" "$RECEIPT_SHA256"
python -BS -m tools.residual.reader_compensation "$OUT/compensation-$reader.json" "$reader" --source "$OUT"
python -BS -m tools.residual.reader_compensation "$OUT/compensation-$reader.json" "$reader"
```

The public audit regenerates the panels, checks the previous
recovery records, validates aggregate transitions and recomputes
point estimates and decisions. Reproducing the paired intervals
requires the original within-family outcomes or a deterministic
replay. The panel named recovery is the prior fresh panel.

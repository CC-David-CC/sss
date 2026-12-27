# Does choosing a field transfer after practice fit?

Register this continuation **before any field update on the
three original P4 histories**. The [earlier field experiment](paired/substeps/FIELDS.md)
found that 7612 struggled with destination IDs even on practice
tables, despite successful next-key conversion. A single post-switch
measurement cannot distinguish incomplete acquisition from slow
transfer. The [three P4 readers](paired/substeps/P4.md) now have
strong retained single reads. Keep the existing 12,288 benchmark
unchanged. Continue every P4 seed independently with **only isolated
field practice**. Do not mix these observations with the other
execution stack or count them as independent new seeds.

## Fixed history

Keep the [SUBSTEPS](SUBSTEPS.md) reader, generator, oracle,
data splits, single-read row loss, FP32 AdamW, clipping and
field prompts unchanged. Use seeds 7612, 7613 and 7614, each
on its original P4. Start at its verified 12,288 checkpoint.
Carry the model, optimizer and RNG through 36,864 additional
field updates in twelve 3,072-update segments, ending at
49,152 total. Batch eight, 100 positions per example. This
adds 29,491,200 positions or 64 complete field epochs per
reader. Keep training through loss plateaus, failures and
perfect readings. No new task, teacher or stopping rule at
24,576. No composition practice in this branch.

Sample full 4,608-example permutations with Random(seed),
including the partial epoch across each segment boundary.
Keep the first 12,288 field batches identical in order to
the staged field condition. Preserve the V prefix as well.
Repeated, original validation and fresh development panels
retain their previous denominators. Never use a validation
reply for practice. No blind access.

Run all three seeds at each boundary before advancing. Use
the original native updates with no layer recomputation.
Reproduce the complete parent assessment, test a split and
rollback, then require the first two measured steps to match.
Recheck every saved stream on CPU against the model, optimizer,
RNG, cursor and scores before archive acknowledgment. Allow
30 minutes per launch and 400 MB per checkpoint. The 36
endpoints require at most 14.4 GB in the archive. Keep partial
attempts separate. A resource yield leaves the cell pending.

## Tests and timing

At **every** boundary repeat the entire V, F, supplied loop and
native two-read assessment, with free generation. Measure
field selection on conflicts and ties separately. A strict
conflict success requires both prompts correct across every
view. The principal comparison is within seed on the same
1,072 fresh conflicts. Compare retained strict success across
46,080 and 49,152 against 21,504 and 24,576. Require at least
54 additional retained groups for a five-point improvement
and report losses as well as gains. Require all three signs
and report the full range of changes, with no significance
claim based on correlated edits. Report the 1,054 original
validation conflicts separately. Show value, destination and
new key scores even if they suggest a different conclusion.

For this branch define practice fit as at least 95% both
stopped responses correct on the original 1,424 practice
conflicts for two consecutive readings. A delayed rise requires
strict success below 50% on the fresh conflicts at both of
those first fit readings, then first crossing the retained
90% gate on both validation panels at least 6,144 updates
after the second fit reading and maintaining it through 49,152.
Distinguish early transfer, recovery, loss after success, weak
practice fit and unresolved transfer. Already successful value
reads are the learned positive. Require perfect solver scores,
check blind, shifted, identity and constant shortcuts, and
test the shifted bridge. Report location at each pass, symbol
and stop, relevant flips and correctness, spurious flips under
reordering and alternative paths, supplied reuse and native BA
separately. A shortcut matching the gain blocks the claim.

For newly retained conflict groups per second, exclude any
success already present at 12,288 and require both final
readings. Charge all twelve runner and archive intervals,
including boundary replay, restart and measurements. Identify
any excluded waits. Report all incomplete cells. These are
within-trajectory measurements. Use the separate direct,
staged and interleaved study for equal-budget schedule contrasts.

## Reproduction

The [stream](../../../sss/suites/ascii_school/reader_substeps_long.py)
binds all three parent identities. The [order test](../../../sss_tests/test_reader_substeps_long.py)
reconstructs every permutation. The [native runner](../../../sss_integration/reader_substeps_p4.py)
and [independent readback](../../../sss_integration/reader_substeps_readback.py)
use the original P4 environment and distinct input and output
streams as in [the first continuation](SUBSTEPS.md). The
[miniature test](../../../sss_integration/test_reader_substeps_p4.py)
compares the field switch with uninterrupted updates. Supply a
new directory and the corresponding verified parent at each
boundary. For later calls use the preceding cumulative step
and its archive digest.

```sh
python -BS -m unittest sss_tests.test_reader_substeps_long sss_tests.test_reader_substep_p4_report
python -B -m unittest sss_integration.test_reader_substeps_p4 sss_integration.test_reader_ba_readback
python -Bu -m sss_integration.reader_substeps_p4 "$NEW" "$PARENT" 7612 12288 "$PIN" --source-fd 8 --checkpoint-fd 7
python -B -m sss_integration.reader_substeps_readback "$NEW" "$PARENT" 7612 12288 < "$HELD_STREAM"
```

All field blocks on these three histories are pending at
registration. The specialist reader has no general text
interface for the session-lesson assessment.

## Did the same conflicts recover?

The [46,080 reading](paired/substeps/P4-46080.md) showed a
rebound in the total number of strict successes. Before seeing
49,152, add one secondary description. For every seed on each
development panel count all 16 strict conflict histories over
39,936, 43,008, 46,080 and 49,152, in that order. A one means
both fields passed on every view. Among groups lost at 43,008,
1011 means a return that persisted for the final pair, 1010 a
temporary return, 1001 a return only at the end and 1000 no
return in this interval. Report 1111 separately. Keep the
original early versus late comparison, costs and gates intact.

The [reducer](../../../tools/residual/reader_substeps_field_recovery.py)
checks saved readings against sealed hashes before exporting
counts. Pass the four private segment roots in chronological
order. With no arguments the public replay checks the pins,
marginals and adjacent overlaps. The [tests](../../../sss_tests/test_reader_substep_field_recovery.py)
show why those checks alone cannot recover longer histories.

```sh
python -BS -m tools.residual.reader_substeps_field_recovery --sources "$A" "$B" "$C" "$D"
python -BS -m unittest sss_tests.test_reader_substep_field_pairs sss_tests.test_reader_substep_field_recovery
```

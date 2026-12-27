# Which requests did the original readers solve?

The [practice-order comparison](../../SUBSTEPS-ORDER.md) needs to
distinguish a reader keeping the same successes from one gaining as
many as it lost. The [original aggregates](STAGED-PAIR.md) counted
individual successes but saved membership only for entire groups.
We recovered the individual flags by replaying the three frozen
49,152-update packet readers once each. **These are the original
development results. No training occurred in these replays.**

A familiar request uses AA, AB or BB on fresh tables (1,728 requests).
BA was omitted from training (576 requests). Exact requires both the
value and stop on the original request. Strict requires both on all
six views. Times are seconds for restore and setup, then evaluation
and consistency checks, measured inside the replay. They exclude
process startup, guard waits and subsequent receipt checks.

|Seed|Familiar exact|Familiar strict|BA exact|BA strict|Setup|Replay|
|---:|---:|---:|---:|---:|---:|---:|
|7612|1693|853|246|78|5.490|48.495|
|7613|170|0|47|0|5.527|48.842|
|7614|170|0|52|0|5.509|48.874|

Seed 7612 is the only one with any strict successes here. Its 1,693
correct familiar originals fall to 853 complete groups. A large
original count alone would miss that sensitivity to edits. Neither
the cause of these differences nor the effect of practice order can
be inferred from these three replays.

## Verification

Use the [frozen replay instructions](../../SUBSTEPS-ORDER.md#recovering-the-phase-zero-reference)
at revision `575cc81` with the unchanged 30,451,712-parameter readers.
The [replay](../../../../../sss_integration/reader_substeps_order_replay.py)
reproduced the native scores, group flags and controls for practice,
validation and fresh tables. It checked the two generated tokens
against a second decoding path for every request and verified the
model and random generator states after inference. Each checkpoint
was read from its verified archive. Training examples, private
group flags and per-request output remain outside this report.

The receipts for [7612](order-reference-7612.json),
[7613](order-reference-7613.json) and [7614](order-reference-7614.json)
contain identities and timings. `native` commits to the original native
scores including private flags. `hits_sha256` commits to the recovered
successes in generator order and `file_sha256` to the private replay
file before reduction. The [public check](../../../../../sss_tests/test_reader_order_references.py)
rebuilds the order and panel identities, checks each receipt against
its historical checkpoint and reproduces the table. The digests alone
cannot establish which individual requests were correct.

```sh
python -BS -m unittest sss_tests.test_reader_order_references sss_tests.test_reader_substep_phase sss_tests.test_reader_substep_order
```

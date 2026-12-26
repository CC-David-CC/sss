# Does the same four-call substitution work on new tables?

Follow-up to [the first fan-out grid](paired/FANOUT.md). That grid
used relay development tables previously examined for repeated calls.
The weaker mixed substitution lost 144 groups, with a lower interval
of −360 that included a loss larger than five points. Keep the first
grid fixed. Test the same supplied computation with fresh content
before changing the program or learning a controller.

Freeze all six 30,451,712-parameter endpoints, all 36 ordered pairs,
the exact [fan-out protocol](FANOUT.md), oracle, independent wiring,
interventions, counts, per-output obligations and thresholds. Use
all 48 new regular tables at validation indices 230016–230063.
Take the first admissible attempt per table (maximum 100), rejecting
topologies seen within this panel, on the previous relay panel or
on either split in the one-call credit or address studies. Check
all 98,304 presentations of the 7311 practice stream for overlap.
Abort on any overlap or failed identity. Independently shuffle each
original table with Python Random seeded by `fanout-2/{index}`.
Preserve recoding, alignment, alternative paths and endpoint balance.
Use consecutive disjoint quartets, 576 groups per quartet, eight
views, 6,912 groups in all. Freeze before generating outputs.

No fitting, tuning, screening, early termination or replacement.
Use the same CPU FP32 inference and integrity checks as the original
[relay](RELAY.md), two threads per reader, batches of 16, 4,608
whole responses per reader, at most 30 minutes and 3 MB of output
per reader. Preserve invalid outputs, answer and stop errors, stage
measurements and time. Verify cache identity before composing and
always report the full grid, including failures. Keep neural and
cache replay cost separate. Also compare each reader's original
panel and fresh single-call counts.

Use the same point criteria as before. Report the two mixed losses
relative to homogeneous sources and their paired intervals on the
new quartets. Separately mark whether either lower limit falls below
−5 percentage points. Require all four positive candidates to meet
the point criteria again for a repeat on new content. Show strict
differences against the prior grid as unpaired panel differences.
Keep each denominator separate. This is fresh validation at fixed
weights. It cannot establish replication across initializations,
end-to-end learned scheduling or performance on protected assessment.

## Generating the new panel

[Deterministic tables](../../../sss/suites/ascii_school/reader_fanout_fresh.py) ·
[Private inference](../../../sss_integration/reader_fanout_fresh.py) ·
[Separation and cache checks](../../../sss_integration/test_reader_fanout_fresh.py)

Follow the same practice generation and six endpoint assignments as
[relay](RELAY.md). The pinned input digest covers every ordered token
sequence before any reader is evaluated. The `panel` field of each
checkpoint check identifies the original training validation panel.
The `content` field identifies the new measurement. Verify these
independently. Keep the response cache private.

```sh
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
python -B -m unittest sss_integration.test_reader_fanout_fresh sss_integration.test_reader_exchange sss_integration.test_reader_chain
python -Bu -m sss_integration.reader_fanout_fresh "$ENDPOINT_DIR" "$PRACTICE" "$name" "$SHA256" "$OUT/$name.json"
```

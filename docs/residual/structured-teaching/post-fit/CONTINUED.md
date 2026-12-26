# Row location without answer transfer after 1,536 epochs

**Neither model solved a complete validation group at any of 36 readings.**
During the last 512 epochs the taught helper located the right row
on every view of all 48 families at all eight readings. At the end,
that model answered one original correctly. Changing only the order
of records flipped 42 of its 48 answers. More practice has yet to
produce the sustained late rise specified in the [original criteria](../full-tuning/POST-FIT.md).

[Locked design](CONTINUATION.md) · [Preceding comparison](EXTENDED.md) · [Generator and oracle](../../../../sss/suites/ascii_school/structured_teaching.py) · [Resume code](../../../../sss_integration/structured_continuation.py) · [Trajectories and archive receipts](pair147456.json) · [Audit](../../../../tools/residual/structured_continuation.py) · [Tests](../../../../sss_tests/test_structured_continuation.py)

## Repeated practice and development validation

The same 30,451,712-parameter packet reader at update 768, seed 7310,
forked into continued teaching and answer-only full tuning. Full tuning
also reset AdamW once at the fork. Each reuses 768 practice tables
with 24 records and the same continuing shuffle. Validation uses 48
other families repeatedly. No protected cases entered either stream.
Columns show practice correct out of 768, then original validation
answers out of 48 and turnover from the previous reading. Each
turnover triple is retained / gained / lost.

| Update | Teaching fit | Correct | Turnover | Full tuning fit | Correct | Turnover |
|---:|---:|---:|---:|---:|---:|---:|
|98,304|768|3|1 / 2 / 1|768|2|1 / 1 / 0|
|104,448|766|4|2 / 2 / 1|768|2|2 / 0 / 0|
|110,592|768|4|3 / 1 / 1|768|2|2 / 0 / 0|
|116,736|768|6|2 / 4 / 2|767|4|1 / 3 / 1|
|122,880|768|3|2 / 1 / 4|768|3|3 / 0 / 1|
|129,024|768|3|1 / 2 / 2|768|1|1 / 0 / 2|
|135,168|768|3|1 / 2 / 2|768|4|1 / 3 / 0|
|141,312|767|5|2 / 3 / 1|768|2|1 / 1 / 3|
|147,456|768|1|1 / 0 / 4|768|3|2 / 1 / 0|

Teaching first reached 95% practice fit at 12,288 and full tuning at
9,216. There were 24 and 26 readings at or above 95% respectively.
The final two readings retained no strict groups in common or exclusive
to either branch. All 48 failed the retention criterion in both.
Net strict gains per second and per added position were zero.

## What changed when the evidence changed?

Each cell counts both answers correct / answer flips out of 48 pairs
at 147,456. Required changes must flip to the new true answer. Each
remaining edit should leave the correct answer unchanged.

| Edit | Teaching | Full tuning |
|---|---:|---:|
|Query key|0 / 12|0 / 24|
|Relation|0 / 19|0 / 13|
|Needed fact|0 / 7|0 / 9|
|Alternative path|1 / 19|2 / 27|
|Row order|0 / 42|0 / 41|
|Identifier change|1 / 12|2 / 24|
|Irrelevant fact|1 / 9|1 / 12|

Teaching and full tuning generated 12 and 11 distinct original
answers. Their native attention ranked the support row first on
3 and 2 originals. Full tuning located zero whole families with
the helper throughout the block. Forcing the correct versus wrong
row gave 4 versus 4 and 5 versus 3 original answers. Forcing the
correct row lost **every previously correct original** in both models.
A few different successes under intervention provide little evidence
of reliable row use. The independent solver passed all 48 groups.
Constant, blind, dynamic wrong and both permutation controls passed
zero. See the separate [learned copy checks](../README.md). Neither
the helper gap nor the order sensitivity isolates a cause. The result
covers one initialization and a repeatedly viewed panel. The
[next fixed blocks](BLOCKS.md) preserve this comparison.

## Reproduction and incremental cost

Use the [preceding environment and controls](EXTENDED.md) with FP32,
PyTorch 2.14.0+cu132, batch eight, continued teaching first. Each arm
added 49,152 updates, 393,216 presentations and 39,321,600 input positions.
The archived endpoint, final practice and validation observation, schedule,
optimizer and split restart were checked before updates. Both new
365,490,899-byte endpoints passed independent archive verification.
Peak allocation was 804,637,696 bytes each. Elapsed through the probe
includes restoration and checks. The final three rows follow that probe.

| Seconds | Teaching | Full tuning |
|---|---:|---:|
|Restore|11.44|11.36|
|Boundary check|11.75|11.56|
|Split replay|1.71|1.90|
|Updates|686.17|686.24|
|Elapsed through last probe|736.63|736.54|
|Prepare checkpoint|0.521|0.521|
|Stream|0.190|0.189|
|Archive and verify|15.583|16.220|

Use the runner at `6a523cb` and the audit at `b6f919c`. For each arm
provide the verified 98,304 checkpoint on descriptor 8 and a fresh
archive stream on 7. Supply the [same independent receipt format](EXTENDED.md).
Use this report revision for the pinned regression.

```sh
D=docs/residual/structured-teaching/post-fit
PIN=0bdd3aad7e39913e19e71c27b82d8fdeaaab9f94b73207a0bf23a0460d369595
python -Bu -m sss_integration.structured_continuation "$OUT/results/$arm.jsonl" "$arm" "$D/extended.json" "$PIN" "$EARLIER/results/$arm.jsonl" --source-fd 8 --checkpoint-fd 7
# After both runs
python -BS -m tools.residual.structured_continuation "$OUT/pair147456.json" --source "$OUT" --earlier "$EARLIER"
python -BS -m tools.residual.structured_continuation "$D/pair147456.json"
python -BS -m unittest sss_tests.test_structured_continuation sss_tests.test_structured_extension
python -B -m unittest sss_integration.test_structured_continuation sss_integration.test_structured_extension
```

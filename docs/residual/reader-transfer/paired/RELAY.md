# Two readers can exchange turns through a known symbol code

**The two mixed orders solved 564 and 561 of 576 complete programs
at depth eight.** Each required all six views and every intermediate
answer through stop. Neither reader was tuned for this test. Both
homogeneous readers cleared 90% at depths two and eight as well.
Replacing either with any of four failure controls gave zero complete
programs at every measured depth from two onward.

[Locked protocol and reproduction](../RELAY.md) · [All 180 rows and timings](relay.json) · [Generator, oracle and composition](../../../../sss/suites/ascii_school/reader_relay.py) · [Frozen inference](../../../../sss_integration/reader_relay.py) · [Checks](../../../../sss_tests/test_reader_relay.py) · [Audit](../../../../tools/residual/reader_relay.py)

A controller chose the next reader and relation, translated the
generated payload to a key by subtracting 14 and supplied the next
table. The readers shared no internal states. This establishes a
limited substitution result on these tables with this external
procedure. The controller supplied the order of operations. The
experiment leaves open whether a model can learn that order, translate
between unfamiliar codes or repair a broken internal read.

## One operation on new tables

Each count covers 2,304 calls across two row orders. Recoding rotates
every payload by one within the known 12-symbol alphabet. The columns
count correct first symbols. A separate stop check found one failure
with the repeated-practice reader on the original coding. All other
calls had valid symbols and stops. The final column includes generation,
panel and checkpoint checks and setup on two CPU threads per reader.

| Frozen reader | Original | Recoded | Block-four location, original | Last helper, original | Seconds |
|---|---:|---:|---:|---:|---:|
|7311 taught packet repeat|2,304|2,304|2,064|2,304|456.99|
|7311 taught packet new stream|192|192|1,144|2,304|442.61|
|7611 packet baseline|193|170|332|2,302|448.98|
|7611 packet row|2,300|2,299|2,304|2,304|452.84|
|7611 sequence baseline|192|192|9|2,110|470.10|
|7611 sequence row|191|188|2,297|2,300|476.61|

The 7311 models came from [12,288 updates](../../structured-teaching/delayed/README.md).
The 7611 models came from [2,304 updates](CREDIT.md). They differ in
initialization, exposure and supervision. The strong readers were
chosen after earlier development successes. The new 48 graphs were
disjoint by topology from the two single-read screens and the full
98,304-example practice stream. No protected data were used.

## Complete executions

Repeat denotes the 7311 repeated-practice packet model and row the
7611 packet model taught the location of a native read. Columns name
the readers on odd and even steps. Table order varies independently.

| Depth | Repeat alone | Repeat then row | Row then repeat | Row alone |
|---:|---:|---:|---:|---:|
|1|574|574|569|569|
|2|574|570|569|565|
|3|574|570|566|562|
|4|574|567|566|559|
|8|574|564|561|551|

At depth two, replacing even steps of repeat lost four groups and
gained none, paired difference −4 [−12, 0]. Replacing even steps of
row gained four and lost none, +4 [0, 12]. At eight, the corresponding
differences were −10 [−30, 0] and +10 [0, 30], again without turnover
in the opposite direction. The largest observed loss was 1.74 points,
within the five-point gate. The lower interval bound of −30 allows
a loss above five points. These are descriptive 2,000-draw intervals
over 24 graph pairs, seed 7610. They cannot establish equivalence
or estimate variability across independently trained readers.

## Causal checks at depth eight

Each entry counts both-correct final answers and flips out of 576
pairs. The key, relation and recoding edits must change the final
answer. Row order and an alternate path must preserve it.

| Change to first call | Repeat then row | Row then repeat |
|---|---:|---:|
| Key |569 / 574|569 / 574|
| Relation |568 / 574|567 / 575|
| Payload recoding |569 / 574|569 / 575|
| Row order |572 / 0|571 / 2|
| Alternate path |571 / 1|570 / 3|

Reversing table order required a different answer in 233 cases.
Both mixtures flipped in all 233 and were right in both directions
on 229. All 55 equal-answer pairs stayed correct. Each mixed order
failed four original paths, one first error at each step handled by
the row reader. With a teacher key supplied only to the final call,
572 and 576 groups respectively had correct final answers on all
views. Those direct interventions cannot count toward path success.
The solver passed every group. Constant, passthrough and wrong outputs,
and shifted, deranged or constant last keys all passed zero. Among
failure conditions at depth eight as many as 59 original paths gave
correct final answers after earlier mistakes.

Use revisions `1754d0e` for the design, `133ba6d` for generation and
inference and `d46905c` for scoring. CPU FP32, batch 16, PyTorch
2.7.1+cu118. Across all six checkpoints the cache took 27,648 real
one-call evaluations. Each depth-eight pairing represents 27,648
logical calls across all views. The 7.70 seconds to compose and score
the full grid from the caches excludes neural inference. These are
not sequential latency estimates.

```sh
python -BS -m unittest sss_tests.test_reader_relay sss_tests.test_reader_chain
python -BS -m tools.residual.reader_relay docs/residual/reader-transfer/paired/relay.json
```

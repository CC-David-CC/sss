# Teaching a packet reader which row to read

**The packet reader retained 1,143 of 1,152 validation groups** with
practice supervision of block-four attention. Both baselines, both
shifted controls and the ordinary reader with the same row objective
retained zero. This clears the [single-seed screen](../CREDIT.md).
It does not establish a transferable operation. These are development
tables, including tables used to choose the intervention. The
[replication](../ADDRESS.md) uses three new initializations and
independent tables. The two answer-depth comparisons remain separate.

[Six trajectories](credit-route.jsonl) · [Generator and solver](../../../../sss/suites/ascii_school/reader_compose.py) · [Practice](../../../../sss_integration/reader_credit.py) · [Free generation](../../../../sss_integration/reader_compose_eval.py) · [Checks](../../../../sss_tests/test_reader_credit.py) · [Audit](../../../../tools/residual/reader_credit.py)

## Same exposure and initialization

Seed 7611, 30,451,712 parameters, full backpropagation, batch eight,
2,304 updates, 1,843,200 positions per cell. Every model had the same
auxiliary trace teacher. Baseline adds nothing. Row adds 0.25 times
negative log attention probability on the support record during
practice. Shift rotates support labels within a batch. In the final
interval 200/4,608 shifted locations still matched. All measurements
use free symbol and stop generation. The probe reports the auxiliary
helper at block eight and top native location at block four separately.

| Model and practice signal | Original /1,152 | Strict /1,152 | Retained | Helper | Native | Mean support mass | Distinct replies across views |
|---|---:|---:|---:|---:|---:|---:|---:|
| Packet baseline |89|0|0|1,150|160|.07455|6|
| Packet row |1,151|1,144|1,143|1,152|1,152|.99982|12|
| Packet shift |89|0|0|1,152|37|.04093|8|
| Sequence baseline |96|0|0|1,035|1|.02355|1|
| Sequence row |100|0|0|1,146|1,145|.99255|6|
| Sequence shift |96|0|0|48|44|.04120|1|

Strict requires the original plus both answer-changing and both
answer-preserving views. Retention requires the *same* groups at
1,728 and 2,304. The packet row gains over baseline, shift and
sequence row each have a descriptive 95% interval of 1,131–1,150
groups using 2,000 paired draws of 48 tables, seed 7611. The sequence
row gain over either control was zero in every draw. These intervals
omit training-seed variation and multiple testing. The solver solved
all groups. Blind, constant, identity and shifted tables solved none at
the endpoint. Shifted tables solved at most one at any reading.
Reversing a single instruction and taking just its first or last
operation are equivalent to the solver on this task.

## When location became useful

Fit counts original practice answers out of 1,536. Strict and loss
are validation complete groups and original first-token loss.
Changes count packet groups relative to the preceding row.

| Update | Packet fit | Strict | Gained | Lost | Loss | Sequence fit | Strict | Loss |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|0|0|0|–|–|3.6131|0|0|3.5426|
|96|128|0|0|0|2.6168|128|0|2.6506|
|288|128|0|0|0|2.6078|128|0|2.6131|
|576|558|29|29|0|1.2640|128|0|2.5192|
|1,152|1,431|816|797|10|.2165|136|0|2.4966|
|1,728|1,536|1,151|336|1|.0007|129|0|2.5595|
|2,304|1,532|1,144|1|8|.0030|139|0|2.4936|

All 1,152 packet support rows were already top at 288. At 2,304 the
four successive decoders answered 96, 533, 803 and 1,151 originals.
Their mean true margins were −2.54, −0.26, 2.81 and 9.74. The ordinary
model answered 90, 103, 94 and 100 with negative mean margins throughout.
Its very low practice answer fit rules out an explanation based solely
on forgetting new tables. The packet design binds an address to the
payload. An ordinary token model can attend to an address without ever
reading the payload directly. The [field](../FIELD.md) and
[exchange](../EXCHANGE.md) experiments test those possibilities.

| Final edit | Packet both / flips | Sequence both / flips |
|---|---:|---:|
|Key or relation, out of 2,304|2,300 / 2,304|9 / 1,160|
|Order or alternate path, out of 2,304|2,297 / 7|64 / 1,549|

The packet model changed its answer on all key and relation edits,
getting both answers right on 1,150 of each. Order and alternate paths
caused five and two flips. The packet model first crossed 90% strict
at 621.32 seconds (1,728), remained above at 754.58 seconds and
regressed on eight previously solved groups. It retained 1.51 groups
per second through the last probe, 1.47 including the local save and
0.62 per thousand training positions. The others retained zero.

## Cost, interrupted save and reproduction

Use [the locked commands](../CREDIT.md#local-execution), FP32 on P4,
PyTorch 2.7.1+cu118. Original training revision `5328e76`, streamed replay
`abc44d6`, reducer `69d60d8`. The evaluation includes practice as well
as validation. Timers are independent per arm. Parallel activity,
different devices and storage modes limit comparisons of elapsed time.

| Cell | Training s | Probes s | Through last probe s | Save s | Peak allocated bytes |
|---|---:|---:|---:|---:|---:|
|Packet baseline|268.26|464.25|739.61|21.93|1,087,600,128|
|Packet row|272.08|475.17|754.58|25.15|1,087,600,128|
|Packet shift replay|269.83|442.45|720.50|2.60|1,087,600,128|
|Sequence baseline|209.77|457.79|674.60|25.88|1,063,630,336|
|Sequence row|233.49|450.40|690.85|13.63|1,063,630,336|
|Sequence shift|218.30|450.22|676.73|20.38|1,063,630,336|

The first packet shift reached all seven measurements (728.27 s,
276.60 s training). Its storage guard interrupted the save before
sealing. Keep this cost and failure separate. We recovered a readable
temporary snapshot with SHA256
`7e78b5118ee015d96aaaa3edbaaa9a42be5ac9bdd98bcea66c4b436ad911aa5a`.
A full replay matched every measured score, interval, model identity
and the final weights, optimizer, cursor, design and CPU/GPU RNG states
exactly. The table uses only the successful replay. Its save timer
ends at the verified in-memory transfer. Transfer and independent checksum verification
took another 36 seconds. The reducer read the same bytes through a temporary file
descriptor, checking the endpoint SHA256 and all seven readings.

```sh
python -BS -m unittest sss_tests.test_reader_credit sss_tests.test_reader_compose_report
python -BS -m tools.residual.reader_credit docs/residual/reader-transfer/paired/credit-route.jsonl --block route
```

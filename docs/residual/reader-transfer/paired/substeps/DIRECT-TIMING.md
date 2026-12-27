# Does running two packet readers together save time?

**The two concurrent streams completed 1.440 times as many
archived training examples per wall second as the single stream.**
Each individual reader took longer. Probes took roughly twice as
long per reader under concurrency. All three readers failed every
strict fresh two-read group at this first boundary.

## A fixed amount of practice

Run the first 12,288 updates of the [direct schedule](../../SUBSTEPS.md#internal-composition-and-order-controls)
for each seed. Each reader starts from scratch with 30,451,712
parameters and sees 98,304 training examples including repeats.
Every example has 100 input positions. These are independent
training histories. They never exchange gradients or parameters.

On one dedicated GPU, run seed 7612 alone. Then dispatch 7613
and 7614 together as separate processes with disjoint CPU cores,
independent optimizers and separate output streams. Pin the same
training code, precision, batch of eight, probes and per-process
memory cap in both waves. Serialize checkpoint writes. Keep
all seeds and require every archive checksum and row digest to
match before crediting the wave.

|Streams|Seeds|Archived examples|Wall s|Examples/s|
|---:|---:|---:|---:|---:|
|1|7612|98304|401.903|244.60|
|2|7613, 7614|196608|558.033|352.32|

Wall time starts immediately before dispatch after preflight.
It ends after the last verified save, including archive queueing,
transfer and readback. Count each wave once. These clocks exclude
time between waves, later analysis and the initial capacity checks.
The comparison uses three different seeds, one wave per setting
and a fixed order. It measures observed throughput on this stack.
It cannot isolate a general effect of concurrency.

|Seed|Training s|Probes s|Save s|Relay s|Run s|Training examples/s|
|---:|---:|---:|---:|---:|---:|---:|
|7612|239.50|123.23|10.45|16.63|392.40|410.45|
|7613|259.18|242.13|10.26|17.12|531.18|379.28|
|7614|260.19|241.77|26.10|32.26|547.74|377.81|

Training time includes input transfer. Probes cover all 12
readings from initialization to 12,288. Run time covers setup,
the split restart check, updates, probes and checkpoint creation.
Relay time starts when the first checkpoint bytes reach the
relay and includes waiting for the other writer. It overlaps
the save. Adding these two clocks would double count time.

## What the readers learned

Seed 7612 gave a single response across all 10,368 familiar
views, and a single response across the 3,456 omitted views.
Reordering preserved all 144 correct familiar originals, but
changing the requested key produced no correct pair. This is
consistent with constant output. Seeds 7613 and 7614 used 11
and four distinct responses on familiar views, respectively.
Only nine and eight familiar key pairs succeeded.

The solver passed all fresh groups. Constant, blind and shifted
controls passed none. Reversing the operation order with the
solver still passed 33 familiar and 11 omitted groups per seed.
Even this shortcut exceeded the native strict counts. The
additional steps in all three histories remain scheduled.

|Seed|Order|Practice tables|Validation|Fresh|Fresh strict|Key pair|Reorder pair|
|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|192|144|144|0|0|144|
|7612|omitted|64|48|48|0|0|48|
|7613|familiar|299|182|163|0|9|102|
|7613|omitted|70|41|50|0|1|34|
|7614|familiar|213|145|151|0|8|133|
|7614|omitted|65|52|46|0|0|42|

All counts use free stopped answers. Familiar orders are AA, AB
and BB. BA was omitted from practice, including on practice
tables. Original denominators are 2,304 familiar and 768 omitted
on practice tables, 1,728 and 576 on each development panel.
Strict requires all six views. Each pair requires correct answers
on both requests, changing the answer for the key and preserving
it after reordering. These fresh graphs were outside practice.
They were scored repeatedly and remain development evidence.
The staged and interleaved comparisons require later blocks.

## Reproduce

Use the [practice generator](../../../../../sss/suites/ascii_school/reader_substeps.py),
[oracle](../../../../../sss/suites/ascii_school/reader_compose.py) and
[runner](../../../../../sss_integration/reader_substeps_compare.py) at
`9b093bd`. Follow the direct command in the protocol above, changing
only seed and destination. Check the split, replay the measured
updates from initialization and save the model, optimizer, order
and RNG. Apply the [aggregate checks](../../../../../tools/residual/reader_substeps_compare.py)
to each run. Keep the [relative wall clocks](direct-timing.json)
bound to the three endpoint hashes. The public [audit](../../../../../tools/residual/reader_substeps_throughput.py)
checks the bindings, training counts and internal clocks. Absolute
dispatch timestamps are private.

[7612](compare-7612-packet-direct-12288.json) ·
[7613](compare-7613-packet-direct-12288.json) ·
[7614](compare-7614-packet-direct-12288.json)

```sh
python -BS -m tools.residual.reader_substeps_throughput
python -BS -m unittest sss_tests.test_reader_substep_throughput
```

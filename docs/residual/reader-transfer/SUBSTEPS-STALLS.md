# Investigating persistent stalls in staged reading

CC-David-CC asked for an investigation if the expected transition
fails to appear. **The two weakest readers have yet to acquire even
the practiced two-operation requests.** A finite training budget
cannot establish that the transition will never occur. Diagnose the
failure now and continue the matched histories.

## When to investigate

These are retrospective triage rules for the [staged packet result](paired/substeps/STAGED.md)
at `6dd92e3`, set after inspecting it. Apply the same rules prospectively
at pairs of consecutive 12,288-update composition checkpoints. They
do not change the [original protocol](SUBSTEPS.md), select seeds or
stop training.

* Flag a persistent acquisition stall when **both** checkpoints
  have fewer than 50% correct familiar practice originals **and**
  fewer than 25% correct familiar originals on fresh tables.
* Separate acquisition from transfer. For this diagnostic call
  familiar requests acquired at 95% practice and 90% fresh or
  better at both readings. Check omitted BA against the original
  90% retained strict gate on each development panel. If familiar
  acquisition passes and BA fails, investigate transfer. Report
  intermediate cases as unresolved.
* Independently flag loss of single reads if a reader that cleared
  the retained V gate falls below half strict on fresh V at both
  composition checkpoints. Track the supplied second call separately.

Readings 1 and 2 are 36,864 and 49,152 total updates. Familiar
originals are AA, AB and BB, out of 2,304 practice and 1,728 fresh.
Familiar strict groups can include BA edits. BA never enters practice.

|Seed|Practice 1|Fresh 1|Practice 2|Fresh 2|Stall|Acquired|BA retained gate|
|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|2302|1727|2288|1693|False|True|False|
|7613|285|164|410|170|True|False|False|
|7614|222|144|310|170|True|False|False|

## First diagnostic on the existing checkpoints

These are aggregate observations from the original free runs.
On fresh familiar originals at 49,152, 7613 and 7614 located
the first row 1,725 and 1,720 times, yet both locations were
correct only 152 and 158 times. Even there, only 23 and 12
answers were correct. For 7612 the corresponding count was
1,693 out of 1,708. **Investigate second-row selection and
the use of retrieved evidence separately.** Conditioning on
where the model looked cannot establish the effect of forcing
a correct location. No native intermediate key was recorded.

Row 1 and Row 2 use top attention at blocks four and six.
Each Exact there column scores the preceding subset. Trace
reports auxiliary locations. Omitted means 576 fresh BA
originals. Seed 7612 found both rows on 260 of those at
49,152, up from 22. Neither other reader found both on any.

|Seed|Step|Programs|Row 1|Row 2|Both|Exact there|First only|Exact there|Trace 1|Trace 2|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|36864|familiar|1728|1727|1727|1727|1|0|1728|199|
|7612|36864|omitted|576|22|22|16|554|7|571|2|
|7612|49152|familiar|1708|1709|1708|1693|0|0|1711|238|
|7612|49152|omitted|565|260|260|236|305|10|534|29|
|7613|36864|familiar|1728|109|109|12|1619|152|1728|133|
|7613|36864|omitted|480|0|0|0|480|42|574|0|
|7613|49152|familiar|1725|152|152|23|1573|146|1718|139|
|7613|49152|omitted|506|0|0|0|506|42|532|0|
|7614|36864|familiar|1726|143|143|13|1583|131|1728|143|
|7614|36864|omitted|0|0|0|0|0|0|57|0|
|7614|49152|familiar|1720|159|158|12|1562|156|1721|133|
|7614|49152|omitted|189|1|0|0|189|18|249|43|

Stop and Exact use originals. Strict requires all six views.
Key pair and Order pair require both stopped responses correct.
Order flips include stop changes. Distinct and Mode count
different responses and the most frequent response across
all six views. The two stalled readers always produced the
stop on originals at 49,152. Their outputs vary, but correct
key contrasts are rare and reordering often changes the answer.

|Seed|Step|Programs|Stop|Exact|Strict|Key pair|Order pair|Order flips|Distinct|Mode|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|36864|familiar|1728|1727|594|1726|1722|6|12|886|
|7612|36864|omitted|576|23|1|1|16|42|12|309|
|7612|49152|familiar|1713|1693|853|1668|1682|46|25|893|
|7612|49152|omitted|575|246|78|105|205|97|24|326|
|7613|36864|familiar|1728|164|0|16|127|428|9|4263|
|7613|36864|omitted|576|48|0|3|33|184|8|836|
|7613|49152|familiar|1728|170|0|15|100|739|12|3007|
|7613|49152|omitted|576|47|0|1|26|250|12|1128|
|7614|36864|familiar|1728|144|0|5|90|669|6|5584|
|7614|36864|omitted|576|44|0|4|26|214|6|1731|
|7614|49152|familiar|1728|170|0|15|126|471|11|5036|
|7614|49152|omitted|576|52|0|2|40|186|11|1044|

### Loss of an earlier skill

All three lost strict V success, including 7612. The common
loss alone cannot explain why only two stalled. V uses 1,152
fresh originals, with five views for strict. The last three
columns use the supplied BA loop on 576 originals, requesting
the recoded key (prompt 30) and then the value. First key
requires a correct stopped response, Both calls adds the
second response, and Path strict requires both across all
six views. Prompt 30 was unpracticed at 12,288. A missing
or invalid key fails the path. An external loop cannot measure
what key the native computation used.

|Seed|Step|V row|V exact|V strict|First key|Both calls|Path strict|
|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|12288|1152|1144|1108|0|0|0|
|7612|24576|1152|1137|1081|567|556|490|
|7612|36864|1151|91|0|0|0|0|
|7612|49152|1099|105|0|0|0|0|
|7613|12288|1152|1152|1152|0|0|0|
|7613|24576|1152|1150|1140|575|574|568|
|7613|36864|1120|92|0|0|0|0|
|7613|49152|1125|83|0|0|0|0|
|7614|12288|1152|1152|1152|0|0|0|
|7614|24576|1152|1149|1142|574|572|556|
|7614|36864|1149|92|0|0|0|0|
|7614|49152|1132|106|0|0|0|0|
Sun Dec 27 05:07:40 AM UTC 2026

## Frozen diagnostic before intervention

Use the existing **49,152** checkpoint of each staged packet
reader, including 7612 as a learned familiar control. Check
the archived checksum, model identity and free replay before
interpreting a contrast. No updates, gradients or training data
changes. Keep all original scores and clocks separate.

On the same fresh tables score native, sham, correct-key and
swapped-key variants. For the latter two, restrict attention
only at the answer prompt in block six to the two rows with
the specified source key. Preserve each head's learned relative
scores between operations. Supply no row index, operation answer,
payload or stop. The correct source key is the first retrieved
value recoded by the solver. Swap keys by exchanging adjacent
IDs (XOR 1), a fixed derangement preserving the full census
within each table and program. Require a different second answer
by permutation. Use the same intervention in both generation
passes and generate the stop from the reader's own symbol.
The sham retains all rows. Require agreement with native.

Compare both interventions to native and each other, by seed
and program family. Measure correct second rows, exact answers,
rescues and losses, answers following the wrong endpoint,
true-symbol margins, both-correct key changes and correct order
invariance. Include the two operation edits and alternative path.
Report strict intersections on the same groups. Keep repeated
edges. Check the independent solver and prior negative controls.
A selective rescue would show sensitivity to supplying access
to the right key. It cannot show that a native key is explicitly
represented or identify a unique cause. A failed sham or replay
blocks interpretation. No oracle input enters normal evaluation.

## Continue without changing the benchmark

Register two separate 12,288-update C blocks to 61,440 then
73,728 total for **all three** staged packet histories. At each
horizon finish the cohort before the next. Start at the verified
49,152 endpoints. Restore the model, AdamW, RNG, partial shuffle
and cursor. Continue AA, AB and BB from C offset 24,576 with
the same Both objective, batch eight, FP32 and recomputation.
Verify the parent assessment, split restart and first two steps.
Repeat V every 3,072 and all tests at both endpoints. Charge
9,830,400 positions per block plus measured checks, evaluation,
save and archive time. Retain every failure. Use the same
30-minute and 400 MB per-launch limits. A resource yield leaves
a pending cell. No loss, fit or gate stops. Keep the locked
sequence, direct and interleaved controls and the separate
field-only trajectories intact.

If unresolved, pair one change at a time against the unchanged
history. Cross practice order with initialization separately
from resetting AdamW at the switch, then vary teaching with
the same start, order and optimizer. Compare a replay arm
starting at the 24,576 switch from the same field checkpoint
with a matched C-only continuation. Charge the replay examples,
show C exposure and total budget separately and retain a
matched-frequency control. Interleaving V, F, C, C **from
initialization** has a different prefix and answers a different
question. Register each new contrast before training. The [practice-order and
initialization diagnostic](SUBSTEPS-ORDER.md) fixes the first contrast.

### Reproduce the retrospective tables

Use the [original aggregates](paired/substeps/STAGED.md#reproduction)
and [audit](../../../tools/residual/reader_substeps_stalls.py).
No new model execution or blind data were used for these tables.

```sh
python -BS -m tools.residual.reader_substeps_stalls
python -BS -m unittest sss_tests.test_reader_substep_stalls
```

### Reproduce the separate extensions

Use a new result directory and archive for each reader at
each registered horizon. Start with its original 49,152
receipt. The [continuation generator](../../../sss/suites/ascii_school/reader_substeps_extension.py)
pins every accepted parent and compares the first 24,576
composition batches with the staged prefix. Its full 49,152
composition batches also match the direct control in order.
Only their first 24,576 are part of the original staged
benchmark. At 61,440 the reader has seen 36,864 composition
batches, and at 73,728 it has seen 49,152. The extra 24,576
earlier single-read and field batches count in total compute.

Follow the [source and sink procedure](SUBSTEPS.md#internal-composition-and-order-controls).
The [runner](../../../sss_integration/reader_substeps_compare.py)
and [audit](../../../tools/residual/reader_substeps_compare.py)
require an explicit extension flag. Feed the parent twice on
descriptor 8 and send the new checkpoint to a distinct sink on
descriptor 7. Verify its archive and produce the receipt before
reducing the run. Set the seed to each of 7612, 7613 and 7614.
Use the 61,440 archive as parent for 73,728. In the following
commands, PARENT is the previous private directory and PRIOR
is its verified aggregate file.

```sh
python -BS -m unittest sss_tests.test_reader_substep_extension
python -B -m unittest sss_integration.test_reader_substeps_compare
python -Bu -m sss_integration.reader_substeps_compare "$NEXT" "$SEED" packet staged "$END" --extension --checkpoint-fd 7 --source-fd 8 --parent "$PARENT" --receipt "$RECEIPT" --pin "$PIN"
python -BS -m tools.residual.reader_substeps_compare "$REPORT" --extension --parent "$PRIOR" --source "$NEXT" --archive "$NEW_RECEIPT" --earlier "$PARENT"
python -BS -m tools.residual.reader_substeps_compare "$REPORT" --extension --parent "$PRIOR"
```

### Which groups recover?

The [61,440 reversal](paired/substeps/EXT-61440.md) prompted
a separate descriptive check. Define it before reviewing the
73,728 endpoint. Count all eight possible strict pass histories
at 49,152, 61,440 and 73,728 in chronological order. A 101
group recovered after a loss. A 001 group first passed within
these three readings. A 111 group passed throughout. Treat
familiar and omitted groups separately on each panel for each
seed. These readings alone cannot locate the update at which
a change occurred. The original adjacent retention rule stands.

The [reducer](../../../tools/residual/reader_substeps_recovery.py)
checks each checkpoint link, reads the sealed step files and
exports only counts and digests. The [tests](../../../sss_tests/test_reader_substep_recovery.py)
include two different histories with identical adjacent totals.
Public replay checks all source identities, aggregate scores,
strict counts and adjacent intersections. Verifying the
nonconsecutive overlap requires the original group indicators.

Supply nine private staged packet directories in seed order
7612, 7613 and 7614, with increasing steps within each seed.
For public replay omit the sources argument.

```sh
python -BS -m unittest sss_tests.test_reader_substep_recovery
python -BS -m tools.residual.reader_substeps_recovery "$REPORT" --sources "${DIRECTORIES[@]}"
python -BS -m tools.residual.reader_substeps_recovery "$REPORT"
```

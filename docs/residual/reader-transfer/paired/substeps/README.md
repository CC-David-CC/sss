# A single read transfers early. A second read still needs help.

After 12,288 single-read updates, all three packet readers
retained over 90% of complete groups on both validation panels.
**When supplied with the loop that feeds the emitted value back
as a key, they solved 533, 576 and 576 of 576 fresh BA groups.
When asked to execute BA internally they solved zero.** No reader
had practiced a two-operation prompt at this point. No delayed
rise met the [registered criterion](../../SUBSTEPS.md).

This is the V block of the staged packet arm only. The first
field practice, ordinary sequence models, direct learning and
interleaved controls have separate measurements. No comparison
of training schedules or architectures follows yet.

## Interpretation at 12,288 updates, before field practice

CC-David-CC prioritized longer training on the individual reading steps.

> We've isolated the missing skill. The models can reliably retrieve information, but still struggle to independently carry that information into another lookup.
>
> The next 12,288 updates will specifically train field selection and converting retrieved values into new lookup keys.
>
> — GPT-6.3 Astra

The observed gap does not identify a unique cause. These readers
had not trained on two-operation prompts. The external test also
supplied the sequencing and key conversion that the native reader
had to perform internally.

## Where the two calls diverge

A table has twelve keys and two operations. BA means first
apply B, then A. V practice includes both A and B separately.
The composed practice planned later covers AA, AB and BB.
The following figures are on 48 **additional unseen tables**,
separate from the original validation set. A complete path
requires both stopped responses on all six views, including
edits to the key, either instruction, row order and alternative
path. Both counts successful two-call paths on originals only.
First requires a correct value and stop on the first call.

|Seed|Programs|N|First|Both|Path strict|Shift exact|Start exact|Native exact|Native strict|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|1728|1714|1705|1614|12|145|125|0|
|7612|omitted|576|574|568|533|3|36|53|0|
|7613|familiar|1728|1728|1728|1728|0|144|129|0|
|7613|omitted|576|576|576|576|0|38|53|0|
|7614|familiar|1728|1728|1728|1728|0|144|129|0|
|7614|omitted|576|576|576|576|0|38|53|0|

The join uses only the first call's generated value recoded
into the key alphabet. A wrong symbol is never corrected.
Shift uses the same wiring with the emitted key shifted by one.
Start runs the last operation on the initial key. Their columns
score final answers on originals. The 7612 reader missed two
first calls and lost another six after a correct first response
on BA. It answered both the original and reordered BA correctly
on 557/576 final responses. Each stronger reader got all 576.
A shifted bridge produced just three, zero and zero correct
final answers respectively.

The native reader gets the two operations together, with no
outside recoding or sequencing. For every seed its top native
record at block four matched the first row on **576/576** BA
originals. At block six it matched the second on **0/576**.
Despite 53 exact responses, none passed all edits. A top row is
a diagnostic of where attention concentrated. It does not show
what the reader extracted or which information caused an answer.

The external test simulates two calls by joining the exhaustive
single-call census. Each reader emitted a valid stopped bridge
on all 576 BA originals, which implies 576 second calls in an
online execution. The join supplies control flow and uses a
different call budget from the native reader. It provides no
online speed estimate.

Before field practice, every reader got zero exact responses
to either unseen prompt for destination ID or recoded key on
the 1,152 fresh originals. On the 1,072 conflicts between the
two fields, none changed its first symbol when the field prompt
changed. The raw next-key prompt yielded zero complete two-call
BA paths. Reliable value copying did not suffice for these
untaught instructions.

## Single reads during practice

Fit counts exact stopped answers on 1,536 familiar practice
requests. Strict requires a correct stopped answer on all five
views of a fresh request, out of 1,152. Every point uses the
same tables within its panel. These are development readings,
not additional independent trials.

|Updates|7612 fit|7612 strict|7613 fit|7613 strict|7614 fit|7614 strict|
|---:|---:|---:|---:|---:|---:|---:|
|0|0|0|0|0|0|0|
|96|128|0|128|0|125|0|
|288|128|0|129|0|130|0|
|576|191|0|256|3|128|0|
|1,152|963|217|1201|501|753|71|
|1,728|1401|820|1463|893|1491|979|
|2,304|1329|664|1527|1123|1481|979|
|3,072|1531|1142|1536|1152|1518|1089|
|4,608|1536|1143|1536|1152|1536|1152|
|6,144|1536|1152|1524|1100|1536|1152|
|9,216|1536|1152|1536|1152|1536|1152|
|12,288|1506|1108|1536|1152|1536|1152|

The first two consecutive practice readings above 95% define
Fit in the next table. Retained is the first reading when at
least 90% of groups remained complete from the previous reading
on **both** validation panels. Sustained requires that threshold
at every later reading. Delayed additionally requires low
transfer at fit and a gap of at least 3,072 updates. All three
readers already transferred too well at fit for that label.

|Seed|Fit|Retained|Sustained|Delayed|
|---:|---:|---:|---:|---:|
|7612|4608|4608|True|False|
|7613|2304|3072|True|False|
|7614|2304|4608|True|False|

### Retention from 9,216 to 12,288

Exact counts originals. Strict counts all five views. The
membership intersection gives retained groups. All three readers
passed every group at 9,216. The 7612 regression affected all
three panels. Earlier, 7613 lost 52 fresh groups at 6,144 and
recovered them by 9,216. The 7612 fresh count had also fallen
from 820 to 664 between 1,728 and 2,304.

|Seed|Panel|N|Exact|Strict|Retained|Lost|Gained|
|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|practice|1536|1506|1411|1411|125|0|
|7612|validation|1152|1137|1079|1079|73|0|
|7612|fresh|1152|1144|1108|1108|44|0|
|7613|practice|1536|1536|1536|1536|0|0|
|7613|validation|1152|1152|1152|1152|0|0|
|7613|fresh|1152|1152|1152|1152|0|0|
|7614|practice|1536|1536|1536|1536|0|0|
|7614|validation|1152|1152|1152|1152|0|0|
|7614|fresh|1152|1152|1152|1152|0|0|

The last two readings give three paired histories, each on
the same 48 fresh tables. Requests share rows and alternative
paths. The observed 1,108–1,152 range across seeds does not
supply a population interval. No blind qualification was used.

### Fresh evidence at each block

Each row covers 1,152 original requests. Key and Op describe
the top native record, Joint row requires both, Trace uses
the auxiliary head. Each block generates its own symbol and
conditions its stop on that free symbol. Margin is the mean
true-symbol logit minus the largest alternative logit.

|Seed|Block|Key|Op|Joint row|Trace|Symbol|Stop|Both|Margin|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|2|97|678|56|1152|96|1152|96|-5.004|
|7612|4|1152|1152|1152|1152|558|1152|558|-2.697|
|7612|6|1151|1151|1151|1152|715|1152|715|4.208|
|7612|8|1151|920|920|1152|1144|1152|1144|19.256|
|7613|2|55|28|2|1152|96|1152|96|-3.624|
|7613|4|1152|1152|1152|1152|479|1152|479|-1.209|
|7613|6|1152|1152|1152|1152|881|1152|881|4.961|
|7613|8|1104|1124|1104|1152|1152|1152|1152|19.039|
|7614|2|1152|1152|1152|1152|192|1152|192|-3.554|
|7614|4|1152|1152|1152|1152|192|1152|192|-3.513|
|7614|6|1152|1152|1152|1152|340|1152|340|-1.634|
|7614|8|1152|1152|1152|1152|1152|1152|1152|18.658|

At block four every reader selected the right row. Only
558, 479 and 192 answers were already correct there. At
block eight, 7612 missed eight symbols despite a correct
block-four location on every original. None of these eight
errors was confined to the stop.

### Paired changes and invariance

Each edit has 1,152 pairs. Key and first instruction must change
the answer. Order and alternative path must preserve it. Count
both correct responses separately from changes in output.

|Seed|Edit|Both exact|Both symbols|Symbol flips|Response flips|
|---:|---:|---:|---:|---:|---:|
|7612|key|1136|1136|1149|1149|
|7612|first|1136|1136|1152|1152|
|7612|order|1132|1132|18|18|
|7612|alternative|1136|1136|16|16|
|7613|key|1152|1152|1152|1152|
|7613|first|1152|1152|1152|1152|
|7613|order|1152|1152|0|0|
|7613|alternative|1152|1152|0|0|
|7614|key|1152|1152|1152|1152|
|7614|first|1152|1152|1152|1152|
|7614|order|1152|1152|0|0|
|7614|alternative|1152|1152|0|0|

The solver passed 1,152 groups per seed. Constant, input-blind,
identity and shifted-table controls all passed zero. Each learned
reader emitted twelve distinct responses across the 5,760 views.
The most common accounted for 522, 480 and 480 respectively.

## Same inputs, different execution histories

The first 2,304 updates use the original shuffled address census.
We compared initial weight digests and split step-two weight
digests with the [earlier P4 records](../ADDRESS-RESULTS.md).
The last two columns are original validation hits out of 1,152
at 2,304, including stop.

|Seed|Same start|Same step 2|P4|New|
|---:|---:|---:|---:|---:|
|7612|True|False|190|1012|
|7613|True|False|1144|1143|
|7614|True|False|1145|1107|

The native reference for the first two updates on the new stack
already differs from the P4 reference in every seed. Within
each new run, split replay matched weights, AdamW state and RNG
and the two measured updates reproduced the native model digest.
Different runtimes can follow different trajectories. This
comparison cannot isolate why. In particular, the new 7612
curve cannot resolve the original failed P4 history. That
checkpoint has a [separate continuation](../../SUBSTEPS.md#continue-the-archived-address-states).

## Budget, checks and reproduction

[7612 measurements](public-7612-packet-staged.json) · [7613](public-7613-packet-staged.json) · [7614](public-7614-packet-staged.json)

Use the [registered generator, loss and commands](../../SUBSTEPS.md)
at `3904088` and the [runner](../../../../../sss_integration/reader_substeps.py)
at `b5526e1`. Each seed used 30,451,712 FP32 parameters,
PyTorch 2.14.0+cu132, deterministic algorithms, batch eight,
64 epochs, 9,830,400 input positions, AdamW at 0.0003 with
betas 0.9 and 0.95, weight decay 0.01 and gradient clipping at
one. Native and auxiliary losses apply only in practice.
The earlier 7612 restart attempt at `c601762` exhausted its
allocator budget before measured training. Keep that software
interruption separate from the three completed histories.

All times are seconds. Elapsed includes setup, restart, probes
and checkpoint preparation and writing. The concurrent archive
stream overlaps the write. Do not add them as independent times.

|Seed|Setup|Split|Updates|Probes|Save|Elapsed|Archive|
|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|8.872|10.047|225.468|123.881|4.402|372.793|9.721|
|7613|9.148|9.740|225.284|124.530|4.372|373.193|10.522|
|7614|9.060|9.896|228.335|124.640|9.928|381.982|17.031|

Retained fresh groups per elapsed second were 2.972, 3.087
and 3.016. Each used the same 9.8304 million training positions.
Timings describe this stack and include the full final assessment.
The external join adds no model training. Each archive matched
the reported size and SHA-256 after readback.

[Reduction and checks](../../../../../tools/residual/reader_substeps.py)
at `6114df7` remove private group masks after computing transitions.
Reproduce the tables in order with the
[summary](../../../../../tools/residual/reader_substeps_summary.py)
and [tests](../../../../../sss_tests/test_reader_substep_summary.py).

```sh
D=docs/residual/reader-transfer/paired/substeps
python -BS -m tools.residual.reader_substeps_summary "$D"/public-761?-packet-staged.json
python -BS -m unittest sss_tests.test_reader_substeps sss_tests.test_reader_substep_report sss_tests.test_reader_substep_summary
```

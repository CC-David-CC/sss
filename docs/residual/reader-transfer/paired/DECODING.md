# Location can succeed without a linearly readable answer

The earlier packet reader with row supervision solved 1,144 of 1,152
five-view groups. On the same model a linear decoder fitted on
practice states could already distinguish 1,137 groups at block four.
The first packet replication located 1,148 original support rows at
that block, yet only **one** complete symbol group was linearly
recoverable there. At block eight the new probe and existing decoder
each solved one. A replacement linear readout at this checkpoint has
little support as a remedy.

[Design, feature definitions and commands](../DECODING.md) ·
[Earlier screen](CREDIT.md) · [First address rotation](ADDRESS.md) ·
[Four screen probes](decode0.jsonl) · [Three replication probes](decode1.jsonl) ·
[Audit](../../../../tools/residual/reader_decoding.py) ·
[Checks](../../../../sss_tests/test_reader_decoding.py)

## Complete groups at the frozen endpoint

Free counts generated symbol and stop. The remaining columns count
only first symbols across all five views, out of 1,152. The read
column uses only the projected attention contribution at block four.
The numbered columns use normalized prompt states. Probe fitting
does not update or replace any weights in the reader.

| Seed | Model and target | Free | Read | 2 | 4 | 6 | 8 |
|---:|---|---:|---:|---:|---:|---:|---:|
|7611|Packet baseline|0|0|0|0|0|0|
|7611|Sequence baseline|0|0|0|0|0|0|
|7611|Packet row|1,144|1,032|440|1,137|1,140|1,144|
|7611|Sequence row|0|0|0|0|0|0|
|7612|Packet row|1|2|0|1|1|1|
|7613|Sequence row|0|0|0|0|0|0|
|7614|Sequence payload|0|0|1|0|0|0|

At block four the successful packet model's existing decoder got
91 groups. The probe gained 1,046 [1,026, 1,064] over it. The gap
fell to 783 [761, 808] at six and zero [0, 0] at eight. The first
failed packet replication showed an endpoint difference of zero
[−3, 3]. Its one group under each decoder was a different group.
Intervals resample 48 whole validation tables in 2,000 paired draws.
They describe within-model variation on development tables. No
failed reader met the preregistered lead criterion.

## Block-eight probe

Fit is correct practice symbols out of 1,536. Original validation,
correct key-change pairs and correct reordering pairs each have
denominator 1,152. Rank is numerical rank of the centered Gram
matrix before regularization. Seconds include input checks and all
probes on two CPU cores.

| Seed | Model and target | Fit | Original | Key | Order | Rank | Ridge | Seconds |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
|7611|Packet baseline|328|87|7|20|512|0.00641|366.9|
|7611|Sequence baseline|189|98|8|24|509|0.00204|409.2|
|7611|Packet row|1,534|1,151|1,150|1,147|512|1.52532|372.6|
|7611|Sequence row|311|103|13|16|512|0.01983|388.0|
|7612|Packet row|348|198|34|109|415|1.05253|367.6|
|7613|Sequence row|264|92|6|20|512|0.00270|394.2|
|7614|Sequence payload|238|95|6|31|512|0.00262|417.9|

Every software positive solved 1,152 groups. Constant and query-only
features solved zero. Shifted and shuffled labels solved zero on all
learned features. Those label controls matched 8 and 131 practice
labels by chance in the screen, 16 and 118 on the new panel.
CPU free validation aggregates agreed with GPU on all recorded checks.
These checks do not compare every prediction. The probe measures
linear access. Causal use remains open. Weak practice fit leaves
nonlinear representations and poor conditioning open. Different
contents and seeds prevent attribution to either factor alone.

## Reproduction

Use the training receipts linked above, PyTorch 2.7.1+cu118 and the
[probe commands](../DECODING.md#reproduction) at `3cf8765`. These first
seven ran the same computation before the change to close a stream
immediately after reading. All checkpoint and model identities matched.
The audit regenerates accidental agreements independently and binds
the scores to the two training reports. To regenerate, provide a new
destination and add `--source "$OUT"` containing the per-model results.
Supply the existing screen file first when adding replication rows.

```sh
D=docs/residual/reader-transfer/paired
python -BS -m unittest sss_tests.test_reader_decoding sss_tests.test_reader_address_report sss_tests.test_reader_credit
python -BS -m tools.residual.reader_decoding "$D/decode0.jsonl" "$D/decode1.jsonl" --address "$D/address1.jsonl"
```

## Second rotation

[Both new probes](decode2.jsonl) · [Matching collapse cases](ADDRESS.md#second-rotation)

These two sequence checkpoints used `3cf8765` with the same fixed
procedure. No feature passed the diagnostic. Free, tied and fitted
final readouts all had zero strict groups. Every earlier learned
feature gave zero strict groups with practice labels as well.
The software, negative and free replay checks passed. The packet
shifted row was outside the planned probe set.

| Seed | Model and target | Fit | Original | Key | Order | Rank | Ridge | Seconds |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
|7612|Sequence row|212|102|7|17|512|0.000113|369.0|
|7613|Sequence payload|211|88|8|23|441|0.0000793|357.6|

```sh
D=docs/residual/reader-transfer/paired
python -BS -m tools.residual.reader_decoding "$D/decode0.jsonl" "$D/decode1.jsonl" "$D/decode2.jsonl" --address "$D/address1.jsonl" "$D/rotation2.jsonl"
```

## Third rotation

The [7612 sequence payload probe](decode3.jsonl) completes this
condition across three seeds. All three block-eight probes gave
zero strict groups. The new one fit 257/1,536 practice symbols and
111/1,152 original validation symbols versus 92 with shifted labels
and 101 shuffled. Only 10 key pairs and 31 order pairs were both
correct. Rank was 484, ridge 0.000633 and elapsed 387.0 seconds.
The GPU comparison and controls passed. None of the other features
gave a strict success on this reader.

```sh
D=docs/residual/reader-transfer/paired
python -BS -m tools.residual.reader_decoding "$D/decode0.jsonl" "$D/decode1.jsonl" "$D/decode2.jsonl" "$D/decode3.jsonl" --address "$D/address1.jsonl" "$D/rotation2.jsonl" "$D/rotation3.jsonl"
```

## Fourth rotation

The [7614 shifted payload control](decode4.jsonl) reproduced the
free response counts and passed the checks. The block-eight probe
fit 235/1,536 practice symbols. It got 103/1,152 original validation
symbols, versus 98 with shifted labels and 96 shuffled. Only eight
key pairs and 19 order pairs were both correct. Rank was 512,
ridge 0.000144 and elapsed 386.3 seconds. All five learned features
gave zero strict groups. This does not rule out nonlinear access.
The two shifted row models are outside the registered probe set.

```sh
D=docs/residual/reader-transfer/paired
python -BS -m tools.residual.reader_decoding "$D/decode0.jsonl" "$D/decode1.jsonl" "$D/decode2.jsonl" "$D/decode3.jsonl" "$D/decode4.jsonl" --address "$D/address1.jsonl" "$D/rotation2.jsonl" "$D/rotation3.jsonl" "$D/rotation4.jsonl"
```

## Fifth rotation

[Both additional readers](decode5.jsonl) passed replay and controls.
The block-eight practice probe scored below or tied its shifted
and shuffled counterparts on original symbols in both cases.
No learned feature yielded a complete group with practice labels.
The shifted row model is outside the registered probe set.

| Seed | Model | Fit | Original | Shift | Shuffle | Key | Order | Rank | Ridge | Seconds |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7613|Sequence shifted payload|193|91|103|98|3|5|512|0.000000455|376.3|
|7614|Packet baseline|261|89|89|106|11|33|461|0.0123|356.0|

```sh
D=docs/residual/reader-transfer/paired
python -BS -m tools.residual.reader_decoding "$D/decode0.jsonl" "$D/decode1.jsonl" "$D/decode2.jsonl" "$D/decode3.jsonl" "$D/decode4.jsonl" "$D/decode5.jsonl" --address "$D/address1.jsonl" "$D/rotation2.jsonl" "$D/rotation3.jsonl" "$D/rotation4.jsonl" "$D/rotation5.jsonl"
```

## Sixth rotation

[All three readers](decode6.jsonl) matched free answers and passed
controls. The 7612 block-eight probe on shifted payload supervision
got ten more originals than its shifted-label control. Only six key
pairs were both correct. None of these three readers yielded a strict
success from any of the five learned representations. Elapsed times
include CPU contention and are descriptive only.

| Seed | Model | Fit | Original | Shift | Shuffle | Key | Order | Rank | Ridge | Seconds |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|Sequence shifted payload|223|107|97|101|6|34|395|0.000285|359.7|
|7613|Packet baseline|275|80|88|95|5|18|512|0.00313|423.7|
|7614|Sequence baseline|179|92|101|93|5|28|470|0.0000118|371.1|

```sh
D=docs/residual/reader-transfer/paired
python -BS -m tools.residual.reader_decoding "$D/decode0.jsonl" "$D/decode1.jsonl" "$D/decode2.jsonl" "$D/decode3.jsonl" "$D/decode4.jsonl" "$D/decode5.jsonl" "$D/decode6.jsonl" --address "$D/address1.jsonl" "$D/rotation2.jsonl" "$D/rotation3.jsonl" "$D/rotation4.jsonl" "$D/rotation5.jsonl" "$D/rotation6.jsonl"
```

## Seventh rotation

[Both baselines](decode7.jsonl) passed replay and controls. Neither
block-eight probe beat the shifted-label probe on original answers.
The packet baseline probe changed its answer on 1,021 key pairs, yet
got both right only five times. None of the five learned features in
either reader yielded a strict group. The relation arm is outside
the registered probe set.

| Seed | Model | Fit | Original | Shift | Shuffle | Key | Order | Rank | Ridge | Seconds |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|Packet baseline|298|94|100|93|5|31|512|0.00734|353.8|
|7613|Sequence baseline|146|97|98|98|1|11|512|0.00000131|378.4|

```sh
D=docs/residual/reader-transfer/paired
python -BS -m tools.residual.reader_decoding "$D/decode0.jsonl" "$D/decode1.jsonl" "$D/decode2.jsonl" "$D/decode3.jsonl" "$D/decode4.jsonl" "$D/decode5.jsonl" "$D/decode6.jsonl" "$D/decode7.jsonl" --address "$D/address1.jsonl" "$D/rotation2.jsonl" "$D/rotation3.jsonl" "$D/rotation4.jsonl" "$D/rotation5.jsonl" "$D/rotation6.jsonl" "$D/rotation7.jsonl"
```

## Eighth rotation

The [7612 sequence baseline](decode8.jsonl) passed replay and
controls. The block-eight practice probe fit 258/1,536 and scored
89/1,152 original validation symbols, compared with 90 shifted
and 101 shuffled. Six key and 17 order pairs were both correct.
Rank was 512, ridge 0.0000729 and CPU elapsed 394.0 seconds.
No learned feature solved a complete group. This completes the
baseline probes. Neither relation treatment is in the probe set.

```sh
D=docs/residual/reader-transfer/paired
python -BS -m tools.residual.reader_decoding "$D/decode0.jsonl" "$D/decode1.jsonl" "$D/decode2.jsonl" "$D/decode3.jsonl" "$D/decode4.jsonl" "$D/decode5.jsonl" "$D/decode6.jsonl" "$D/decode7.jsonl" "$D/decode8.jsonl" --address "$D/address1.jsonl" "$D/rotation2.jsonl" "$D/rotation3.jsonl" "$D/rotation4.jsonl" "$D/rotation5.jsonl" "$D/rotation6.jsonl" "$D/rotation7.jsonl" "$D/rotation8.jsonl"
```

## Ninth rotation

The [7614 packet row probe](decode9.jsonl) passed replay and
controls. The final linear fit solved 1,533/1,536 practice originals,
1,150/1,152 validation originals and 1,141 complete symbol groups.
Shifted and shuffled training targets gave zero and 71 correct
originals. Key and order both-correct counts were 1,148 and 1,147.
Rank was 512, ridge 1.52637 and CPU elapsed 374.5 seconds.
The free model already solved 1,119 complete groups including stop.
This is evidence for readable states in a successful reader.
No failed reader met the recovery threshold.

```sh
D=docs/residual/reader-transfer/paired
python -BS -m tools.residual.reader_decoding "$D/decode0.jsonl" "$D/decode1.jsonl" "$D/decode2.jsonl" "$D/decode3.jsonl" "$D/decode4.jsonl" "$D/decode5.jsonl" "$D/decode6.jsonl" "$D/decode7.jsonl" "$D/decode8.jsonl" "$D/decode9.jsonl" --address "$D/address1.jsonl" "$D/rotation2.jsonl" "$D/rotation3.jsonl" "$D/rotation4.jsonl" "$D/rotation5.jsonl" "$D/rotation6.jsonl" "$D/rotation7.jsonl" "$D/rotation8.jsonl" "$D/rotation9.jsonl"
```

## Tenth rotation

[Last two fits](decode10.jsonl). Both passed replay and controls.
The 7613 packet row probe solved 1,535 practice and 1,151 validation
originals at block eight, with 1,146 complete symbol groups. The
shift and shuffle scored zero and 71 originals. Key and order
both-correct counts were 1,150 and 1,149. Rank was 512, ridge
1.51752 and CPU elapsed 370.6 seconds.

The 7614 sequence row probe scored 278 practice and 100 validation
originals against 109 shifted and 108 shuffled. Just eight key and
ten order pairs were both correct. Rank was 512, ridge 0.002396
and CPU elapsed 400.8 seconds. It solved zero complete groups despite
perfect native location on originals. None of the 22 frozen readers
met the failed-reader diagnostic for a hidden solution. The linear
test leaves nonlinear access and alternative training open.

```sh
D=docs/residual/reader-transfer/paired
python -BS -m tools.residual.reader_decoding "$D/decode0.jsonl" "$D/decode1.jsonl" "$D/decode2.jsonl" "$D/decode3.jsonl" "$D/decode4.jsonl" "$D/decode5.jsonl" "$D/decode6.jsonl" "$D/decode7.jsonl" "$D/decode8.jsonl" "$D/decode9.jsonl" "$D/decode10.jsonl" --address "$D/address1.jsonl" "$D/rotation2.jsonl" "$D/rotation3.jsonl" "$D/rotation4.jsonl" "$D/rotation5.jsonl" "$D/rotation6.jsonl" "$D/rotation7.jsonl" "$D/rotation8.jsonl" "$D/rotation9.jsonl" "$D/rotation10.jsonl"
```

# Changing the middle four blocks rarely transferred the answer

Neither eligible 30M reader passed the primary test. Giving the
prompt the donor prefix at blocks 3–6 transferred just **5/48
and 1/48 complete families**. Extending the exchange through
block eight gave 47 and 48. This six-block result is exploratory.
It was the only proper subset to reach 44 on either reader.
The hybrid still receives the entire donor request and table at
each exchanged window. It need not have learned a reusable value
representation.

[Design and reproduction](../WINDOWS.md) ·
[Predecessor and controls](BINDING.md) ·
[All 96 measurements and 192 transitions](windows1.json) ·
[Intervention](../../../../sss_integration/reader_windows.py) ·
[Audit](../../../../tools/residual/reader_windows.py) ·
[Tests](../../../../sss_tests/test_reader_windows.py) ·
[Separate crossed-request test](../CROSSING.md)

## Which changes worked together?

Row is 7611 with native row supervision. Repeat is 7311 taught
on repeated practice. A success requires both directions of all
seven pairs through stop, including preserving answers on four
nuisance edits. Prefix states switch at the indicated blocks.
The prompt and subsequent generated token follow their own history.

| Donor blocks | Row /48 | Repeat /48 |
|---|---:|---:|
|None|0|0|
|3–4|3|0|
|5–6|0|0|
|7–8|0|0|
|3–6|5|1|
|3–4 and 7–8|19|1|
|5–8|0|41|
|3–8|47|48|

Adding blocks 1–2 to any of these eight subsets left counts
unchanged. There were zero losses on any single-window addition.
Full exchange reproduced donor generations including errors. The
empty subset reproduced recipients. Direct transfer through all
blocks is a wiring check. The other four readers scored zero on
every subset and failed the prerequisite on free generation.

The advantage of blocks 3–6 over 3–4 alone was two families
[0, 5] for Row and one [0, 3] for Repeat. Against 5–6 alone it was
five [1, 10] and one [0, 3]. Comparing blocks 1–4 with 5–8 gave
+3 [0, 7] and −41 [−45, −36]. Intervals resample these 48 reused
families 2,000 times. Seed, practice stream, supervision and training
length differ between readers. These contrasts cannot attribute a
difference to one training choice.

## Transfers on individual answer changes

Each entry counts bidirectional donor successes out of 48 by edit.
Keeping both recipient answers instead was also scored. At blocks
3–6, Row preserved zero key pairs, one relation pair and zero
needed-fact pairs. Repeat preserved five, two and five. Many
hybrids gave neither correct pair.

| Reader | Blocks | Key | Relation | Needed fact |
|---|---|---:|---:|---:|
|Row|3–6|19|19|22|
|Row|5–8|0|1|5|
|Row|3–8|48|48|48|
|Repeat|3–6|14|12|12|
|Repeat|5–8|46|46|45|
|Repeat|3–8|48|48|48|

Average incremental contributions over all addition orders for
the four successive windows were 0, 20⅔, 9⅔ and 16⅔ families for
Row and 0, 2⅔, 22⅔ and 22⅔ for Repeat. They sum to 47 and 48.
A zero increment for the first window means the source of its
prefix did not affect joint successes. It leaves the computation
inside that window intact.

## Costs and checks

Revision `2953525`, audit `d4c5b32`, CPU FP32, PyTorch 2.7.1+cu118,
two threads each, batch eight, concurrent runs. Elapsed seconds
including model and input checks were 1,118.4 for Row, 1,154.8
for Repeat, 1,093.7 and 1,208.4 for packet and sequence baselines,
1,193.3 for sequence row and 1,106.1 for packet new stream.
All solver and negative controls matched their reference results.
Seven local aggregate checks passed.

```sh
python -BS -m unittest sss_tests.test_reader_windows sss_tests.test_reader_binding sss_tests.test_reader_exchange
python -BS -m tools.residual.reader_windows docs/residual/reader-transfer/paired/windows1.json
```

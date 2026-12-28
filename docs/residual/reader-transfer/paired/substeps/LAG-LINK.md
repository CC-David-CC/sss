# A small improvement in second-row location also reached the answer

**All four forecast directions held.** From 110,592 to 122,880 updates,
reader 7613 located the second row more often on both development panels.
It also gave more correct stopped answers with both rows located. The
[forecast](LAG-LINK-FORECAST.md) used only the direction of each change.
It did not specify a minimum effect. The reader still passed zero strict
familiar groups on either panel at 122,880.

## Reader 7613 on familiar programs

Each row covers 1,728 original requests across 48 tables. The first row
ranked highest on every request, so the number with both rows located
matches the second-row count. Exact requires the correct answer and
stop. Joint requires exact and both locations. Elsewhere is exact
without both locations. The last two columns use different denominators.

|Panel|Updates|Exact|Both rows|Joint|Elsewhere|Joint / exact|Joint / both rows|
|---|---:|---:|---:|---:|---:|---:|---:|
|Fresh|110,592|174|250|34|140|19.54%|13.60%|
|Fresh|122,880|183|276|40|143|21.86%|14.49%|
|Validation|110,592|148|253|18|130|12.16%|7.11%|
|Validation|122,880|168|262|24|144|14.29%|9.16%|

Fresh accuracy rose from 10.07% to 10.59%. Six more joint successes and
three more elsewhere account for the nine additional correct answers.
On validation the increase from 8.56% to 9.72% split into six more joint
successes and fourteen more elsewhere. These are differences of totals.
The identities of the requests that changed are unknown.

The preceding fresh interval illustrates why the split matters. Between
98,304 and 110,592 updates, total correct stayed at 174 while joint
successes rose from 21 to 34. Correct answers elsewhere fell by 13.
At 122,880 the reader still failed on 236 of the 276 requests for which
it located both rows. Attention rank measures location. Establishing a
causal effect of the selected row requires an intervention.

## Did location improve before joint success?

Neither count ever exceeded half of the familiar originals on fresh
or validation tables for 7613. A delay between those crossings is
therefore **unknown**. On its practice tables both first exceeded half
at 98,304 updates. Readers 7612 and 7614 first exceeded half in both
measures on all three panels at 36,864 and 73,728 respectively. The
36,864 reading was the first observation. Equal readings leave the
sequence of events within each 12,288-update interval unresolved.
No reader reached either majority on omitted BA on any panel.

The forecast covered one interval. At 135,168 updates, fresh locations
for 7613 rose again to 318 but joint successes fell to 30 and exact
answers to 159. At 147,456 it located both rows on 305 fresh requests
and got 43 of those right (14.10%). On validation it got 45 of 323
right (13.93%). On practice it got 2,280 of 2,283 right (99.87%).
Readers 7612 and 7614 got 1,664 of 1,696 and 1,701 of 1,724 right
on fresh tables. These repeated panels from three histories provide
no independent estimate of how often the gap occurs.

## Replay the comparison

The [first report](LAG-122880.md) and [final report](LAG-147456.md)
give the training revision, generator, oracle, checkpoints and controls.
This secondary analysis uses those same unrotated packet readers.
The [audit](../../../../../tools/residual/reader_substeps_lag_link.py)
and [tests](../../../../../sss_tests/test_reader_substep_lag_link.py)
came from revision `5210952`. Each milestone includes all observations
up to that point. The second file set repeats the same forecast check.

|Through|All readings|Majorities|Forecast|
|---:|---|---|---|
|122,880|[144 rows](lag-link-122880/readings.csv)|[18 panels](lag-link-122880/crossings.csv)|[2 panels](lag-link-122880/forecast.csv)|
|147,456|[180 rows](lag-link-147456/readings.csv)|[18 panels](lag-link-147456/crossings.csv)|[2 panels](lag-link-147456/forecast.csv)|

```sh
python -BS -m unittest sss_tests.test_reader_substep_lag_link
python -BS -m tools.residual.reader_substeps_lag_link 122880
python -BS -m tools.residual.reader_substeps_lag_link 147456
```

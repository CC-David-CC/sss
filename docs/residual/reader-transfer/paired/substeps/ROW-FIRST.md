# On the same first lookup, changing the second instruction can break the first read

The varying-layout reader on seed 7613 ranked the correct first row
highest for **all 576 fresh BB requests and none of the matched BA
requests** at 196,608 updates. Both start by applying B to the same
key on the same table. Only the second operation changes. Its
auxiliary trace head still ranked the right first row highest on
both prompts in 466 pairs. At least 436 of those pairs lacked two
correct stopped answers.

This is a secondary check prompted by the [layout results](ROW-196608.md).
It reuses all 36 saved aggregates and the [BB versus BA comparison](../BA-FIRST.md).
BB is practiced and BA is withheld. The first target stays fixed.
The second target and final answer must change. We verified the paired
inputs, traces and oracle outcomes on all 768 practice-table pairs
and 576 pairs on each of the two development panels. Only counts
were analyzed. No model was rerun or given a location.

## How often did the first read break?

These are fresh pairs at 196,608. BB and BA count correct first-row
rankings by native attention at block four. Lost means correct on BB
and wrong on BA, comparing prompts at one checkpoint. Trace counts
pairs where the auxiliary head ranked the first row correctly twice.
Diverged requires both Lost and Trace on the same pair. Answers
requires two correct free answers with stops, irrespective of ranks.
Missed counts diverged pairs lacking those two answers.

|Seed|Layout|BB|BA|Lost|Trace|Diverged|Answers|Missed|
|---:|---|---:|---:|---:|---:|---:|---:|---:|
|7612|Original|576|549|27|520|0–27|63|0–27|
|7612|Fixed|576|573|3|558–559|0–3|46|0–3|
|7612|Varying|576|576|0|572|0|3|0|
|7613|Original|576|108|468|349|241–349|4|237–349|
|7613|Fixed|576|92|484|453|361–453|40|321–453|
|7613|Varying|576|0|576|466|466|30|436–466|
|7614|Original|576|542|34|274|0–34|6|0–34|
|7614|Fixed|576|576|0|406–407|0|11|0|
|7614|Varying|576|575|1|387–388|0–1|10|0–1|

The other readers constrain the interpretation. The 7612 varying
reader kept the first row on all 576 pairs and answered only three
pairs correctly. The 7614 varying reader lost just one first ranking
but answered only ten pairs correctly. A stable first read alone
did not solve the task. All three versions of 7613 lost many first
rankings. Thus the failure also occurred without varying the layout.

## Did the pattern persist for 7613?

Counts are for the varying branch. The denominators are pairs at each
reading. Between readings we observe totals, without the identities
of the first-row misses.

|Updates|Panel|Pairs|Lost|Trace|Diverged|Answers|Missed|
|---:|---|---:|---:|---:|---:|---:|---:|
|159,744|Practice|768|582|744|558–582|91|467–582|
|159,744|Validation|576|429|563|416–429|63|353–429|
|159,744|Fresh|576|434|559|417–434|85|332–434|
|172,032|Practice|768|765|617|614–617|31|583–617|
|172,032|Validation|576|574|469–470|467–470|24|443–470|
|172,032|Fresh|576|574|476|474–476|28|446–476|
|184,320|Practice|768|768|543|543|34|509–543|
|184,320|Validation|576|576|414|414|20|394–414|
|184,320|Fresh|576|576|389–390|389–390|30|359–390|
|196,608|Practice|768|768|629|629|32|597–629|
|196,608|Validation|576|576|464|464|32|432–464|
|196,608|Fresh|576|576|466|466|30|436–466|

On fresh tables the number of lost first rankings increased from
434 to 576. At the last two readings every BB pair lost its correct
native first ranking when the second instruction changed to A.
The trace head remained correct on both prompts for at least 389
pairs at each of those readings.

## What changed across blocks?

These are the same fresh 7613 varying inputs at 196,608. Familiar
counts use AA, AB and BB pooled over 1,728 requests. BA counts use
576. Mass is the mean native attention weight on the correct first
row. The two edit columns give both correct / response flips for
576 pairs each, using that block's own readout. Shift is the mean
change in the logit difference favoring the newly required symbol.
The [instruction calculation](../BA-INSTRUCTIONS.md) separates
AA versus AB from BB versus BA. A large shift need not change the
highest logit to the correct symbol.

|Block|Native familiar|Native BA|Trace familiar|Trace BA|Mass familiar|Mass BA|AA/AB|BB/BA|Shift AA/AB|Shift BB/BA|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|2|91|0|1728|471|0.04118|0.03148|0/12|0/19|0.005|-0.002|
|4|1728|0|1728|466|1|1.409e-09|0/43|0/356|0.038|0.072|
|6|91|0|88|7|0.05269|2.729e-06|308/541|24/505|20.212|10.077|
|8|76|0|91|7|0.04733|0.01481|553/574|30/516|50.729|24.663|

At block four the tiny attention weight on BA rules out a narrow
tie for first place as a general explanation for this reader. At
block eight it changed 516 responses on BB versus BA, but only 30
changes gave two correct answers. On the familiar AA versus AB
contrast it changed 574 responses and got both right on 553.
This comparison does not establish what was encoded elsewhere
or whether a particular state caused the output.

## Bounds and reproduction

First-row successes on BB are bounded by the familiar total because
AA and AB together contribute at most twice the pair count. The
[paired bounds](../../../../../tools/residual/reader_ba_first.py)
then bound Lost and Trace. For N pairs, two events of sizes a and b
intersect on at least max(0, a + b − N) and at most min(a, b)
pairs. Apply that argument to their lower and upper bounds, then
include failure of the answer pair as a third event. These ranges
reflect missing intersections. They are not confidence intervals.

The [432 rows](row-first-196608.csv) cover three seeds, three
layouts, four readings, three panels and four blocks. Each stores
native and trace counts together. The answer_both and answer_flips
columns always refer to block eight. The aa_ab and bb_ba columns
use the indicated block. The [scorer](../../../../../tools/residual/reader_row_first.py)
uses the [same source and controls](../../SUBSTEPS-ROW-REPLAY.md) as
the primary comparison. The [tests](../../../../../sss_tests/test_reader_row_first.py)
also enumerate intersections for all triples of four-item masks.

```sh
D=docs/residual/reader-transfer/paired/substeps
python -BS -m unittest sss_tests.test_reader_row_first
python -BS -m tools.residual.reader_row_first 196608 | cmp - "$D/row-first-196608.csv"
```

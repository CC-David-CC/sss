# Staged packet readers at 49,152 updates

**One seed improved late on BA, the operation order omitted
from practice. None retained a strict BA group across the
last two checkpoints.** On fresh tables, 7612 rose from 23 to
246 correct BA answers out of 576. Its strict count rose from
one to 78. The one earlier success was lost. Seeds 7613 and
7614 finished with 47 and 52 correct BA answers and zero strict
groups. This does not establish sustained delayed generalization.

## What changed after the first composition checkpoint?

The three 30,451,712-parameter readers completed the
[registered staged schedule](../../SUBSTEPS.md) on the same
stack. Each saw 12,288 single-read updates, 12,288 field
updates and 24,576 updates composing AA, AB and BB. BA never
appeared in practice. These development panels use 64 practice
tables, 48 original validation tables and 48 additional tables
introduced at the start of SUBSTEPS. The fresh panel measures
transfer outside practice and was scored repeatedly.

Exact is the stopped answer on the original request. Strict
requires all six views. Kept counts groups strict both here
and at [36,864](COMPOSITION.md). Lost and New give the other
transitions. Even for familiar AA, AB and BB originals, two
thirds of [six-view groups](../BA-VIEWS.md) have a BA edit.
These groups alone cannot measure familiar acquisition.

|Seed|Programs|Panel|N|Exact|Strict|Kept|Lost|New|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|practice|2304|2288|1141|746|40|395|
|7612|familiar|validation|1728|1716|869|564|25|305|
|7612|familiar|fresh|1728|1693|853|549|45|304|
|7612|omitted|practice|768|304|101|0|0|101|
|7612|omitted|validation|576|232|71|0|1|71|
|7612|omitted|fresh|576|246|78|0|1|78|
|7613|familiar|practice|2304|410|0|0|0|0|
|7613|familiar|validation|1728|177|0|0|0|0|
|7613|familiar|fresh|1728|170|0|0|0|0|
|7613|omitted|practice|768|55|0|0|0|0|
|7613|omitted|validation|576|42|0|0|0|0|
|7613|omitted|fresh|576|47|0|0|0|0|
|7614|familiar|practice|2304|310|0|0|0|0|
|7614|familiar|validation|1728|150|0|0|0|0|
|7614|familiar|fresh|1728|170|0|0|0|0|
|7614|omitted|practice|768|56|0|0|0|0|
|7614|omitted|validation|576|41|0|0|0|0|
|7614|omitted|fresh|576|52|0|0|0|0|

For 7612, familiar originals fell from 1,727 to 1,693 on
fresh tables. Strict familiar performance rose from 594 to 853
with 549 retained, 45 lost and 304 new successes. The other
readers answered only 410 and 310 of 2,304 familiar practice
originals correctly. These are failures of acquisition even
before asking about transfer to BA. The first seed answered
2,302 practice originals at 36,864 and 2,288 at 49,152.

### Does the answer change for the right reason?

For each fresh edit below the first count is correct stopped
answers on both requests. The next counts any changed response,
including changes in stop. Changed keys and changed first or
second operations require a different answer. Reordering the
table or taking the alternative path must preserve the answer.

|Seed|Programs|Key|Flips|Op 1|Flips|Op 2|Flips|Order|Flips|Alt|Flips|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|1668|1721|1360|1694|1363|1436|1682|46|1358|366|
|7612|omitted|105|542|240|554|245|284|205|97|238|338|
|7613|familiar|15|1424|8|1366|11|1254|100|739|27|1467|
|7613|omitted|1|398|4|422|5|376|26|250|7|507|
|7614|familiar|15|947|26|1238|11|909|126|471|29|1437|
|7614|omitted|2|423|4|294|1|285|40|186|9|477|

Compare AB and BA directly on identical tables and keys.
The correct endpoints differ in 508 of 576 pairs and coincide
in 68. Both requires both stopped answers. Flipping on the
equal subset is always a failure.

|Seed|Endpoints|N|Flips|Both|
|---:|---:|---:|---:|---:|
|7612|equal|68|42|26|
|7612|different|508|501|217|
|7613|equal|68|57|2|
|7613|different|508|421|1|
|7614|equal|68|59|2|
|7614|different|508|405|2|

For 7612 the number of correct pairs on different endpoints
rose from 21 to 217. The model still changed its answer on
42 of 68 equal endpoints. Correct BA key contrasts rose from
one to 105. Reordering the table changed 97 BA responses, up
from 42, despite a rise from 16 to 205 correct invariant pairs.
The decline in stability matters even when more answers are right.

### Where does the second lookup fail?

Row 1 and Row 2 count correct native locations at blocks four
and six of eight. Both and First only partition the requests
where the first row is right. Each following Exact column counts
correct original answers in that subset. Trace uses the auxiliary
head at the same depths. Margin is the mean true-symbol logit
minus the largest wrong logit. All counts are on fresh originals.

|Seed|Programs|Row 1|Row 2|Both|Exact|First only|Exact|Trace 1|Trace 2|Stop|Margin|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|1708|1709|1708|1693|0|0|1711|238|1713|12.335|
|7612|omitted|565|260|260|236|305|10|534|29|575|-2.576|
|7613|familiar|1725|152|152|23|1573|146|1718|139|1728|-0.619|
|7613|omitted|506|0|0|0|506|42|532|0|576|-0.966|
|7614|familiar|1720|159|158|12|1562|156|1721|133|1728|-0.544|
|7614|omitted|189|1|0|0|189|18|249|43|576|-0.672|

On BA, each row below evaluates the same 576 requests at one
depth. The final answer comes from block eight. Key and Order
distance are mean Euclidean distances between prompt states on
a changed key or reordered table. Neither distance supplies an
intermediate key. A high row count or a large state change does
not demonstrate causal use of the selected evidence.

|Seed|Block|Row 1|Row 2|Trace 1|Trace 2|Exact|Margin|Key distance|Order distance|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|2|0|48|548|3|47|-2.47|156.1|546.9|
|7612|4|565|0|534|5|9|-3.88|8908.3|757.9|
|7612|6|35|260|47|29|77|-3.06|13691.3|2369.0|
|7612|8|145|15|48|32|246|-2.58|23752.0|4983.9|
|7613|2|27|0|512|2|48|-0.48|279.2|4674.0|
|7613|4|506|0|532|0|49|-0.69|1490.9|4850.7|
|7613|6|49|0|74|0|49|-0.76|2785.2|4730.1|
|7613|8|401|2|155|0|47|-0.97|4972.8|5179.0|
|7614|2|0|3|145|30|48|-0.52|1348.3|8891.3|
|7614|4|189|28|249|23|45|-0.51|2455.4|9048.2|
|7614|6|11|1|14|43|50|-0.62|3400.0|9015.3|
|7614|8|23|39|19|44|52|-0.67|3557.2|9026.2|

The clearest change on BA was the second native location for
7612, up from 22 to 260. At the endpoint it answered 236 of
260 correctly when both rows were right, against 10 of 305
with only the first right. The second trace identified 29 of
576. The trace and native measurements capture different behavior.
The first row regressed from 576 to 565. For 7613 and 7614,
neither reader found both rows on any fresh BA original.

## Did the separate skills survive?

No reader recovered a strict fresh single-read group at any of
the eight composition probes. All three continued to find the
right row at block four on over 95% of originals at 49,152.
None answered a destination or next-key original correctly.
The late BA improvement in 7612 coexisted with loss of the
separately prompted skills.

Each interval contains 3,072 composition updates. C loss is mean
practice cross-entropy on answer and stop. The other columns test
one read on 1,152 fresh originals. Row is the correct block-four
location. Strict needs all five views. Kept, Lost and New refer
to the previous 3,072-update reading.

|Seed|Step|C loss|Row|Symbol|Stop|Exact|Strict|Kept|Lost|New|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|39936|0.0635|1149|112|1152|112|0|0|0|0|
|7612|43008|0.0475|1152|71|1152|71|0|0|0|0|
|7612|46080|0.0395|1151|120|1152|120|0|0|0|0|
|7612|49152|0.0591|1099|105|1142|105|0|0|0|0|
|7613|39936|1.2248|1061|89|1152|89|0|0|0|0|
|7613|43008|1.2157|852|93|1152|93|0|0|0|0|
|7613|46080|1.2126|1111|106|1147|105|0|0|0|0|
|7613|49152|1.1989|1125|83|1152|83|0|0|0|0|
|7614|39936|1.2441|1148|96|1152|96|0|0|0|0|
|7614|43008|1.2364|1118|109|1152|109|0|0|0|0|
|7614|46080|1.2315|1096|86|1152|86|0|0|0|0|
|7614|49152|1.2268|1132|106|1152|106|0|0|0|0|

Value, Destination and Next key require a stopped original
response. Conflict strict requires both destination and next
key on all views for the 1,072 requests where the fields differ.
Final uses the reader's emitted key from prompt 30 to supply the
second call on BA. Shift displaces that key, Original reuses the
input key and Path strict requires both answers across all views.
This [external loop](FIELDS.md) provides the control flow.

|Seed|Value|Destination|Next key|Conflict strict|Final|Shift|Original|Path strict|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|105|0|0|0|0|0|15|0|
|7613|83|0|0|0|0|0|48|0|
|7614|106|0|0|0|0|0|45|0|

## Controls and limits

The solver, shortcuts and uninformative controls use the same
fresh originals. Blind masks the input and Shift moves predictions
between tables. ID returns the starting key. First and Last apply
a single operation. AB fixes the program. Reverse runs it backwards.

|Seed|Programs|Solver|Constant|Blind|Shift|ID|First|Last|AB|Reverse|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|1728|144|144|160|238|129|144|576|1220|
|7612|omitted|576|48|48|39|43|53|38|68|68|
|7613|familiar|1728|144|144|189|238|129|144|576|1220|
|7613|omitted|576|48|48|53|43|53|38|68|68|
|7614|familiar|1728|144|144|162|238|129|144|576|1220|
|7614|omitted|576|48|48|46|43|53|38|68|68|

Below, Distinct and Mode count distinct generated response pairs
and the most frequent pair's count over 10,368 familiar or 3,456 BA
views. The control columns count strict groups. Gate is the
registered 90% retained criterion on **each** validation panel.

|Seed|Programs|Distinct|Mode|Solver|Constant|Blind|Shift|ID|First|Last|AB|Reverse|Gate|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|25|893|1728|0|0|0|0|0|0|0|33|False|
|7612|omitted|24|326|576|0|0|0|0|0|0|0|11|False|
|7613|familiar|12|3007|1728|0|0|0|0|0|0|0|33|False|
|7613|omitted|12|1128|576|0|0|0|0|0|0|0|11|False|
|7614|familiar|11|5036|1728|0|0|0|0|0|0|0|33|False|
|7614|omitted|11|1044|576|0|0|0|0|0|0|0|11|False|

Only 7612 beat the reversed-program control on strict BA at
this endpoint. All three failed the retained gate. Output
diversity alone did not imply correct contrasts. With three
seeds and repeated tables, these are within-run changes. The
onset of the 7612 rise within the last block is unknown and
its persistence requires another fixed measurement. Sequence,
direct and interleaved controls are separate. This cohort
cannot establish an effect of architecture or curriculum order.

## Retained groups and cost

Measure strict successes present at both composition boundaries
that were absent at 24,576. Given K retained groups, B earlier
successes and N total groups, the count is bounded by
`max(0, K - B)` and `min(K, N - B)`. Matching bounds give
an exact count without revealing membership. Divide by all four
blocks' elapsed seconds. Charged also adds every archive timer
as a conservative cost because some writing and verification
overlap. Neither includes time queued between launches.

|Seed|Programs|Low|High|Low/s|High/s|Charged low/s|Charged high/s|
|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|549|549|0.3534|0.3534|0.3253|0.3253|
|7612|omitted|0|0|0.0000|0.0000|0.0000|0.0000|
|7613|familiar|0|0|0.0000|0.0000|0.0000|0.0000|
|7613|omitted|0|0|0.0000|0.0000|0.0000|0.0000|
|7614|familiar|0|0|0.0000|0.0000|0.0000|0.0000|
|7614|omitted|0|0|0.0000|0.0000|0.0000|0.0000|

Seconds below cover the last 12,288 updates except the last three
columns, which sum each named measurement over all four blocks.
Replay repeats the incoming full boundary and Split includes the
rollback check. Training includes batch transfer in the last block.
Each complete trajectory processed 39,321,600 input positions.

|Seed|Setup|Restore|Replay|Split|Train|Probe|Save|Elapsed|Archive|All train|All elapsed|All archive|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|2.21|3.86|50.47|7.68|232.50|61.70|38.44|396.94|42.07|917.33|1553.36|134.55|
|7613|2.21|3.88|50.40|7.77|234.28|61.73|10.59|370.94|16.83|916.40|1516.28|103.70|
|7614|2.17|3.89|49.93|8.26|233.93|61.62|4.29|364.17|10.42|919.13|1464.40|48.69|

## Reproduction

Use the [generator](../../../../../sss/suites/ascii_school/reader_substeps.py),
[permutation oracle](../../../../../sss/suites/ascii_school/reader_compose.py)
and the [four-block procedure](../../SUBSTEPS.md) with seeds 7612,
7613 and 7614. Single reads used `b5526e1`, fields `5733c2b`
and both composition blocks `9b093bd`. For the final call, give
the [comparison runner](../../../../../sss_integration/reader_substeps_compare.py)
the corresponding 36,864 parent, its receipt and verified input
frames, and set the cumulative endpoint to 49,152. Preserve the
[earlier attempts](../../SUBSTEPS.md#implementation-and-the-original-7612-failure).
The table reader has no general text interface. Level 0 and
session lessons were unmeasured. Blind tests stayed sealed.

[7612](compare-7612-packet-staged-49152.json) ·
[7613](compare-7613-packet-staged-49152.json) ·
[7614](compare-7614-packet-staged-49152.json) ·
[Aggregate checks](../../../../../tools/residual/reader_substeps_compare.py) ·
[Trajectory checks](../../../../../tools/residual/reader_substeps_trajectories.py)

```sh
python -BS -m tools.residual.reader_substeps_trajectories packet staged
python -BS -m unittest sss_tests.test_reader_substep_trajectories
python -B -m unittest sss_integration.test_reader_substeps_compare
```

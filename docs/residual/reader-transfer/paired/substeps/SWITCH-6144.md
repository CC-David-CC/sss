# Which two-read answers persisted after 6,144 composition updates?

**The earlier switch kept 480 strict familiar groups across
the two readings. One seed accounted for 470 of them.** The
later switch kept 16, all from 7613. Neither schedule kept
any strict BA group. These are adjacent readings on fresh
development tables at 3,072 and 6,144 composition updates.
The [primary comparisons](../../SUBSTEPS-FIELD-SWITCH.md)
require longer intervals and remain open.

Each pair saw the same 49,152 composition examples including
repeats. The late arm spent an additional 19,660,800 training
positions on field practice. Weights and optimizer state both
changed. Each difference below is late minus early. Additional
field practice had mixed effects on familiar answers, from
756 fewer correct originals to 197 more. For 7612, the
[first reading](SWITCH-49152-52224.md) favored the later
switch by 485, but the second favored the earlier one by 150.

|Seed|Family|Row 2 early|Late|Δ|Exact at both early|Late|Δ|Exact early|Late|Δ|Strict early|Late|Δ|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|1239|1049|-190|893|683|-210|923|773|-150|40|17|-23|
|7612|omitted|0|0|0|0|0|0|25|31|6|0|0|0|
|7613|familiar|1271|1388|117|983|1185|202|1006|1203|197|74|135|61|
|7613|omitted|58|0|-58|14|0|-14|69|16|-53|0|0|0|
|7614|familiar|1728|1402|-326|1722|936|-786|1722|966|-756|612|42|-570|
|7614|omitted|0|0|0|0|0|0|47|59|12|3|2|-1|

## Did finding both rows lead to a correct answer?

![Location and answer outcomes by switch and seed](switch-locations-6144.svg)

The chart partitions fresh originals by the top locations at
blocks four and six and the final stopped answer. For example,
after the later switch, 7614 missed the first location on all
576 BA requests at the second reading. It still answered 59
correctly. Counting those as successful two-row retrievals
would overstate the evidence. The colors describe co-occurrence.
They cannot tell us how forcing a different location would
change the answer.

This [breakdown](../../../../../tools/residual/reader_substeps_switch_chart.py)
was added after inspecting these two pairs. To regenerate the
figure, run `python -BS -m tools.residual.reader_substeps_switch_chart 6144`.
The [tests](../../../../../sss_tests/test_reader_substep_switch_chart.py)
reconcile the five outcomes with the original counts.

## What changed for 7614?

After the earlier switch, 7614 found both rows on all 1,728
fresh familiar requests. It answered 1,722 originals correctly
and got both answers right on 1,716 key edits and 1,716 row
reorderings. Only 1,189 alternative paths had both answers
correct. Some edits cross program families. A high original
score does not guarantee success across those changes.

On omitted BA the same reader found the second row **zero**
times. It changed 448 responses after a key edit, but only
four pairs were both correct. No reader beat the reversed
operation control on strict BA groups. All six readers failed
the strict single-read positive and gave zero correct next keys.
Those failures limit any claim about retaining and reusing a
previously learned operation.

## What each reader could still do

Practice counts stopped originals on familiar tables, with
2,304 familiar and 768 BA requests. BA requests were excluded
from all updates. Replay uses the original validation tables.
Fresh uses 48 additional development tables. Each evaluation
panel contains 1,728 familiar requests and 576 BA requests.
From Row 1 onward, the columns refer to fresh tables.

Row 1 and Row 2 use native top locations at blocks four and
six respectively. Exact there requires the correct stopped
answer and both locations correct. Symbol counts correct
first outputs, bounded when stops failed. Strict requires
[all six views](../BA-VIEWS.md). Kept, lost and new refer to
the preceding wave in the same history.

### Earlier switch at 24,576, read at 30,720

|Seed|Family|Practice|Replay|Replay strict|Row 1|Row 2|Both|Exact there|Symbol|Stop|Fresh|Strict|Kept|Lost|New|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|1277|874|33|1637|1239|1235|893|923|1728|923|40|0|0|40|
|7612|omitted|56|44|1|542|0|0|0|25|576|25|0|0|0|0|
|7613|familiar|1409|984|56|1728|1271|1271|983|1006–1051|1683|1006|74|10|38|64|
|7613|omitted|85|53|0|251|58|27|14|69–74|571|69|0|0|0|0|
|7614|familiar|2297|1719|605|1728|1728|1728|1722|1722|1728|1722|612|470|30|142|
|7614|omitted|58|40|4|246|0|0|0|47|576|47|3|0|1|3|

### Later switch at 49,152, read at 55,296

|Seed|Family|Practice|Replay|Replay strict|Row 1|Row 2|Both|Exact there|Symbol|Stop|Fresh|Strict|Kept|Lost|New|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|1142|771|32|1703|1049|1046|683|773|1728|773|17|0|11|17|
|7612|omitted|42|55|0|355|0|0|0|31|576|31|0|0|1|0|
|7613|familiar|1681|1227|134|1655|1388|1387|1185|1203|1728|1203|135|16|30|119|
|7613|omitted|15|11|0|548|0|0|0|16|576|16|0|0|0|0|
|7614|familiar|1325|991|56|1722|1402|1401|936|966–988|1706|966|42|0|2|42|
|7614|omitted|73|44|1|0|0|0|0|59–66|569|59|2|0|0|2|

## Isolated reads and external reuse

Prompt 26 asks for the value, 29 for the destination and 30
for the value recoded as a key. Each has 1,152 fresh originals.
Row uses block four. V counts strict value groups and Field
counts strict choices on 1,072 conflicts. The supplied loop
uses prompt 30 to bridge two calls on BA. First and Both calls
count correct originals, and Path strict requires both calls on
every view. Shift and Start give final exact answers after
substituting an offset key or the original key.

### Earlier switch

|Seed|Prompt|Row|Symbol|Stop|Exact|Symbol only|Stop only|Neither|Strict|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|26|1092|63|1152|63|0|1089|0|0|
|7612|29|974|0|1152|0|0|1152|0|0|
|7612|30|1092|0|1152|0|0|1152|0|0|
|7613|26|1140|97|1128|96|1|1032|23|0|
|7613|29|1140|0|1128|0|0|1128|24|0|
|7613|30|1140|0|1128|0|0|1128|24|0|
|7614|26|1152|70|1152|70|0|1082|0|0|
|7614|29|1136|0|1152|0|0|1152|0|0|
|7614|30|1152|0|1152|0|0|1152|0|0|

|Seed|V|Lost|Field|Lost|First|Both calls|Path strict|Lost|Shift|Start|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|0|0|0|0|0|0|0|0|0|53|
|7613|0|0|0|0|0|0|0|0|0|22|
|7614|0|0|0|0|0|0|0|0|0|27|

### Later switch

|Seed|Prompt|Row|Symbol|Stop|Exact|Symbol only|Stop only|Neither|Strict|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|26|1136|57|1152|57|0|1095|0|0|
|7612|29|1136|1|1152|1|0|1151|0|0|
|7612|30|1136|0|1152|0|0|1152|0|0|
|7613|26|1097|64|1152|64|0|1088|0|0|
|7613|29|1097|0|1152|0|0|1152|0|0|
|7613|30|1097|0|1152|0|0|1152|0|0|
|7614|26|1109|65|1135|63|2|1072|15|0|
|7614|29|1108|0|1132|0|0|1132|20|0|
|7614|30|1109|0|1132|0|0|1132|20|0|

|Seed|V|Lost|Field|Lost|First|Both calls|Path strict|Lost|Shift|Start|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|0|0|0|0|0|0|0|0|0|48|
|7613|0|0|0|0|0|0|0|0|0|43|
|7614|0|0|0|0|0|0|0|0|0|16|

## Did the answer change for the right reason?

Key and operation edits change the correct answer. Order and
alternative paths preserve it. Each column counts pairs with
both stopped answers correct. Flips include stop changes.
Distinct and Mode count response types and the frequency of
the most common response across all six views. Repeated
counts originals where both reads target the same row.

The second table for each reader counts strict groups for the
solver and negative controls. Shift uses another table's
output. AB fixes the operations and Reverse swaps their order.

### Earlier switch

|Seed|Family|Key|Flips|Op 1|Flips|Op 2|Flips|Order|Flips|Alt|Flips|Distinct|Mode|Repeated|Exact there|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|485|1556|374|1606|438|1385|791|416|491|1022|12|1338|91|7|
|7612|omitted|0|505|10|518|8|281|15|146|13|528|12|475|0|0|
|7613|familiar|595|1614|397|1608|542|1589|884|338|543|963|42|1753|91|11|
|7613|omitted|4|363|55|516|36|481|14|410|49|489|31|896|0|0|
|7614|familiar|1716|1725|1189|1688|1195|1622|1716|9|1189|539|13|981|91|91|
|7614|omitted|4|448|47|536|47|472|21|222|47|529|12|391|0|0|

|Seed|Family|Solver|Constant|Blind|Shift|ID|First|Last|AB|Reverse|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|1728|0|0|0|0|0|0|0|33|
|7612|omitted|576|0|0|0|0|0|0|0|11|
|7613|familiar|1728|0|0|0|0|0|0|0|33|
|7613|omitted|576|0|0|0|0|0|0|0|11|
|7614|familiar|1728|0|0|0|0|0|0|0|33|
|7614|omitted|576|0|0|0|0|0|0|0|11|

### Later switch

|Seed|Family|Key|Flips|Op 1|Flips|Op 2|Flips|Order|Flips|Alt|Flips|Distinct|Mode|Repeated|Exact there|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|332|1597|214|1554|295|1341|709|292|460|823|11|1391|91|17|
|7612|omitted|1|483|12|520|13|287|17|202|16|521|11|497|0|0|
|7613|familiar|837|1653|598|1622|705|1209|1121|275|611|1027|12|1349|91|5|
|7613|omitted|0|558|10|532|5|111|11|100|11|543|12|432|0|0|
|7614|familiar|529|1615|337|1600|443|1626|822|433|534|882|22|1466|91|43|
|7614|omitted|10|515|39|536|29|532|44|178|44|510|21|511|0|0|

|Seed|Family|Solver|Constant|Blind|Shift|ID|First|Last|AB|Reverse|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|1728|0|0|0|0|0|0|0|33|
|7612|omitted|576|0|0|0|0|0|0|0|11|
|7613|familiar|1728|0|0|0|0|0|0|0|33|
|7613|omitted|576|0|0|0|0|0|0|0|11|
|7614|familiar|1728|0|0|0|0|0|0|0|33|
|7614|omitted|576|0|0|0|0|0|0|0|11|

## Evidence through the reader

Each block gives native and auxiliary top locations for
both rows on fresh originals, exact stopped answers and
strict groups. Margin is the mean true symbol logit minus
the best alternative. NLL is the mean symbol loss in nats.

### Earlier switch

|Seed|Family|Block|Row 1|Row 2|Trace 1|Trace 2|Exact|Strict|Margin|NLL|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|2|31|63|1634|86|144|0|-1.058|2.683|
|7612|familiar|4|1637|85|1634|87|119|0|-1.627|2.925|
|7612|familiar|6|6|1239|219|188|608|6|-0.633|1.933|
|7612|familiar|8|917|168|195|191|923|40|0.139|1.624|
|7612|omitted|2|9|39|533|1|48|0|-1.075|2.683|
|7612|omitted|4|542|0|537|2|44|0|-1.572|2.893|
|7612|omitted|6|1|0|36|1|36|0|-2.241|3.354|
|7612|omitted|8|220|0|72|2|25|0|-3.251|4.006|
|7613|familiar|2|105|134|1724|91|0|0|-16.887|16.892|
|7613|familiar|4|1728|91|1728|91|20|0|-11.438|11.653|
|7613|familiar|6|29|1271|211|160|682|16|-1.856|3.893|
|7613|familiar|8|382|62|151|163|1006|74|0.688|1.401|
|7613|omitted|2|2|46|434|2|0|0|-16.237|16.245|
|7613|omitted|4|251|27|256|1|1|0|-13.845|13.933|
|7613|omitted|6|42|58|47|0|34|0|-9.209|9.699|
|7613|omitted|8|26|36|57|0|69|0|-1.853|2.990|
|7614|familiar|2|104|133|1728|91|144|0|-2.171|3.391|
|7614|familiar|4|1728|91|1728|91|75|0|-2.674|4.010|
|7614|familiar|6|91|1728|89|230|1464|293|2.881|0.453|
|7614|familiar|8|416|72|71|215|1722|612|11.689|0.025|
|7614|omitted|2|8|46|545|0|48|0|-2.124|3.369|
|7614|omitted|4|246|24|371|0|53|0|-2.149|3.381|
|7614|omitted|6|62|0|16|0|47|2|-7.071|7.634|
|7614|omitted|8|107|23|26|0|47|3|-10.760|11.423|

### Later switch

|Seed|Family|Block|Row 1|Row 2|Trace 1|Trace 2|Exact|Strict|Margin|NLL|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|2|97|123|1706|90|144|0|-1.450|2.824|
|7612|familiar|4|1703|90|1700|89|143|0|-1.965|3.098|
|7612|familiar|6|10|1049|76|152|570|5|-0.676|1.991|
|7612|familiar|8|399|214|56|148|773|17|0.209|1.618|
|7612|omitted|2|48|0|487|0|48|0|-1.431|2.823|
|7612|omitted|4|355|0|502|0|43|0|-1.875|3.059|
|7612|omitted|6|2|0|0|0|44|0|-2.475|3.516|
|7612|omitted|8|115|26|0|0|31|0|-3.109|4.057|
|7613|familiar|2|18|42|1646|85|144|0|-2.495|3.418|
|7613|familiar|4|1655|91|1645|87|135|0|-2.689|3.691|
|7613|familiar|6|0|1388|108|161|478|1|-1.370|2.339|
|7613|familiar|8|41|101|110|174|1203|135|0.990|1.323|
|7613|omitted|2|2|46|543|0|48|0|-2.515|3.421|
|7613|omitted|4|548|0|542|0|43|0|-2.703|3.659|
|7613|omitted|6|0|0|25|0|28|0|-4.845|5.407|
|7613|omitted|8|25|24|39|0|16|0|-4.817|5.185|
|7614|familiar|2|48|0|1721|91|137|0|-1.666|3.082|
|7614|familiar|4|1722|91|1722|91|133|0|-1.741|3.087|
|7614|familiar|6|80|1402|235|157|692|13|-0.631|1.865|
|7614|familiar|8|487|80|297|170|966|42|0.378|1.313|
|7614|omitted|2|0|52|503|5|45|0|-1.684|3.096|
|7614|omitted|4|0|38|544|3|46|0|-1.752|3.085|
|7614|omitted|6|24|0|124|0|52|1|-2.854|3.909|
|7614|omitted|8|3|40|185|0|59|2|-2.740|3.657|

## Time to verified checkpoints

Seconds by seed include the prior endpoint replay, split
restart, training, assessment and save. Archive is the
separate verified transfer.

### Earlier switch

|Seed|Setup|Restore|Replay|Split|Train|Probe|Save|Run|Archive|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|5.67|38.96|445.27|4.53|361.87|445.51|2.86|1304.72|42|
|7613|5.86|38.49|445.62|4.34|356.31|446.27|2.84|1299.77|45|
|7614|5.66|38.34|445.34|4.27|370.05|445.80|3.13|1312.63|42|

### Later switch

|Seed|Setup|Restore|Replay|Split|Train|Probe|Save|Run|Archive|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|6.78|38.85|445.25|4.35|353.14|445.74|2.85|1297.01|41|
|7613|6.37|40.86|445.78|4.44|363.01|446.26|2.82|1309.59|40|
|7614|5.81|37.81|445.09|4.28|384.11|445.91|3.13|1326.19|41|

### Concurrent runs and retained groups

Wave spans the first launch through the last archive
acknowledgement. With prefix charges only the selected
fork's waves and its [field history](P4-PREFIX-CLOCK.md).
Elapsed counts shared work once and includes gaps and both
forks. Times are in seconds. The [clock rules](../../SUBSTEPS-FIELD-SWITCH.md#measuring-time-through-verified-archival)
also specify how interrupted field attempts enter the prefix.

|Fork|End|Gap|7612|7613|7614|Wave|Fork waves|With prefix|Elapsed|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|24576|27648|717|1371|1375|1407|1501|1501|10660|24604|
|49152|52224|12|1361|1372|1378|1478|1478|23864|26094|
|49152|55296|12|1364|1377|1392|1491|2969|25355|27597|
|24576|30720|14|1372|1375|1383|1483|2984|12143|29094|

Both rates use the sum of the three fresh Kept counts on
that line. A group can recur across waves. These rates
measure adjacent retention and do not establish sustained
acquisition across the registered milestones.

|Fork|End|Family|7612 kept|7613 kept|7614 kept|New|Lost|Kept/wave s|Kept/with prefix s|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|24576|27648|familiar|0|0|0|548|0|0.000000|0.000000|
|24576|27648|omitted|0|0|0|1|0|0.000000|0.000000|
|49152|52224|familiar|0|0|0|59|0|0.000000|0.000000|
|49152|52224|omitted|0|0|0|1|0|0.000000|0.000000|
|49152|55296|familiar|0|16|0|178|43|0.010731|0.000631|
|49152|55296|omitted|0|0|0|2|1|0.000000|0.000000|
|24576|30720|familiar|0|10|470|246|68|0.323668|0.039529|
|24576|30720|omitted|0|0|0|3|1|0.000000|0.000000|

## Reproduce

Use training revision `f64e611` and the [registered launch
instructions](../../SUBSTEPS-FIELD-SWITCH.md#reproduce-a-switch-block).
Use field endpoint and start 49152 and 52224 for the late run,
then 24576 and 27648 for the early run. Each reader used its
own verified parent, including optimizer history. All six
boundary replays, split restarts, CPU checks and archive
readbacks passed. Assessments used development data only.

[Earlier aggregate](switch-24576-30720.jsonl) ·
[Later aggregate](switch-49152-55296.jsonl) ·
[Clock](switch-clock-4.jsonl) ·
[Generator](../../../../../sss/suites/ascii_school/reader_substeps_field_switch.py) ·
[Runner](../../../../../sss_integration/reader_substeps_p4.py) ·
[Audit](../../../../../tools/residual/reader_substeps_field_switch.py) ·
[Clock audit](../../../../../tools/residual/reader_substeps_switch_clock.py)

```sh
python -BS -m tools.residual.reader_substeps_field_switch 24576 30720
python -BS -m tools.residual.reader_substeps_field_switch 49152 55296 --pair
python -BS -m tools.residual.reader_substeps_switch_clock 4
python -BS -m unittest sss_tests.test_reader_substep_switch_clock sss_tests.test_reader_substep_switch_report
```

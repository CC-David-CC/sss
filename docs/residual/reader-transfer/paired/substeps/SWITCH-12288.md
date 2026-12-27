# What did the readers learn after 12,288 composition updates?

**Longer field practice helped one reader and hurt two on
familiar requests. None transferred reliably to BA.** On
the same 1,728 fresh familiar originals, the later switch
cost 7612 and 7614 respectively 353 and 80 correct answers.
Seed 7613 gained 156. The direction for each seed also held
on the original validation tables and on fresh key edits.

The best fresh BA score across six readers was **two of 576**
strict groups, below the reversed-operation shortcut's 11.
Every reader retained zero strict BA groups from the
[previous reading](SWITCH-9216.md). The solver passed every
group. All six readers scored zero strict on the three
isolated field prompts, even though block four located at
least 1,091 of 1,152 records for every prompt. Previously
learned single reads and familiar two-read acquisition must
therefore be tracked separately.

This fourth reading uses development data.
Each seed saw the same 98,304 composition examples including
repeats in each history. The later switch used 19,660,800
more training positions for field practice. All changes in the
table are later minus earlier. This is the first of two readings
for [retention at equal composition exposure](../../SUBSTEPS-FIELD-SWITCH.md#comparisons-fixed-before-the-switch).
That comparison requires the same groups to pass again at
24,576 composition updates. The equal-total comparison also
remains open.

|Seed|Family|Row 2 early|Late|Δ|Exact at both early|Late|Δ|Exact early|Late|Δ|Strict early|Late|Δ|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|1503|1304|-199|1376|904|-472|1413|1060|-353|257|80|-177|
|7612|omitted|0|0|0|0|0|0|10|44|34|0|0|0|
|7613|familiar|1654|1682|28|1442|1603|161|1456|1612|156|304|434|130|
|7613|omitted|0|0|0|0|0|0|36|6|-30|1|0|-1|
|7614|familiar|1713|1576|-137|1710|1574|-136|1711|1631|-80|585|467|-118|
|7614|omitted|32|0|-32|2|0|-2|46|7|-39|2|0|-2|

## Where did correct answers and locations coincide?

![Location and answer outcomes for all four matched readings](switch-locations-12288.svg)

The later 7613 reader found the first row on all 576 BA
requests and the second on none. On familiar requests it
found both rows 1,682 times and gave 1,603 correct answers
on those cases. All six of its correct BA answers came with
a second-row miss. The earlier 7613 reader also missed every
second row on BA, but missed the stop on 24 BA originals.
Its symbol-only score lies between 36 and 60.

Only the earlier 7614 reader found any correct BA second
rows, 32 in all. It located both on 26 originals and answered
just two of those correctly. On familiar requests it answered
1,710 of the 1,712 with both locations correct. Top attention
alone cannot show what information the reader used. The
[separate key intervention](KEYS.md) examined other checkpoints.
The intermediate key here remains unknown.

## Which programs account for strict retention?

Each program has 576 groups per panel. Prior and Now refer to
9,216 and 12,288 composition updates. Kept requires all six views
correct at both readings.

On fresh tables, AB accounted for 690 of 703 familiar groups
retained by the earlier readers and all 627 retained by the
later readers. AB can pass the [six views](SWITCH-PROGRAMS.md)
without a BA answer. In the earlier 7614 reader, BB appeared
stable at 45 strict groups at each reading. Only 13 were the
same groups. Its familiar originals fell from 1,728 to 1,711,
and strict AB fell from 576 to 536.

|Seed|Panel|Switch|AA prior|Now|Kept|AB prior|Now|Kept|BB prior|Now|Kept|BA prior|Now|Kept|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|validation|24576|0|0|0|148|249|84|5|1|0|0|0|0|
|7612|validation|49152|0|0|0|45|67|20|4|4|0|0|0|0|
|7612|fresh|24576|0|0|0|139|254|95|4|3|0|1|0|0|
|7612|fresh|49152|1|0|0|58|71|22|0|9|0|0|0|0|
|7613|validation|24576|0|0|0|106|263|56|6|22|0|0|0|0|
|7613|validation|49152|0|0|0|260|424|184|2|0|0|0|0|0|
|7613|fresh|24576|0|1|0|103|284|59|3|19|0|0|1|0|
|7613|fresh|49152|0|0|0|273|431|200|2|3|0|0|0|0|
|7614|validation|24576|1|1|0|576|548|548|41|35|3|0|1|0|
|7614|validation|49152|2|0|0|417|466|394|25|9|0|0|0|0|
|7614|fresh|24576|3|4|0|576|536|536|45|45|13|0|2|0|
|7614|fresh|49152|2|0|0|415|465|405|14|2|0|1|0|0|

### Does a wrong BA answer reproduce AB?

Pair AB and BA on each key and table. Equal and Different
refer to the oracle answers. Both requires two correct stopped
answers. Reverse min and Max bound how many wrong BA answers
match the correct AB answer where the targets differ.

For early 7614, 508 fresh pairs had different targets. The
reader changed its answer on 462 and answered both correctly
on 41. Between 29 and 63 wrong BA answers matched the right
AB answer. Even the upper bound leaves most errors unexplained.
Changing the BA key also moved this reader's response 462
times, but both answers were right only four times. These
are different comparisons with the same flip count.

|Seed|Panel|Switch|Familiar|BA|AB errors ≤|Equal|Flips|Both|Different|Flips|Both|Reverse min|Max|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|validation|24576|1415|9|313|51|50|0|525|513|9|0|325|
|7612|validation|49152|1075|38|509|51|47|0|525|474|24|0|501|
|7612|fresh|24576|1413|10|315|68|64|3|508|497|5|0|326|
|7612|fresh|49152|1060|44|505|68|61|2|508|458|27|0|481|
|7613|validation|24576|1423|40|305|51|49|2|525|481|28|0|349|
|7613|validation|49152|1610|1|118|51|50|0|525|518|1|0|125|
|7613|fresh|24576|1456|36|272|68|66|2|508|455|28|0|325|
|7613|fresh|49152|1612|6|116|68|68|0|508|502|6|0|122|
|7614|validation|24576|1718|37|10|51|48|3|525|486|33|29|49|
|7614|validation|49152|1635|12|93|51|48|3|525|509|9|0|109|
|7614|fresh|24576|1711|46|17|68|64|4|508|462|41|29|63|
|7614|fresh|49152|1631|7|97|68|64|3|508|490|2|0|115|

### Matched groups and tables

Shared, Early only, Late only and Neither classify each group
by adjacent retention. Wins, ties and losses count tables where
the later switch kept more, as many or fewer groups than the
earlier switch. The 48 tables recur across programs and seeds.

The late 7613 reader retained more AB groups on 43 tables
and fewer on two. For 7614 the later reader won no tables
and lost 46 on AB. The differences across seeds preclude a
common direction. Including the field prefix, the earlier
readers retained 0.0465 familiar groups per second compared
with 0.0221 for the later readers across this last interval.
Neither schedule delivered retained BA successes. These are
descriptive rates over the three concurrent runs.

|Seed|Panel|Program|Shared|Early only|Late only|Neither|Late minus early|Wins|Ties|Losses|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|validation|AA|0|0|0|576|0|0|48|0|
|7612|validation|AB|3|81|17|475|-64|4|12|32|
|7612|validation|BB|0|0|0|576|0|0|48|0|
|7612|validation|BA|0|0|0|576|0|0|48|0|
|7612|fresh|AA|0|0|0|576|0|0|48|0|
|7612|fresh|AB|5|90|17|464|-73|4|8|36|
|7612|fresh|BB|0|0|0|576|0|0|48|0|
|7612|fresh|BA|0|0|0|576|0|0|48|0|
|7613|validation|AA|0|0|0|576|0|0|48|0|
|7613|validation|AB|27|29|157|363|128|41|4|3|
|7613|validation|BB|0|0|0|576|0|0|48|0|
|7613|validation|BA|0|0|0|576|0|0|48|0|
|7613|fresh|AA|0|0|0|576|0|0|48|0|
|7613|fresh|AB|27|32|173|344|141|43|3|2|
|7613|fresh|BB|0|0|0|576|0|0|48|0|
|7613|fresh|BA|0|0|0|576|0|0|48|0|
|7614|validation|AA|0|0|0|576|0|0|48|0|
|7614|validation|AB|374|174|20|8|-154|2|1|45|
|7614|validation|BB|0|3|0|573|-3|0|45|3|
|7614|validation|BA|0|0|0|576|0|0|48|0|
|7614|fresh|AA|0|0|0|576|0|0|48|0|
|7614|fresh|AB|380|156|25|15|-131|0|2|46|
|7614|fresh|BB|0|13|0|563|-13|0|35|13|
|7614|fresh|BA|0|0|0|576|0|0|48|0|

## Within-program changes

The [edit audit](SWITCH-EDITS.md) compares stopped answers for
the original, a changed key and reordered rows. Both right
refers first to keys, then to order. Three requires all three
answers correct. Located additionally requires both original
locations correct. Kept three uses both adjacent readings.
Ranges give logical bounds where paired counts were unavailable.

### Fresh development tables

|Seed|Family|Switch|Original|Key flips|Both right|Both wrong flips|Order same|Both right|Same wrong|Three|Located|Kept three|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|24576|1413|1677|1155|6–57|1571|1351|220|1093–1155|1056–1155|169–895|
|7612|familiar|49152|1060|1645|643|168–251|1510|959|551|542–643|386–643|22–523|
|7612|omitted|24576|10|571|0|551–556|535|8|527|0|0|0|
|7612|omitted|49152|44|426|1|339–425|416|31|385|0–1|0|0|
|7613|familiar|24576|1456|1704|1303|95–119|1466|1338|128|1185–1303|1171–1303|206–820|
|7613|familiar|49152|1612|1708|1499|0–3|1673|1587|86|1474–1499|1465–1499|927–1215|
|7613|omitted|24576|36|409|1|338–408|351|22|329|1|0|0–1|
|7613|omitted|49152|6|567|0|555–564|534|2|532|0|0|0|
|7614|familiar|24576|1711|1725|1694|0|1704|1703|1|1686–1694|1685–1694|1686–1694|
|7614|familiar|49152|1631|1708|1535|0–1|1693|1614|79|1518–1535|1461–1535|1213–1437|
|7614|omitted|24576|46|462|4|374–458|295|24|271|2–4|0–2|0|
|7614|omitted|49152|7|555|0|541–555|491|1|490|0|0|0|

### Original validation tables

|Seed|Family|Switch|Original|Key flips|Both right|Both wrong flips|Order same|Both right|Same wrong|Three|Located|Kept three|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|24576|1415|1686|1156|12–54|1584|1363|221|1104–1156|1053–1156|188–905|
|7612|familiar|49152|1075|1637|648|135–226|1520|1003|517|576–648|430–648|20–491|
|7612|omitted|24576|9|563|1|546–559|520|3|517|0–1|0|0|
|7612|omitted|49152|38|417|0|341–417|412|24|388|0|0|0|
|7613|familiar|24576|1423|1690|1252|96–134|1375|1285|90|1114–1252|1090–1252|108–808|
|7613|familiar|49152|1610|1706|1493|0–1|1648|1581|67|1464–1493|1458–1493|892–1205|
|7613|omitted|24576|40|439|4|363–435|317|23|294|0–4|0|0–2|
|7613|omitted|49152|1|569|0|567–569|545|1|544|0|0|0|
|7614|familiar|24576|1718|1725|1708|0|1706|1705|1|1695–1705|1694–1705|1695–1705|
|7614|familiar|49152|1635|1716|1543|0–1|1693|1624|69|1532–1543|1460–1543|1231–1440|
|7614|omitted|24576|37|468|2|396–466|293|13|280|1–2|0–2|0–2|
|7614|omitted|49152|12|557|0|533–552|491|6|485|0|0|0|

### Practice tables

|Seed|Family|Switch|Original|Key flips|Both right|Both wrong flips|Order same|Both right|Same wrong|Three|Located|Kept three|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|24576|1987|2262|1709|0–39|2099|1886|213|1608–1709|1509–1709|403–1225|
|7612|familiar|49152|1671|2207|1195|60–157|2014|1529|485|1053–1195|776–1195|52–826|
|7612|omitted|24576|12|752|0|728–744|690|5|685|0|0|0|
|7612|omitted|49152|51|572|4|474–568|558|39|519|2–4|0|0|
|7613|familiar|24576|2087|2273|1887|0–17|1997|1876|121|1676–1876|1653–1876|523–1227|
|7613|familiar|49152|2160|2278|2021|0–5|2206|2122|84|1983–2021|1972–2021|1271–1641|
|7613|omitted|24576|62|559|4|439–555|442|31|411|1–4|0|0–2|
|7613|omitted|49152|8|755|1|740–753|710|2|708|0–1|0|0|
|7614|familiar|24576|2282|2301|2260|0|2275|2273|2|2251–2260|2250–2260|2251–2260|
|7614|familiar|49152|2266|2296|2228|0|2280|2254|26|2216–2228|2042–2092|1849–1950|
|7614|omitted|24576|57|622|3|511–619|426|31|395|1–3|0–3|0–2|
|7614|omitted|49152|10|754|0|734–748|662|3|659|0|0|0|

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

### Earlier switch at 24,576, read at 36,864

|Seed|Family|Practice|Replay|Replay strict|Row 1|Row 2|Both|Exact there|Symbol|Stop|Fresh|Strict|Kept|Lost|New|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|1987|1415|250|1728|1503|1503|1376|1413|1728|1413|257|95|48|162|
|7612|omitted|12|9|0|576|0|0|0|10|576|10|0|0|1|0|
|7613|familiar|2087|1423|285|1728|1654|1654|1442|1456–1563|1621|1456|304|59|47|245|
|7613|omitted|62|40|0|435|0|0|0|36–60|552|36|1|0|0|1|
|7614|familiar|2282|1718|584|1713|1713|1712|1710|1711|1728|1711|585|549|75|36|
|7614|omitted|57|37|1|345|32|26|2|46|576|46|2|0|0|2|

### Later switch at 49,152, read at 61,440

|Seed|Family|Practice|Replay|Replay strict|Row 1|Row 2|Both|Exact there|Symbol|Stop|Fresh|Strict|Kept|Lost|New|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|1671|1075|71|1728|1304|1304|904|1060|1728|1060|80|22|37|58|
|7612|omitted|51|38|0|574|0|0|0|44|576|44|0|0|0|0|
|7613|familiar|2160|1610|424|1728|1682|1682|1603|1612|1728|1612|434|200|75|234|
|7613|omitted|8|1|0|576|0|0|0|6|576|6|0|0|0|0|
|7614|familiar|2266|1635|475|1728|1576|1576|1574|1631|1728|1631|467|405|26|62|
|7614|omitted|10|12|0|551|0|0|0|7|576|7|0|0|1|0|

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
|7612|26|1152|86|1152|86|0|1066|0|0|
|7612|29|1152|0|1152|0|0|1152|0|0|
|7612|30|1152|0|1152|0|0|1152|0|0|
|7613|26|1091|109|1086|100|9|986|57|0|
|7613|29|1091|0|1086|0|0|1086|66|0|
|7613|30|1091|0|1087|0|0|1087|65|0|
|7614|26|1151|86|1152|86|0|1066|0|0|
|7614|29|1151|0|1152|0|0|1152|0|0|
|7614|30|1152|0|1152|0|0|1152|0|0|

|Seed|V|Lost|Field|Lost|First|Both calls|Path strict|Lost|Shift|Start|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|0|0|0|0|0|0|0|0|0|17|
|7613|0|0|0|0|0|0|0|0|0|7|
|7614|0|0|0|0|0|0|0|0|0|46|

### Later switch

|Seed|Prompt|Row|Symbol|Stop|Exact|Symbol only|Stop only|Neither|Strict|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|26|1152|54|1152|54|0|1098|0|0|
|7612|29|1152|0|1152|0|0|1152|0|0|
|7612|30|1152|0|1152|0|0|1152|0|0|
|7613|26|1152|90|1152|90|0|1062|0|0|
|7613|29|1152|0|1152|0|0|1152|0|0|
|7613|30|1152|0|1152|0|0|1152|0|0|
|7614|26|1152|93|1152|93|0|1059|0|0|
|7614|29|1152|0|1152|0|0|1152|0|0|
|7614|30|1152|0|1152|0|0|1152|0|0|

|Seed|V|Lost|Field|Lost|First|Both calls|Path strict|Lost|Shift|Start|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|0|0|0|0|0|0|0|0|0|46|
|7613|0|0|0|0|0|0|0|0|0|43|
|7614|0|0|0|0|0|0|0|0|0|2|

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
|7612|familiar|1155|1677|832|1657|793|1172|1351|157|842|859|12|1049|91|46|
|7612|omitted|0|571|6|529|5|58|8|41|8|557|12|368|0|0|
|7613|familiar|1303|1704|887|1668|882|1603|1338|262|917|746|52|1422|91|74|
|7613|omitted|1|409|29|528|34|477|22|225|33|532|42|871|0|0|
|7614|familiar|1694|1725|1164|1668|1166|1592|1703|24|1166|560|13|1169|91|91|
|7614|omitted|4|462|46|534|46|442|24|281|46|530|12|601|0|0|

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
|7612|familiar|643|1645|443|1626|505|1558|959|218|605|812|12|1486|91|58|
|7612|omitted|1|426|27|520|27|458|31|160|31|528|12|718|0|0|
|7613|familiar|1499|1708|992|1662|1057|1226|1587|55|1041|650|12|977|91|82|
|7613|omitted|0|567|6|532|5|84|2|42|5|570|12|346|0|0|
|7614|familiar|1535|1708|1033|1677|1057|1219|1614|35|1083|609|12|1002|91|89|
|7614|omitted|0|555|5|541|5|77|1|85|5|565|12|357|0|0|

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
|7612|familiar|2|78|46|1728|91|144|0|-1.257|2.753|
|7612|familiar|4|1728|91|1728|91|121|0|-1.930|3.044|
|7612|familiar|6|28|1503|257|207|942|43|0.373|1.263|
|7612|familiar|8|742|88|237|219|1413|257|3.680|0.662|
|7612|omitted|2|15|33|573|0|48|0|-1.209|2.757|
|7612|omitted|4|576|0|554|0|47|0|-1.812|2.977|
|7612|omitted|6|14|0|122|1|27|0|-3.878|4.583|
|7612|omitted|8|147|6|148|1|10|0|-6.672|6.903|
|7613|familiar|2|144|97|1728|91|0|0|-17.513|17.534|
|7613|familiar|4|1728|91|1728|91|28|0|-10.002|10.356|
|7613|familiar|6|84|1654|203|205|1177|104|3.695|1.654|
|7613|familiar|8|215|84|240|194|1456|304|5.561|0.354|
|7613|omitted|2|48|0|386|3|0|0|-16.489|16.518|
|7613|omitted|4|435|6|274|0|1|0|-12.398|12.669|
|7613|omitted|6|82|0|44|0|34|0|-11.216|11.751|
|7613|omitted|8|4|40|58|0|36|1|-5.626|6.254|
|7614|familiar|2|84|147|1726|91|0|0|-2.140|3.606|
|7614|familiar|4|1713|93|1728|91|23|0|-2.841|4.105|
|7614|familiar|6|91|1713|132|240|1141|95|2.003|0.938|
|7614|familiar|8|505|149|135|240|1711|585|12.862|0.139|
|7614|omitted|2|0|45|570|0|0|0|-1.931|3.464|
|7614|omitted|4|345|16|563|0|17|0|-2.307|3.713|
|7614|omitted|6|24|32|93|0|34|0|-6.292|6.976|
|7614|omitted|8|60|25|88|0|46|2|-11.186|11.880|

### Later switch

|Seed|Family|Block|Row 1|Row 2|Trace 1|Trace 2|Exact|Strict|Margin|NLL|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|2|121|111|1727|91|144|0|-1.695|2.909|
|7612|familiar|4|1728|91|1726|91|153|0|-1.868|3.095|
|7612|familiar|6|41|1304|188|173|1039|64|0.794|1.024|
|7612|familiar|8|360|157|185|195|1060|80|2.239|0.940|
|7612|omitted|2|48|0|22|42|48|0|-1.747|2.918|
|7612|omitted|4|574|0|26|40|45|0|-1.520|2.860|
|7612|omitted|6|4|0|7|41|51|0|-2.171|3.278|
|7612|omitted|8|131|3|6|41|44|0|-3.437|4.239|
|7613|familiar|2|48|0|1728|91|0|0|-2.222|3.414|
|7613|familiar|4|1728|91|1728|91|85|0|-2.181|3.627|
|7613|familiar|6|90|1682|195|194|914|33|0.778|1.046|
|7613|familiar|8|347|147|184|212|1612|434|7.226|0.304|
|7613|omitted|2|6|42|576|0|0|0|-2.188|3.390|
|7613|omitted|4|576|0|576|0|35|0|-2.225|3.658|
|7613|omitted|6|36|0|139|0|26|0|-6.870|7.311|
|7613|omitted|8|156|2|95|0|6|0|-10.624|10.695|
|7614|familiar|2|46|0|1728|91|4|0|-3.701|4.546|
|7614|familiar|4|1728|91|1728|91|96|0|-2.655|3.790|
|7614|familiar|6|98|1576|237|212|347|0|-1.951|2.737|
|7614|familiar|8|308|147|225|215|1631|467|9.014|0.208|
|7614|omitted|2|0|48|573|0|2|0|-3.800|4.630|
|7614|omitted|4|551|1|565|1|33|0|-2.707|3.829|
|7614|omitted|6|41|0|152|0|14|0|-5.656|6.310|
|7614|omitted|8|123|9|136|0|7|0|-13.211|13.344|

## Time to verified checkpoints

Seconds by seed include the prior endpoint replay, split
restart, training, assessment and save. Archive is the
separate verified transfer.

### Earlier switch

|Seed|Setup|Restore|Replay|Split|Train|Probe|Save|Run|Archive|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|6.50|33.85|445.21|4.21|357.91|445.71|2.76|1296.20|35|
|7613|6.49|37.63|445.80|4.42|356.40|446.05|2.79|1299.62|36|
|7614|5.71|33.25|445.24|4.48|372.80|445.67|3.84|1311.04|38|

### Later switch

|Seed|Setup|Restore|Replay|Split|Train|Probe|Save|Run|Archive|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|5.79|32.63|445.06|4.37|357.60|446.07|2.82|1294.38|38|
|7613|6.20|38.72|445.71|4.95|359.15|446.22|2.88|1303.89|37|
|7614|6.54|33.11|445.41|4.43|370.30|445.97|2.90|1308.70|45|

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
|24576|33792|12|1377|1390|1403|1497|4481|13640|30603|
|49152|58368|18|1378|1374|1395|1494|4463|26849|32115|
|49152|61440|13|1359|1367|1383|1477|5940|28326|33605|
|24576|36864|13|1359|1361|1374|1468|5949|15108|35086|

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
|24576|33792|familiar|17|28|570|258|111|0.410822|0.045088|
|24576|33792|omitted|0|0|0|1|3|0.000000|0.000000|
|49152|58368|familiar|9|82|35|639|68|0.084337|0.004693|
|49152|58368|omitted|0|0|0|1|2|0.000000|0.000000|
|49152|61440|familiar|22|200|405|354|138|0.424509|0.022135|
|49152|61440|omitted|0|0|0|0|1|0.000000|0.000000|
|24576|36864|familiar|95|59|549|443|170|0.478883|0.046532|
|24576|36864|omitted|0|0|0|3|1|0.000000|0.000000|

## Reproduce

Use training revision `f64e611` and the [registered launch
instructions](../../SUBSTEPS-FIELD-SWITCH.md#reproduce-a-switch-block).
Use field endpoint and start 49152 and 58368 for the late run,
then 24576 and 33792 for the early run. Each reader used its
own verified parent, including optimizer history. All six
boundary replays, split restarts, CPU checks and archive
readbacks passed. Assessments used development data only.

[Earlier aggregate](switch-24576-36864.jsonl) ·
[Later aggregate](switch-49152-61440.jsonl) ·
[Clock](switch-clock-8.jsonl) ·
[Program counts](switch-programs-12288.json) ·
[Generator](../../../../../sss/suites/ascii_school/reader_substeps_field_switch.py) ·
[Runner](../../../../../sss_integration/reader_substeps_p4.py) ·
[Audit](../../../../../tools/residual/reader_substeps_field_switch.py) ·
[Clock audit](../../../../../tools/residual/reader_substeps_switch_clock.py)

```sh
python -BS -m tools.residual.reader_substeps_field_switch 24576 36864
python -BS -m tools.residual.reader_substeps_field_switch 49152 61440 --pair
python -BS -m tools.residual.reader_substeps_switch_clock 8
python -BS -m tools.residual.reader_substeps_switch_programs 12288
python -BS -m tools.residual.reader_substeps_switch_edits 12288
python -BS -m tools.residual.reader_substeps_switch_chart 12288
python -BS -m unittest sss_tests.test_reader_substep_switch_12288
```

Use the [program audit](../../../../../tools/residual/reader_substeps_switch_programs.py)
with the total-update directories 33,792, 36,864, 58,368
and 61,440 in that order to rebuild the program counts from
authenticated records. The [edit audit](../../../../../tools/residual/reader_substeps_switch_edits.py)
and [chart](../../../../../tools/residual/reader_substeps_switch_chart.py)
need only the aggregate files. These descriptive breakdowns
leave the original assessments and gates in place.

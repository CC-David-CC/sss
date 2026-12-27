# What did the readers learn after 21,504 composition updates?

**After longer field practice, 7612 answered all 1,728 fresh
familiar originals correctly. It still missed the second
location on all 576 BA requests.** The reader also answered
every familiar key change and row reordering correctly. Only
629 familiar groups passed all six views. Some familiar
groups require a correct BA response after an edit.

Across the two most recent readings, longer field practice
increased familiar retention by 250 groups for 7612 and 220
for 7613. It reduced retention by 240 for 7614. No reader
retained a fresh BA group.

This seventh reading uses development data.
Each seed saw the same 172,032 composition examples including
repeats in each history. The later switch used 19,660,800
more training positions for field practice. All changes in the
table are later minus earlier. [The primary comparison](../../SUBSTEPS-FIELD-SWITCH.md#comparisons-fixed-before-the-switch)
requires the same groups to pass at 12,288 and 24,576 composition
updates. Here we measure the shorter interval from the
[18,432 reading](SWITCH-18432.md). The primary and equal-total
comparisons remain open.

|Seed|Family|Row 2 early|Late|Δ|Exact at both early|Late|Δ|Exact early|Late|Δ|Strict early|Late|Δ|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|1709|1728|19|1685|1728|43|1685|1728|43|507|629|122|
|7612|omitted|0|0|0|0|0|0|10|51|41|0|2|2|
|7613|familiar|1717|1728|11|1578|1718|140|1578|1718|140|499|567|68|
|7613|omitted|0|0|0|0|0|0|36|5|-31|0|0|0|
|7614|familiar|1714|1484|-230|1695|1465|-230|1696|1595|-101|559|414|-145|
|7614|omitted|52|3|-49|9|2|-7|31|3|-28|0|0|0|

## Where did correct answers and locations coincide?

![Location and answer outcomes for all six matched readings](switch-locations-21504.svg)

Seed 7613 illustrates why the output matters even after a
correct second location. The earlier reader found both rows
on 1,717 familiar originals but answered only 1,578 of those
correctly. It missed 126 stops across the 1,728 originals.
Its symbol count is bounded between 1,578 and 1,704.
The later reader located both rows on all 1,728 and gave
1,718 correct stopped answers. For 7614, the later reader
found both rows on 230 fewer originals than its earlier
counterpart. The gap in stopped answers was only 101.
These observations do not establish a causal route.

None of the six readers could still answer even one isolated
next-key original correctly on the fresh tables. The supplied
two-call loop therefore failed its first call. All six had
zero strict isolated value groups. A strong familiar two-read
result can coexist with loss of previously practiced single
reads.

## Which programs account for strict retention?

Each program has 576 groups per panel. Prior and Now refer to
18,432 and 21,504 composition updates. Kept requires all six views
correct at both readings.

Most retained successes came from AB. The later 7612 reader
retained 572 AB groups, 19 BB and no AA. Its two strict BA
successes were new. The earlier 7614 reader lost all three of
its previous BA successes. The solver passed every group.
The reversed-operation control passed 11 BA groups, above
the best learned count of two.

|Seed|Panel|Switch|AA prior|Now|Kept|AB prior|Now|Kept|BB prior|Now|Kept|BA prior|Now|Kept|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|validation|24576|0|0|0|385|503|330|1|5|0|0|0|0|
|7612|validation|49152|0|1|0|562|576|562|41|42|15|3|0|0|
|7612|fresh|24576|0|0|0|400|501|341|0|6|0|0|0|0|
|7612|fresh|49152|1|2|0|572|576|572|39|51|19|0|2|0|
|7613|validation|24576|0|3|0|271|457|234|14|28|3|2|0|0|
|7613|validation|49152|0|0|0|504|567|497|9|13|3|0|0|0|
|7613|fresh|24576|1|0|0|279|468|249|17|31|3|0|0|0|
|7613|fresh|49152|0|0|0|485|562|471|5|5|1|0|0|0|
|7614|validation|24576|1|3|0|565|496|485|32|39|5|1|1|0|
|7614|validation|49152|1|0|0|403|408|278|17|3|0|0|0|0|
|7614|fresh|24576|4|1|0|554|530|510|51|28|5|3|0|0|
|7614|fresh|49152|0|0|0|379|412|274|11|2|1|0|0|0|

### Does a wrong BA answer reproduce AB?

Pair AB and BA on each key and table. Equal and Different
refer to the oracle answers. Both requires two correct stopped
answers. Reverse min and Max bound how many wrong BA answers
match the correct AB answer where the targets differ.

The later 7612 result fixes one count exactly. With all AB
answers correct, 43 of the 508 pairs with different targets
gave the same answer in both directions. These 43 BA errors
reproduce the AB answer. The other 420 incorrect BA responses
on those pairs differed from the correct AB answer.

|Seed|Panel|Switch|Familiar|BA|AB errors ≤|Equal|Flips|Both|Different|Flips|Both|Reverse min|Max|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|validation|24576|1689|6|39|51|49|1|525|516|5|0|48|
|7612|validation|49152|1728|42|0|51|48|3|525|475|39|50|50|
|7612|fresh|24576|1685|10|43|68|68|0|508|500|8|0|51|
|7612|fresh|49152|1728|51|0|68|62|6|508|465|45|43|43|
|7613|validation|24576|1586|37|119|51|50|1|525|501|32|0|143|
|7613|validation|49152|1721|13|7|51|50|1|525|521|12|0|11|
|7613|fresh|24576|1578|36|108|68|65|3|508|474|31|0|142|
|7613|fresh|49152|1718|5|10|68|68|0|508|505|5|0|13|
|7614|validation|24576|1680|45|48|51|46|4|525|493|40|0|80|
|7614|validation|49152|1586|5|142|51|51|0|525|515|5|0|152|
|7614|fresh|24576|1696|31|32|68|60|8|508|477|23|0|63|
|7614|fresh|49152|1595|3|133|68|68|0|508|498|3|0|143|

### Matched groups and tables

Shared, Early only, Late only and Neither classify each group
by adjacent retention. Wins, ties and losses count tables where
the later switch kept more, as many or fewer groups than the
earlier switch. The 48 tables recur across programs and seeds.

On AB the later switch retained more groups on all 48 tables
for 7612 and on 45 for 7613. For 7614 the earlier switch
retained more on 47. The disagreement extends across tables
within seeds. These tables do not supply independent repeats
of the training procedure.

For BA the later 7614 reader changed its response on 574
key edits, yet never answered both requests correctly. It
also repeated a wrong answer on 538 reorderings. Neither
change nor agreement alone measures useful transfer.

|Seed|Panel|Program|Shared|Early only|Late only|Neither|Late minus early|Wins|Ties|Losses|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|validation|AA|0|0|0|576|0|0|48|0|
|7612|validation|AB|322|8|240|6|232|48|0|0|
|7612|validation|BB|0|0|15|561|15|15|33|0|
|7612|validation|BA|0|0|0|576|0|0|48|0|
|7612|fresh|AA|0|0|0|576|0|0|48|0|
|7612|fresh|AB|338|3|234|1|231|48|0|0|
|7612|fresh|BB|0|0|19|557|19|19|29|0|
|7612|fresh|BA|0|0|0|576|0|0|48|0|
|7613|validation|AA|0|0|0|576|0|0|48|0|
|7613|validation|AB|198|36|299|43|263|45|1|2|
|7613|validation|BB|0|3|3|570|0|3|42|3|
|7613|validation|BA|0|0|0|576|0|0|48|0|
|7613|fresh|AA|0|0|0|576|0|0|48|0|
|7613|fresh|AB|207|42|264|63|222|45|1|2|
|7613|fresh|BB|0|3|1|572|-2|1|44|3|
|7613|fresh|BA|0|0|0|576|0|0|48|0|
|7614|validation|AA|0|0|0|576|0|0|48|0|
|7614|validation|AB|235|250|43|48|-207|2|4|42|
|7614|validation|BB|0|5|0|571|-5|0|43|5|
|7614|validation|BA|0|0|0|576|0|0|48|0|
|7614|fresh|AA|0|0|0|576|0|0|48|0|
|7614|fresh|AB|247|263|27|39|-236|1|0|47|
|7614|fresh|BB|0|5|1|570|-4|1|42|5|
|7614|fresh|BA|0|0|0|576|0|0|48|0|

## Restart and timing

All six continuations passed the boundary and split checks.
The connection to the earlier 7613 run closed before the final
acknowledgement. A fresh connection verified the original run
digest, transfer record and archive acknowledgement against
the CPU check and archive readback. The run was not repeated.

The three seeds retained 1,108 familiar groups in the earlier
wave and 1,338 in the later one. The later wave yielded 0.902
retained groups per second against 0.748 earlier. Including
each history's own field prefix and prior waves reversed that
ordering to 0.041 against 0.056. Both rates describe adjacent
retention only.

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
|7612|familiar|24576|1685|1719|1643|0–1|1679|1664|15|1622–1643|1622–1643|1282–1435|
|7612|familiar|49152|1728|1728|1728|0|1728|1728|0|1728|1728|1722–1724|
|7612|omitted|24576|10|559|0|539–556|532|6|526|0|0|0|
|7612|omitted|49152|51|268|3|169–265|426|43|383|2–3|0|0–1|
|7613|familiar|24576|1578|1723|1533|100–105|1543|1507|36|1462–1507|1462–1507|865–1175|
|7613|familiar|49152|1718|1728|1709|1|1708|1708|0|1699–1708|1699–1708|1567–1615|
|7613|omitted|24576|36|441|0|369–441|415|23|392|0|0|0|
|7613|omitted|49152|5|564|0|554–564|489|2|487|0|0|0|
|7614|familiar|24576|1696|1725|1665|0–1|1680|1680|0|1649–1665|1648–1665|1615–1665|
|7614|familiar|49152|1595|1702|1471|0–9|1642|1562|80|1438–1471|1308–1465|1085–1404|
|7614|omitted|24576|31|506|0|444–506|218|7|211|0|0|0|
|7614|omitted|49152|3|574|0|568–570|539|1|538|0|0|0|

### Original validation tables

|Seed|Family|Switch|Original|Key flips|Both right|Both wrong flips|Order same|Both right|Same wrong|Three|Located|Kept three|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|24576|1689|1714|1651|0–1|1671|1658|13|1620–1651|1617–1651|1258–1399|
|7612|familiar|49152|1728|1728|1728|0|1727|1727|0|1727|1727|1711–1716|
|7612|omitted|24576|6|560|0|548–560|511|2|509|0|0|0|
|7612|omitted|49152|42|260|1|177–259|420|29|391|0–1|0|0–1|
|7613|familiar|24576|1586|1724|1549|101–105|1488|1474|14|1437–1474|1437–1474|810–1169|
|7613|familiar|49152|1721|1728|1715|1|1715|1715|0|1709–1715|1709–1715|1577–1628|
|7613|omitted|24576|37|440|0|366–440|410|31|379|0|0|0|
|7613|omitted|49152|13|563|0|537–550|487|2|485|0|0|0|
|7614|familiar|24576|1680|1717|1634|0–2|1648|1648|0|1602–1634|1601–1634|1582–1634|
|7614|familiar|49152|1586|1700|1451|0–7|1624|1553|71|1418–1451|1284–1451|1106–1451|
|7614|omitted|24576|45|515|2|427–488|223|10|213|1–2|0–2|0–2|
|7614|omitted|49152|5|571|0|561–566|546|0|546|0|0|0|

### Practice tables

|Seed|Family|Switch|Original|Key flips|Both right|Both wrong flips|Order same|Both right|Same wrong|Three|Located|Kept three|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|24576|2244|2292|2188|0–4|2242|2216|26|2160–2188|2158–2188|1820–2014|
|7612|familiar|49152|2304|2304|2304|0|2304|2304|0|2304|2304|2294–2296|
|7612|omitted|24576|12|757|1|734–745|703|7|696|0–1|0|0|
|7612|omitted|49152|73|347|3|204–344|604|53|551|3|0|0|
|7613|familiar|24576|2283|2299|2262|0|2121|2110|11|2089–2110|2088–2110|1336–1629|
|7613|familiar|49152|2303|2304|2302|0|2300|2300|0|2299–2300|2299–2300|2200–2226|
|7613|omitted|24576|51|567|5|470–562|553|38|515|4–5|0|1–4|
|7613|omitted|49152|9|745|0|727–745|660|3|657|0|0|0|
|7614|familiar|24576|2252|2292|2202|0–2|2211|2207|4|2157–2202|2157–2202|2131–2202|
|7614|familiar|49152|2147|2278|1998|0–8|2198|2106|92|1957–1998|1754–1944|1619–1998|
|7614|omitted|24576|48|682|5|591–677|306|13|293|2–5|0–5|0–5|
|7614|omitted|49152|5|766|0|756–758|727|2|725|0|0|0|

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

### Earlier switch at 24,576, read at 46,080

|Seed|Family|Practice|Replay|Replay strict|Row 1|Row 2|Both|Exact there|Symbol|Stop|Fresh|Strict|Kept|Lost|New|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|2244|1689|508|1728|1709|1709|1685|1685|1728|1685|507|341|59|166|
|7612|omitted|12|6|0|576|0|0|0|10|576|10|0|0|0|0|
|7613|familiar|2283|1586|488|1728|1717|1717|1578|1578–1704|1602|1578|499|252|45|247|
|7613|omitted|51|37|0|576|0|0|0|36–65|547|36|0|0|0|0|
|7614|familiar|2252|1680|538|1728|1714|1714|1695|1696|1728|1696|559|515|94|44|
|7614|omitted|48|45|1|540|52|51|9|31|576|31|0|0|3|0|

### Later switch at 49,152, read at 70,656

|Seed|Family|Practice|Replay|Replay strict|Row 1|Row 2|Both|Exact there|Symbol|Stop|Fresh|Strict|Kept|Lost|New|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|2304|1728|619|1728|1728|1728|1728|1728|1728|1728|629|591|21|38|
|7612|omitted|73|42|0|576|0|0|0|51|576|51|2|0|0|2|
|7613|familiar|2303|1721|580|1728|1728|1728|1718|1718–1728|1718|1718|567|472|18|95|
|7613|omitted|9|13|0|576|0|0|0|5–10|571|5|0|0|0|0|
|7614|familiar|2147|1586|411|1728|1484|1484|1465|1595–1598|1725|1595|414|275|115|139|
|7614|omitted|5|5|0|576|3|3|2|3–4|575|3|0|0|0|0|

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
|7612|26|1152|91|1152|91|0|1061|0|0|
|7612|29|1152|0|1152|0|0|1152|0|0|
|7612|30|1152|0|1152|0|0|1152|0|0|
|7613|26|1123|128|1078|118|10|960|64|0|
|7613|29|1123|0|1078|0|0|1078|74|0|
|7613|30|1123|0|1078|0|0|1078|74|0|
|7614|26|1139|78|1152|78|0|1074|0|0|
|7614|29|1131|0|1152|0|0|1152|0|0|
|7614|30|1139|0|1152|0|0|1152|0|0|

|Seed|V|Lost|Field|Lost|First|Both calls|Path strict|Lost|Shift|Start|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|0|0|0|0|0|0|0|0|0|20|
|7613|0|0|0|0|0|0|0|0|0|0|
|7614|0|1|0|0|0|0|0|0|0|29|

### Later switch

|Seed|Prompt|Row|Symbol|Stop|Exact|Symbol only|Stop only|Neither|Strict|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|26|1152|85|1152|85|0|1067|0|0|
|7612|29|1152|0|1152|0|0|1152|0|0|
|7612|30|1152|0|1152|0|0|1152|0|0|
|7613|26|1152|83|1147|82|1|1065|4|0|
|7613|29|1152|0|1149|0|0|1149|3|0|
|7613|30|1152|0|1147|0|0|1147|5|0|
|7614|26|1151|125|1150|125|0|1025|2|0|
|7614|29|1151|0|1150|0|0|1150|2|0|
|7614|30|1151|0|1150|0|0|1150|2|0|

|Seed|V|Lost|Field|Lost|First|Both calls|Path strict|Lost|Shift|Start|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|0|0|0|0|0|0|0|0|0|65|
|7613|0|0|0|0|0|0|0|0|0|24|
|7614|0|0|0|0|0|0|0|0|0|3|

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
|7612|familiar|1643|1719|1101|1680|1105|1233|1664|49|1100|626|12|1004|91|88|
|7612|omitted|0|559|9|532|9|81|6|44|10|566|12|380|0|0|
|7613|familiar|1533|1723|1057|1687|1071|1594|1507|185|1062|593|51|1404|91|83|
|7613|omitted|0|441|35|535|35|444|23|161|36|539|38|888|0|0|
|7614|familiar|1665|1725|1135|1673|1156|1467|1680|48|1147|567|12|957|91|90|
|7614|omitted|0|506|31|527|30|319|7|358|31|545|12|355|0|0|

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
|7612|familiar|1728|1728|1203|1673|1203|1666|1728|0|1203|525|12|1836|91|91|
|7612|omitted|3|268|51|521|51|514|43|150|51|525|12|1254|0|0|
|7613|familiar|1709|1728|1143|1690|1149|1226|1708|20|1147|575|19|881|91|90|
|7613|omitted|0|564|5|538|5|74|2|87|5|571|17|303|0|0|
|7614|familiar|1471|1702|997|1663|1014|1110|1562|86|1013|689|16|1208|91|89|
|7614|omitted|0|574|3|529|2|20|1|37|3|565|15|368|0|0|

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
|7612|familiar|2|33|23|1726|91|144|0|-0.972|2.770|
|7612|familiar|4|1728|91|1727|91|126|0|-1.686|2.983|
|7612|familiar|6|96|1709|143|249|1241|118|1.081|0.839|
|7612|familiar|8|1051|82|138|243|1685|507|9.557|0.151|
|7612|omitted|2|5|43|565|0|48|0|-0.984|2.777|
|7612|omitted|4|576|0|565|0|51|0|-1.521|2.904|
|7612|omitted|6|24|0|109|0|23|0|-3.635|4.332|
|7612|omitted|8|369|4|90|0|10|0|-10.323|10.444|
|7613|familiar|2|112|97|1728|91|0|0|-14.650|15.035|
|7613|familiar|4|1728|91|1728|91|24|0|-8.521|9.063|
|7613|familiar|6|96|1717|96|230|1092|87|3.115|1.836|
|7613|familiar|8|435|131|99|245|1578|499|11.135|0.135|
|7613|omitted|2|46|1|568|0|0|0|-14.545|14.965|
|7613|omitted|4|576|0|545|3|1|0|-9.824|10.271|
|7613|omitted|6|127|0|15|0|40|0|-13.360|13.890|
|7613|omitted|8|218|2|33|0|36|0|-6.875|7.316|
|7614|familiar|2|90|143|1728|91|0|0|-1.708|3.493|
|7614|familiar|4|1728|91|1728|91|3|0|-2.110|3.695|
|7614|familiar|6|92|1714|127|244|1360|216|1.806|0.701|
|7614|familiar|8|1030|108|118|244|1696|559|11.316|0.200|
|7614|omitted|2|40|1|547|0|0|0|-1.657|3.475|
|7614|omitted|4|540|2|537|0|3|0|-1.868|3.550|
|7614|omitted|6|36|52|86|0|35|0|-4.744|5.483|
|7614|omitted|8|139|3|82|0|31|0|-9.699|10.172|

### Later switch

|Seed|Family|Block|Row 1|Row 2|Trace 1|Trace 2|Exact|Strict|Margin|NLL|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|2|45|61|1728|91|144|0|-2.156|3.067|
|7612|familiar|4|1728|91|1728|91|136|0|-2.229|3.334|
|7612|familiar|6|91|1728|101|221|1207|116|1.502|0.782|
|7612|familiar|8|186|110|93|218|1728|629|14.169|0.000|
|7612|omitted|2|48|0|304|17|48|0|-2.176|3.123|
|7612|omitted|4|576|0|321|15|49|0|-2.083|3.173|
|7612|omitted|6|1|0|76|35|53|0|-3.428|4.150|
|7612|omitted|8|86|3|57|27|51|2|-5.500|6.112|
|7613|familiar|2|68|20|1728|91|0|0|-3.588|4.704|
|7613|familiar|4|1728|91|1728|91|23|0|-3.301|4.607|
|7613|familiar|6|91|1728|93|237|911|38|1.058|0.984|
|7613|familiar|8|149|71|84|244|1718|567|11.886|0.000|
|7613|omitted|2|0|48|576|0|0|0|-3.640|4.742|
|7613|omitted|4|576|0|575|0|7|0|-3.400|4.681|
|7613|omitted|6|40|0|56|0|23|0|-5.588|6.130|
|7613|omitted|8|31|29|45|0|5|0|-14.315|14.403|
|7614|familiar|2|66|45|1728|91|0|0|-7.326|7.513|
|7614|familiar|4|1728|91|1728|91|0|0|-5.647|6.119|
|7614|familiar|6|97|1484|103|244|227|0|-3.023|3.673|
|7614|familiar|8|180|161|96|247|1595|414|9.085|0.323|
|7614|omitted|2|38|0|576|0|0|0|-7.304|7.517|
|7614|omitted|4|576|0|576|0|0|0|-5.584|6.112|
|7614|omitted|6|47|3|46|3|6|0|-6.487|7.045|
|7614|omitted|8|92|2|37|7|3|0|-13.533|13.581|

## Time to verified checkpoints

Seconds by seed include the prior endpoint replay, split
restart, training, assessment and save. Archive is the
separate verified transfer.

### Earlier switch

|Seed|Setup|Restore|Replay|Split|Train|Probe|Save|Run|Archive|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|6.26|40.41|445.26|4.57|358.45|446.17|2.97|1304.13|38|
|7613|5.73|35.73|445.65|4.44|362.67|446.35|2.73|1303.36|38|
|7614|5.71|35.00|445.47|4.16|379.24|446.17|2.80|1318.60|42|

### Later switch

|Seed|Setup|Restore|Replay|Split|Train|Probe|Save|Run|Archive|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|6.77|36.50|445.03|4.39|349.99|445.59|2.77|1291.09|38|
|7613|5.81|34.10|445.51|4.42|365.96|446.35|2.72|1304.91|37|
|7614|5.81|35.08|445.10|4.22|385.60|446.10|2.88|1324.83|39|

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
|24576|39936|12|1409|1395|1398|1642|7591|16750|36740|
|49152|64512|13|1369|1377|1424|1517|7457|29843|38270|
|49152|67584|9|1352|1369|1392|1480|8937|31323|39759|
|24576|43008|12|1345|1359|1375|1463|9054|18213|41234|
|24576|46080|9|1369|1368|1388|1482|10536|19695|42725|
|49152|70656|9|1358|1366|1390|1484|10421|32807|44218|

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
|24576|39936|familiar|239|281|534|594|92|0.641900|0.062925|
|24576|39936|omitted|0|0|0|1|3|0.000000|0.000000|
|49152|64512|familiar|70|406|231|724|274|0.466051|0.023691|
|49152|64512|omitted|0|0|0|1|0|0.000000|0.000000|
|49152|67584|familiar|581|447|217|247|186|0.841216|0.039747|
|49152|67584|omitted|0|0|0|0|1|0.000000|0.000000|
|24576|43008|familiar|346|268|566|126|468|0.806562|0.064789|
|24576|43008|omitted|0|0|0|3|1|0.000000|0.000000|
|24576|46080|familiar|341|252|515|457|198|0.747638|0.056258|
|24576|46080|omitted|0|0|0|0|3|0.000000|0.000000|
|49152|70656|familiar|591|472|275|272|154|0.901617|0.040784|
|49152|70656|omitted|0|0|0|2|0|0.000000|0.000000|

## Reproduce

Use training revision `f64e611` and the [registered launch
instructions](../../SUBSTEPS-FIELD-SWITCH.md#reproduce-a-switch-block).
Use field endpoint and start 24576 and 43008 for the early run,
then 49152 and 67584 for the late run. Each reader used its
own verified parent, including optimizer history. All six
boundary replays, split restarts, CPU checks and archive
readbacks passed. Assessments used development data only.

[Earlier aggregate](switch-24576-46080.jsonl) ·
[Later aggregate](switch-49152-70656.jsonl) ·
[Clock](switch-clock-14.jsonl) ·
[Program counts](switch-programs-21504.json) ·
[Generator](../../../../../sss/suites/ascii_school/reader_substeps_field_switch.py) ·
[Runner](../../../../../sss_integration/reader_substeps_p4.py) ·
[Audit](../../../../../tools/residual/reader_substeps_field_switch.py) ·
[Clock audit](../../../../../tools/residual/reader_substeps_switch_clock.py)

```sh
python -BS -m tools.residual.reader_substeps_field_switch 24576 46080
python -BS -m tools.residual.reader_substeps_field_switch 49152 70656 --pair
python -BS -m tools.residual.reader_substeps_switch_clock 14
python -BS -m tools.residual.reader_substeps_switch_programs 21504
python -BS -m tools.residual.reader_substeps_switch_edits 21504
python -BS -m tools.residual.reader_substeps_switch_chart 21504
python -BS -m unittest sss_tests.test_reader_substep_switch_21504
```

Use the [program audit](../../../../../tools/residual/reader_substeps_switch_programs.py)
with the total-update directories 43,008, 46,080, 67,584
and 70,656 in that order to rebuild the program counts from
authenticated records. The [edit audit](../../../../../tools/residual/reader_substeps_switch_edits.py)
and [chart](../../../../../tools/residual/reader_substeps_switch_chart.py)
need only the aggregate files. These descriptive breakdowns
leave the original assessments and gates in place.

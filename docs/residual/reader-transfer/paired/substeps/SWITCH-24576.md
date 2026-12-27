# What did the readers learn after 24,576 composition updates?

**Longer field practice helped one seed and hurt two on
familiar programs. Neither schedule retained a single strict
BA group across the two planned readings.** BA asks for B
followed by A, the one order excluded from practice. The
readers often solved the programs they had practiced on new
tables. Changing one operation could still break the answer.

This eighth reading uses development data.
Each seed saw the same 196,608 composition examples including
repeats in each history. The later switch used 19,660,800
more training positions for field practice. Differences compare
the later switch minus the earlier switch. [The primary comparison](../../SUBSTEPS-FIELD-SWITCH.md#comparisons-fixed-before-the-switch)
requires the same groups to pass at 12,288 and 24,576 composition
updates. The later reader has reached its endpoint. The earlier
one continues for 24,576 more composition updates to match
the total number of training positions.

## What survived across both milestones?

On fresh tables, the later switch cost 7612 and 7614
respectively 183 and 98 retained familiar groups. It gained
7613 another 163. Each seed showed the same direction on
the original validation panel as on fresh tables. Only 26
of the 244 fresh groups retained by earlier 7612 were also
retained by later 7612. The later reader retained 35 other
groups. A difference of totals conceals these changes.

Neither schedule passed the 90% familiar or BA gate for any
seed. Retention means success at both readings. A group
could fail and recover between them.

The [matched counts](switch-pairs-composition.json) use
1,728 familiar groups and 576 BA groups per seed per panel.
Each group must pass every view at both milestones. Early only
and Late only exclude shared successes. Table wins count how many
of the 48 tables favored the later reader. The
direction must agree across all three seeds. The two panels
and repeated measurements do not provide additional seeds.

|Seed|Panel|Family|Early|Late|Shared|Early only|Late only|Neither|Late minus early|Table wins|Ties|Losses|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|validation|familiar|240|60|25|215|35|1453|-180|0|4|44|
|7612|validation|omitted|0|0|0|0|0|576|0|0|48|0|
|7612|fresh|familiar|244|61|26|218|35|1449|-183|1|4|43|
|7612|fresh|omitted|0|0|0|0|0|576|0|0|48|0|
|7613|validation|familiar|249|420|171|78|249|1230|171|36|6|6|
|7613|validation|omitted|0|0|0|0|0|576|0|0|48|0|
|7613|fresh|familiar|267|430|200|67|230|1231|163|40|5|3|
|7613|fresh|omitted|0|0|0|0|0|576|0|0|48|0|
|7614|validation|familiar|516|398|350|166|48|1164|-118|4|5|39|
|7614|validation|omitted|0|0|0|0|0|576|0|0|48|0|
|7614|fresh|familiar|484|386|328|156|58|1186|-98|5|5|38|
|7614|fresh|omitted|0|0|0|0|0|576|0|0|48|0|

|Panel|Family|Minimum|Maximum|Consistent sign favors|
|---:|---:|---:|---:|---:|
|validation|familiar|-180|171|unresolved|
|validation|omitted|0|0|unresolved|
|fresh|familiar|-183|163|unresolved|
|fresh|omitted|0|0|unresolved|

### Acquisition and loss of single reads

Only 7614 met both familiar acquisition thresholds in both
schedules. The remaining four histories were between the
stall and acquisition thresholds. No history met the stall
rule. All six fell below half on strict single-value reads
at both readings. At the endpoint none passed even one
strict value group or completed the first call of the
supplied BA loop correctly on a fresh original. The solver
passed all groups. Neither strong familiar originals nor
the solver establish learned transfer.

Practice and Fresh count correct stopped familiar originals
out of 2,304 and 1,728. The [stall and acquisition tests](../../SUBSTEPS-STALLS.md#when-to-investigate)
use both readings. V below half twice flags fewer than 576
strict fresh value groups at both. Familiar and BA require
90% strict retention on each development panel.

|Seed|Fork|Practice 1|Fresh 1|Practice 2|Fresh 2|Stall|Acquired|V below half twice|Familiar gate|BA gate|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|24576|1987|1413|2288|1715|False|False|True|False|False|
|7612|49152|1671|1060|2214|1590|False|False|True|False|False|
|7613|24576|2087|1456|2295|1593|False|False|True|False|False|
|7613|49152|2160|1612|2303|1724|False|False|True|False|False|
|7614|24576|2282|1711|2265|1688|False|True|True|False|False|
|7614|49152|2266|1631|2205|1597|False|True|True|False|False|

### Verified cost of the retained groups

Including field practice, the earlier switch retained 995
familiar groups in 21,197 seconds and the later one 877 in
34,267 seconds. Both rates are zero for BA. The two histories
together took 47,203 elapsed seconds from the common timing
origin at 2,304 updates through the last verified archive acknowledgement.

The two rates charge the selected composition waves alone
and with their own prefix. The numerator counts fresh
groups retained at both milestones, once per seed. Prefixes
overlap and cannot be summed. The complete timeline below
also includes time between waves.

|Fork|Family|7612|7613|7614|Retained|Prefix s|Waves s|Total s|Retained/waves s|Retained/total s|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|24576|familiar|244|267|484|995|9159|12038|21197|0.082655|0.046941|
|24576|omitted|0|0|0|0|9159|12038|21197|0.000000|0.000000|
|49152|familiar|61|430|386|877|22386|11881|34267|0.073815|0.025593|
|49152|omitted|0|0|0|0|22386|11881|34267|0.000000|0.000000|

## What changed since the [21,504 reading](SWITCH-21504.md)?

The remaining retention counts compare adjacent readings,
3,072 updates apart. The first table compares endpoints
at equal composition exposure.

|Seed|Family|Row 2 early|Late|Δ|Exact at both early|Late|Δ|Exact early|Late|Δ|Strict early|Late|Δ|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|1715|1582|-133|1714|1574|-140|1715|1590|-125|560|459|-101|
|7612|omitted|0|0|0|0|0|0|3|34|31|0|0|0|
|7613|familiar|1727|1728|1|1593|1724|131|1593|1724|131|515|609|94|
|7613|omitted|0|0|0|0|0|0|27|33|6|1|3|2|
|7614|familiar|1701|1575|-126|1687|1548|-139|1688|1597|-91|567|435|-132|
|7614|omitted|174|51|-123|37|31|-6|58|36|-22|3|0|-3|

## Where did correct answers and locations coincide?

![Location and answer outcomes for all six matched readings](switch-locations-24576.svg)

The later 7612 reader went from 1,728 to 1,590 correct
familiar originals in one interval. It still located the first
row every time and produced every stop. It missed 146 second
locations. Of the 1,582 with both locations right, it answered
1,574 correctly.

On familiar originals the earlier 7613 reader missed only one
second location but missed 128 stops. Its 1,593 correct
stopped answers bound symbol accuracy between 1,593 and
1,721 out of 1,728. The later reader gave 1,724 correct
answers with all stops correct.

For BA, both versions of 7612 and 7613 found the first row
576 times and the second zero times. Earlier 7614 found
both on 168 originals but answered only 37 of those correctly.
Later 7614 found both on 51 and answered 31 of those correctly.
These counts separate location from output. They cannot
establish which information the reader used.

## Which programs account for strict retention?

Each program has 576 groups per panel. Prior and Now refer to
21,504 and 24,576 composition updates. Kept requires all six views
correct at both readings.

On fresh tables AB accounted for 1,401 of 1,411 familiar
groups retained by the earlier readers across this shorter
interval. For the later readers AB accounted for 1,296 of 1,314
familiar groups. Neither schedule retained any AA or BA
groups. An operation edit on AA or BB
can require BA. Even a correct original can therefore fail
the strict group.

|Seed|Panel|Switch|AA prior|Now|Kept|AB prior|Now|Kept|BB prior|Now|Kept|BA prior|Now|Kept|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|validation|24576|0|0|0|503|556|487|5|1|0|0|0|0|
|7612|validation|49152|1|1|0|576|428|428|42|24|10|0|1|0|
|7612|fresh|24576|0|0|0|501|557|484|6|3|0|0|0|0|
|7612|fresh|49152|2|0|0|576|429|429|51|30|16|2|0|0|
|7613|validation|24576|3|3|0|457|468|434|28|33|10|0|1|0|
|7613|validation|49152|0|1|0|567|565|556|13|27|2|0|1|0|
|7613|fresh|24576|0|1|0|468|490|443|31|24|4|0|1|0|
|7613|fresh|49152|0|6|0|562|571|557|5|32|2|0|3|0|
|7614|validation|24576|3|3|0|496|534|461|39|53|5|1|2|0|
|7614|validation|49152|0|2|0|408|431|326|3|30|2|0|0|0|
|7614|fresh|24576|1|2|0|530|511|474|28|54|6|0|3|0|
|7614|fresh|49152|0|1|0|412|410|310|2|24|0|0|0|0|

### Does a wrong BA answer reproduce AB?

Pair AB and BA on each key and table. Equal and Different
refer to the oracle answers. Both requires two correct stopped
answers. Reverse min and Max bound how many wrong BA answers
match the correct AB answer where the targets differ.

Of 508 fresh pairs with different answers, the later 7613
reader changed its output on 505. It answered both correctly
on only 29. At most seven wrong BA answers could have been
the correct AB response. Swapping the requested operations
cannot explain most of these errors.

|Seed|Panel|Switch|Familiar|BA|AB errors ≤|Equal|Flips|Both|Different|Flips|Both|Reverse min|Max|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|validation|24576|1716|2|12|51|51|0|525|525|2|0|12|
|7612|validation|49152|1588|39|140|51|46|4|525|483|29|0|182|
|7612|fresh|24576|1715|3|13|68|68|0|508|507|3|0|14|
|7612|fresh|49152|1590|34|138|68|65|2|508|466|31|0|180|
|7613|validation|24576|1623|36|105|51|47|4|525|497|29|0|133|
|7613|validation|49152|1722|28|6|51|49|2|525|521|25|0|10|
|7613|fresh|24576|1593|27|86|68|67|1|508|485|25|0|109|
|7613|fresh|49152|1724|33|4|68|64|4|508|505|29|0|7|
|7614|validation|24576|1707|58|21|51|49|2|525|489|54|15|57|
|7614|validation|49152|1616|36|112|51|50|0|525|519|34|0|118|
|7614|fresh|24576|1688|58|40|68|60|8|508|470|48|0|78|
|7614|fresh|49152|1597|36|131|68|63|4|508|496|26|0|143|

### Matched groups and tables

Shared, Early only, Late only and Neither classify each group
by adjacent retention. Wins, ties and losses count tables where
the later switch kept more, as many or fewer groups than the
earlier switch. The 48 tables recur across programs and seeds.

Among fresh AB groups, the later switch gained 118 and
lost four for 7613. For 7614 it gained 51 and lost 215.
The total loss of 105 AB groups across seeds conceals
these opposing changes.

|Seed|Panel|Program|Shared|Early only|Late only|Neither|Late minus early|Wins|Ties|Losses|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|validation|AA|0|0|0|576|0|0|48|0|
|7612|validation|AB|360|127|68|21|-59|10|7|31|
|7612|validation|BB|0|0|10|566|10|10|38|0|
|7612|validation|BA|0|0|0|576|0|0|48|0|
|7612|fresh|AA|0|0|0|576|0|0|48|0|
|7612|fresh|AB|357|127|72|20|-55|8|5|35|
|7612|fresh|BB|0|0|16|560|16|16|32|0|
|7612|fresh|BA|0|0|0|576|0|0|48|0|
|7613|validation|AA|0|0|0|576|0|0|48|0|
|7613|validation|AB|417|17|139|3|122|29|15|4|
|7613|validation|BB|0|10|2|564|-8|2|36|10|
|7613|validation|BA|0|0|0|576|0|0|48|0|
|7613|fresh|AA|0|0|0|576|0|0|48|0|
|7613|fresh|AB|439|4|118|15|114|28|18|2|
|7613|fresh|BB|0|4|2|570|-2|2|42|4|
|7613|fresh|BA|0|0|0|576|0|0|48|0|
|7614|validation|AA|0|0|0|576|0|0|48|0|
|7614|validation|AB|256|205|70|45|-135|9|3|36|
|7614|validation|BB|0|5|2|569|-3|2|41|5|
|7614|validation|BA|0|0|0|576|0|0|48|0|
|7614|fresh|AA|0|0|0|576|0|0|48|0|
|7614|fresh|AB|259|215|51|51|-164|3|4|41|
|7614|fresh|BB|0|6|0|570|-6|0|42|6|
|7614|fresh|BA|0|0|0|576|0|0|48|0|

## Restart and timing

Both histories passed every endpoint check through the first
16 waves. Replaying a prior assessment and scoring a new one
took about 445 seconds each per seed in this last pair.
Training took 343 to 401 seconds. The clock includes the
assessment cost, so a higher retention rate here need not
predict faster training in a different evaluation schedule.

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
|7612|familiar|24576|1715|1721|1702|0|1720|1713|7|1700–1702|1699–1702|1594–1643|
|7612|familiar|49152|1590|1708|1453|0–1|1668|1580|88|1443–1453|1427–1453|1443–1453|
|7612|omitted|24576|3|574|0|568–570|550|1|549|0|0|0|
|7612|omitted|49152|34|395|1|328–394|340|17|323|0–1|0|0–1|
|7613|familiar|24576|1593|1727|1562|103–104|1595|1551|44|1520–1551|1520–1551|1254–1507|
|7613|familiar|49152|1724|1727|1720|0|1722|1721|1|1717–1720|1717–1720|1688–1708|
|7613|omitted|24576|27|517|2|465–515|435|17|418|1–2|0|0|
|7613|omitted|49152|33|545|3|482–513|479|23|456|3|0|0|
|7614|familiar|24576|1688|1724|1649|0–1|1661|1654|7|1615–1649|1614–1649|1536–1649|
|7614|familiar|49152|1597|1711|1471|0–5|1650|1570|80|1444–1471|1395–1471|1154–1471|
|7614|omitted|24576|58|510|6|400–466|314|41|273|3–6|0–6|0|
|7614|omitted|49152|36|568|1|497–505|506|22|484|0–1|0–1|0|

### Original validation tables

|Seed|Family|Switch|Original|Key flips|Both right|Both wrong flips|Order same|Both right|Same wrong|Three|Located|Kept three|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|24576|1716|1726|1704|0|1721|1715|6|1703–1704|1703–1704|1595–1651|
|7612|familiar|49152|1588|1702|1451|0–3|1665|1576|89|1439–1451|1424–1451|1438–1451|
|7612|omitted|24576|2|569|0|565–569|550|1|549|0|0|0|
|7612|omitted|49152|39|379|3|304–376|309|18|291|1–3|0|0–1|
|7613|familiar|24576|1623|1725|1587|66–69|1498|1497|1|1461–1497|1461–1497|1170–1474|
|7613|familiar|49152|1722|1728|1716|0|1721|1717|4|1711–1716|1711–1716|1692–1715|
|7613|omitted|24576|36|511|1|440–505|413|24|389|1|0|0|
|7613|omitted|49152|28|540|1|485–521|460|21|439|1|0|0|
|7614|familiar|24576|1707|1726|1686|0|1672|1670|2|1649–1670|1648–1670|1523–1634|
|7614|familiar|49152|1616|1707|1507|0–3|1661|1584|77|1475–1507|1422–1507|1165–1451|
|7614|omitted|24576|58|503|6|393–466|307|30|277|2–6|0–6|0–2|
|7614|omitted|49152|36|566|0|494–504|506|29|477|0|0|0|

### Practice tables

|Seed|Family|Switch|Original|Key flips|Both right|Both wrong flips|Order same|Both right|Same wrong|Three|Located|Kept three|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|24576|2288|2304|2272|0|2289|2281|8|2265–2272|2265–2272|2121–2188|
|7612|familiar|49152|2214|2287|2125|0–1|2231|2184|47|2095–2125|1980–2099|2095–2125|
|7612|omitted|24576|4|763|0|755–760|730|1|729|0|0|0|
|7612|omitted|49152|54|493|2|387–491|421|24|397|0–2|0|0–2|
|7613|familiar|24576|2295|2304|2286|0|2120|2116|4|2107–2116|2107–2116|1892–2110|
|7613|familiar|49152|2303|2304|2302|0|2302|2301|1|2300–2301|2300–2301|2295–2300|
|7613|omitted|24576|32|688|3|627–685|580|22|558|3|0|1–2|
|7613|omitted|49152|38|728|1|653–693|607|25|582|1|0|0|
|7614|familiar|24576|2265|2298|2226|0|2238|2232|6|2193–2226|2189–2226|2046–2202|
|7614|familiar|49152|2205|2292|2108|0–2|2217|2153|64|2056–2108|1936–2085|1709–1998|
|7614|omitted|24576|67|673|6|545–640|396|38|358|4–6|0–6|0–5|
|7614|omitted|49152|34|753|0|685–700|677|18|659|0|0|0|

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

### Earlier switch at 24,576, read at 49,152

|Seed|Family|Practice|Replay|Replay strict|Row 1|Row 2|Both|Exact there|Symbol|Stop|Fresh|Strict|Kept|Lost|New|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|2288|1716|557|1728|1715|1715|1714|1715|1728|1715|560|484|23|76|
|7612|omitted|4|2|0|576|0|0|0|3|576|3|0|0|0|0|
|7613|familiar|2295|1623|504|1728|1727|1727|1593|1593–1721|1600|1593|515|447|52|68|
|7613|omitted|32|36|1|576|0|0|0|27–58|545|27|1|0|0|1|
|7614|familiar|2265|1707|590|1722|1701|1701|1687|1688|1728|1688|567|480|79|87|
|7614|omitted|67|58|2|513|174|168|37|58|576|58|3|0|0|3|

### Later switch at 49,152, read at 73,728

|Seed|Family|Practice|Replay|Replay strict|Row 1|Row 2|Both|Exact there|Symbol|Stop|Fresh|Strict|Kept|Lost|New|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|2214|1588|453|1728|1582|1582|1574|1590|1728|1590|459|445|184|14|
|7612|omitted|54|39|1|576|0|0|0|34|576|34|0|0|2|0|
|7613|familiar|2303|1722|593|1728|1728|1728|1724|1724|1728|1724|609|559|8|50|
|7613|omitted|38|28|1|576|0|0|0|33|576|33|3|0|0|3|
|7614|familiar|2205|1616|463|1725|1575|1573|1548|1597–1598|1727|1597|435|310|104|125|
|7614|omitted|34|36|0|576|51|51|31|36|576|36|0|0|0|0|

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
|7612|26|1152|75|1152|75|0|1077|0|0|
|7612|29|1152|0|1152|0|0|1152|0|0|
|7612|30|1152|0|1152|0|0|1152|0|0|
|7613|26|1144|105|1080|99|6|981|66|0|
|7613|29|1144|0|1080|0|0|1080|72|0|
|7613|30|1144|0|1080|0|0|1080|72|0|
|7614|26|1137|90|1152|90|0|1062|0|0|
|7614|29|1110|0|1152|0|0|1152|0|0|
|7614|30|1134|0|1152|0|0|1152|0|0|

|Seed|V|Lost|Field|Lost|First|Both calls|Path strict|Lost|Shift|Start|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|0|0|0|0|0|0|0|0|0|67|
|7613|0|0|0|0|0|0|0|0|0|6|
|7614|0|0|0|0|0|0|0|0|0|14|

### Later switch

|Seed|Prompt|Row|Symbol|Stop|Exact|Symbol only|Stop only|Neither|Strict|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|26|1152|74|1152|74|0|1078|0|0|
|7612|29|1152|0|1152|0|0|1152|0|0|
|7612|30|1152|0|1152|0|0|1152|0|0|
|7613|26|1152|78|1152|78|0|1074|0|0|
|7613|29|1152|0|1152|0|0|1152|0|0|
|7613|30|1152|0|1152|0|0|1152|0|0|
|7614|26|1087|86|1152|86|0|1066|0|0|
|7614|29|1085|0|1152|0|0|1152|0|0|
|7614|30|1088|0|1152|0|0|1152|0|0|

|Seed|V|Lost|Field|Lost|First|Both calls|Path strict|Lost|Shift|Start|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|0|0|0|0|0|0|0|0|0|61|
|7613|0|0|0|0|0|0|0|0|0|9|
|7614|0|0|0|0|0|0|0|0|0|9|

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
|7612|familiar|1702|1721|1141|1684|1139|1177|1713|8|1141|586|12|889|91|82|
|7612|omitted|0|574|3|532|3|25|1|26|3|572|12|300|0|0|
|7613|familiar|1562|1727|1069|1676|1063|1437|1551|133|1077|587|54|1072|91|84|
|7613|omitted|2|517|27|524|27|285|17|141|27|549|50|544|0|0|
|7614|familiar|1649|1724|1162|1676|1156|1503|1654|67|1162|565|12|1075|91|90|
|7614|omitted|6|510|56|534|58|357|41|262|56|519|12|517|0|0|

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
|7612|familiar|1453|1708|999|1664|1075|1545|1580|60|1081|571|12|1542|91|87|
|7612|omitted|1|395|33|528|31|415|17|236|33|529|12|1019|0|0|
|7613|familiar|1720|1727|1181|1672|1179|1372|1721|6|1181|547|12|895|91|91|
|7613|omitted|3|545|33|520|33|220|23|97|33|543|12|311|0|0|
|7614|familiar|1471|1711|996|1664|1041|1211|1570|78|1055|633|14|994|91|87|
|7614|omitted|1|568|32|532|33|67|22|70|33|543|14|342|0|0|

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
|7612|familiar|2|61|29|1728|91|144|0|-1.128|2.730|
|7612|familiar|4|1728|91|1728|91|138|0|-1.608|2.946|
|7612|familiar|6|82|1715|108|259|1135|96|1.064|0.831|
|7612|familiar|8|847|74|110|257|1715|560|11.232|0.095|
|7612|omitted|2|7|39|569|0|48|0|-1.158|2.734|
|7612|omitted|4|576|0|569|0|54|0|-1.444|2.848|
|7612|omitted|6|36|0|115|0|16|0|-3.659|4.376|
|7612|omitted|8|308|4|82|0|3|0|-12.692|12.716|
|7613|familiar|2|47|53|1728|91|0|0|-14.377|14.508|
|7613|familiar|4|1728|91|1728|91|69|0|-8.237|8.674|
|7613|familiar|6|91|1727|94|236|1139|92|3.281|1.869|
|7613|familiar|8|386|100|93|228|1593|515|11.428|0.026|
|7613|omitted|2|7|18|576|0|0|0|-14.220|14.365|
|7613|omitted|4|576|0|571|0|10|0|-9.338|9.692|
|7613|omitted|6|90|0|46|0|34|0|-13.016|13.583|
|7613|omitted|8|215|7|42|0|27|1|-7.948|8.298|
|7614|familiar|2|98|105|1722|93|0|0|-4.261|5.244|
|7614|familiar|4|1722|91|1722|92|3|0|-2.662|4.064|
|7614|familiar|6|93|1701|99|248|1341|201|1.362|0.788|
|7614|familiar|8|758|96|96|250|1688|567|9.259|0.163|
|7614|omitted|2|6|43|547|0|0|0|-5.183|5.899|
|7614|omitted|4|513|1|535|0|1|0|-2.816|4.145|
|7614|omitted|6|30|174|65|0|58|0|-3.294|4.339|
|7614|omitted|8|92|20|74|0|58|3|-6.414|7.276|

### Later switch

|Seed|Family|Block|Row 1|Row 2|Trace 1|Trace 2|Exact|Strict|Margin|NLL|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|2|22|70|1728|91|144|0|-1.775|3.006|
|7612|familiar|4|1728|91|1728|91|142|0|-2.023|3.111|
|7612|familiar|6|95|1582|97|232|637|8|-1.315|2.693|
|7612|familiar|8|181|93|98|228|1590|459|10.491|0.329|
|7612|omitted|2|10|38|464|1|48|0|-1.811|3.016|
|7612|omitted|4|576|0|475|3|40|0|-2.044|3.163|
|7612|omitted|6|23|0|76|0|46|0|-3.739|4.482|
|7612|omitted|8|135|1|60|0|34|0|-9.117|9.669|
|7613|familiar|2|59|11|1728|91|0|0|-2.947|4.337|
|7613|familiar|4|1728|91|1728|91|51|0|-3.200|4.491|
|7613|familiar|6|91|1728|87|240|889|35|0.844|1.122|
|7613|familiar|8|110|76|90|253|1724|609|12.838|0.014|
|7613|omitted|2|0|48|574|0|0|0|-3.007|4.374|
|7613|omitted|4|576|0|570|0|12|0|-3.277|4.559|
|7613|omitted|6|29|0|47|0|38|0|-5.171|5.820|
|7613|omitted|8|10|34|44|0|33|3|-13.209|13.757|
|7614|familiar|2|48|2|1723|91|0|0|-6.375|7.131|
|7614|familiar|4|1725|91|1722|93|6|0|-5.587|6.211|
|7614|familiar|6|92|1575|105|232|330|1|-2.157|2.998|
|7614|familiar|8|169|106|95|239|1597|435|10.846|0.382|
|7614|omitted|2|0|47|574|0|0|0|-6.418|7.179|
|7614|omitted|4|576|0|565|1|2|0|-5.670|6.282|
|7614|omitted|6|40|51|50|16|11|0|-6.510|7.078|
|7614|omitted|8|77|7|48|11|36|0|-13.470|13.974|

## Time to verified checkpoints

Seconds by seed include the prior endpoint replay, split
restart, training, assessment and save. Archive is the
separate verified transfer.

### Earlier switch

|Seed|Setup|Restore|Replay|Split|Train|Probe|Save|Run|Archive|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|5.80|31.80|445.18|4.31|343.47|445.87|3.00|1279.48|36|
|7613|5.93|38.11|445.65|4.41|366.06|445.95|3.27|1309.42|36|
|7614|6.22|39.60|445.08|4.18|401.00|446.13|3.20|1345.47|36|

### Later switch

|Seed|Setup|Restore|Replay|Split|Train|Probe|Save|Run|Archive|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|6.95|34.22|445.18|4.39|343.03|446.04|2.96|1282.83|37|
|7613|6.50|33.11|445.53|4.48|359.98|446.08|2.76|1298.49|40|
|7614|6.39|33.32|445.28|4.22|367.82|445.91|3.06|1306.04|37|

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
|49152|73728|12|1351|1363|1372|1460|11881|34267|45690|
|24576|49152|11|1344|1375|1409|1502|12038|21197|47203|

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
|49152|73728|familiar|445|559|310|189|296|0.900000|0.038346|
|49152|73728|omitted|0|0|0|3|2|0.000000|0.000000|
|24576|49152|familiar|484|447|480|231|154|0.939414|0.066566|
|24576|49152|omitted|0|0|0|4|0|0.000000|0.000000|

## Reproduce

Use training revision `f64e611` and the [registered launch
instructions](../../SUBSTEPS-FIELD-SWITCH.md#reproduce-a-switch-block).
Use field endpoint and start 49152 and 70656 for the late run,
then 24576 and 46080 for the early run. Each reader used its
own verified parent, including optimizer history. All six
boundary replays, split restarts, CPU checks and archive
readbacks passed. Assessments used development data only.

[Earlier aggregate](switch-24576-49152.jsonl) ·
[Later aggregate](switch-49152-73728.jsonl) ·
[Clock](switch-clock-16.jsonl) ·
[Program counts](switch-programs-24576.json) ·
[Generator](../../../../../sss/suites/ascii_school/reader_substeps_field_switch.py) ·
[Runner](../../../../../sss_integration/reader_substeps_p4.py) ·
[Audit](../../../../../tools/residual/reader_substeps_field_switch.py) ·
[Clock audit](../../../../../tools/residual/reader_substeps_switch_clock.py)

```sh
python -BS -m tools.residual.reader_substeps_field_switch 24576 49152
python -BS -m tools.residual.reader_substeps_field_switch 49152 73728 --pair
python -BS -m tools.residual.reader_substeps_switch_clock 16
python -BS -m tools.residual.reader_substeps_switch_programs 24576
python -BS -m tools.residual.reader_substeps_switch_edits 24576
python -BS -m tools.residual.reader_substeps_switch_chart 24576
python -BS -m tools.residual.reader_substeps_switch_pairs composition --rates
python -BS -m unittest sss_tests.test_reader_substep_switch_24576
```

The [paired audit](../../../../../tools/residual/reader_substeps_switch_pairs.py)
uses the 36,864 and 49,152 early directories, then 61,440
and 73,728 late. Use the [program audit](../../../../../tools/residual/reader_substeps_switch_programs.py)
with the total-update directories 46,080, 49,152, 70,656
and 73,728 in that order to rebuild the program counts from
authenticated records. The [edit audit](../../../../../tools/residual/reader_substeps_switch_edits.py)
and [chart](../../../../../tools/residual/reader_substeps_switch_chart.py)
need only the aggregate files. These descriptive breakdowns
leave the original assessments and gates in place.

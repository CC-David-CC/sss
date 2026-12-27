# Sequence readers after 49,152 updates of staged or direct practice

**Staging improved strict familiar retention for two sequence
readers. The third tied at zero. Neither schedule retained
a strict BA group.** Direct practice improved familiar
practice scores for every seed in the final block, while
each reader answered fewer fresh familiar requests correctly.

This [registered comparison](../../SUBSTEPS.md#pair-the-final-schedule-readings)
starts each pair from the same weights. All readers received
393,216 examples counting repeats and 39,321,600 positions.
Staged practice used 12,288 updates each for one read (V)
and field choice (F), then 24,576 for composition (C).
Direct practice spent all 49,152 updates on C. It had twice
the composition exposure. The separate comparison below
matches C by reading direct practice at its halfway point.
BA, the order B followed by A, was absent from training.
The familiar programs were AA, AB and BB.

## What survived from [36,864](DIRECT-SEQUENCE-36864.md) to 49,152?

Staged 7612 kept 302 fresh familiar groups and staged 7614
kept 29, or 0.253 and 0.024 per runner second respectively.
All were new relative to 24,576. For 7614 that small retained
set accompanied 188 losses and 45 gains. The zero gain for
7613 prevents a directional result across seeds.

A group passes only if all [six responses](../BA-VIEWS.md)
are correct through the stop. Retention requires passing at
both readings. Differences are staged minus direct.
Practice uses 64 tables. Validation and fresh each use 48
other tables with 1,728 familiar groups and 576 BA groups.
Both development panels were scored repeatedly. Two thirds
of familiar groups have an edit that asks for BA.

|Panel|Family|7612|7613|7614|Min|Max|Consistent sign favors|
|---:|---:|---:|---:|---:|---:|---:|---:|
|practice|familiar|482|0|41|0|482|unresolved|
|practice|omitted|0|0|0|0|0|unresolved|
|validation|familiar|326|0|51|0|326|unresolved|
|validation|omitted|0|0|0|0|0|unresolved|
|fresh|familiar|302|0|29|0|302|unresolved|
|fresh|omitted|0|0|0|0|0|unresolved|

Both, Staged only, Control only and Neither partition each
panel by retention. New counts retained groups that failed
at 24,576, including possible recoveries. Wins and ties
compare retained counts per table. SD is the sample standard
deviation of those differences. Tables, panels and edits
do not increase the number of independent training seeds.

|Seed|Panel|Family|Both|Staged only|Control only|Neither|Staged new|Control new|Staged wins|Ties|Control wins|SD|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|practice|familiar|0|482|0|1822|482|0|64|0|0|2.06|
|7612|practice|omitted|0|0|0|768|0|0|0|64|0|0.00|
|7612|validation|familiar|0|326|0|1402|326|0|48|0|0|2.22|
|7612|validation|omitted|0|0|0|576|0|0|0|48|0|0.00|
|7612|fresh|familiar|0|302|0|1426|302|0|48|0|0|2.07|
|7612|fresh|omitted|0|0|0|576|0|0|0|48|0|0.00|
|7613|practice|familiar|0|0|0|2304|0|0|0|64|0|0.00|
|7613|practice|omitted|0|0|0|768|0|0|0|64|0|0.00|
|7613|validation|familiar|0|0|0|1728|0|0|0|48|0|0.00|
|7613|validation|omitted|0|0|0|576|0|0|0|48|0|0.00|
|7613|fresh|familiar|0|0|0|1728|0|0|0|48|0|0.00|
|7613|fresh|omitted|0|0|0|576|0|0|0|48|0|0.00|
|7614|practice|familiar|0|41|0|2263|41|0|31|33|0|0.78|
|7614|practice|omitted|0|0|0|768|0|0|0|64|0|0.00|
|7614|validation|familiar|0|51|0|1677|51|0|29|19|0|1.06|
|7614|validation|omitted|0|0|0|576|0|0|0|48|0|0.00|
|7614|fresh|familiar|0|29|0|1699|29|0|23|25|0|0.74|
|7614|fresh|omitted|0|0|0|576|0|0|0|48|0|0.00|

## Did the readers acquire the practiced requests?

Both versions of 7613 met the stall rule. No reader met
the acquisition thresholds at both readings. Staged 7612
finished above both thresholds but had answered only
2,129 of 2,304 familiar practice originals at 36,864.
Direct 7612 rose from 827 to 1,938 on practice while fresh
fell from 153 to 133. Direct 7614 rose from 789 to 1,899
while fresh fell from 170 to 143. The extra practice fit
did not carry over to these tables.

The [stall rule](../../SUBSTEPS-STALLS.md#when-to-investigate)
uses the last two full multiples of 12,288 composition
updates. First step gives the earlier reading in total
updates. The second reading is at 49,152. Practice and
Fresh count correct familiar originals out of 2,304 and
1,728. The two gates require at least 90% strict retention
on each development panel over the final two save boundaries.

|Seed|Schedule|First step|Practice 1|Fresh 1|Practice 2|Fresh 2|Stall|Acquired|Familiar gate|BA gate|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|36864|2129|1573|2287|1675|False|False|False|False|
|7612|direct|36864|827|153|1938|133|False|False|False|False|
|7613|staged|36864|317|166|540|202|True|False|False|False|
|7613|direct|36864|475|213|1135|167|True|False|False|False|
|7614|staged|36864|1901|1422|1526|1112|False|False|False|False|
|7614|direct|36864|789|170|1899|143|False|False|False|False|

### Exact responses and locations

Practice, Replay and Fresh count correct stopped originals
on practice, validation and fresh tables. All remaining
columns use fresh tables. Kept, Lost and Gained compare
strict groups with 36,864. Row 1 and Row 2 count native
top locations at blocks four and six. Exact there requires
both locations and the stopped answer correct. Margin
compares the true symbol logit with the best alternative.

|Seed|Schedule|Family|Practice|Replay|Fresh|Strict|Kept|Lost|Gained|Row 1|Row 2|Both|Exact there|Stop|Margin|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|familiar|2287|1697|1675|506|302|76|204|1720|1697|1696|1669|1728|9.75|
|7612|staged|omitted|23|18|17|1|0|0|1|482|5|5|5|576|-11.07|
|7612|direct|familiar|1938|162|133|0|0|0|0|1719|159|159|19|1728|-6.35|
|7612|direct|omitted|53|54|57|0|0|0|0|3|0|0|0|576|-5.87|
|7613|staged|familiar|540|173|202|0|0|0|0|1714|146|145|27|1728|-1.09|
|7613|staged|omitted|50|49|47|0|0|0|0|243|15|4|1|576|-1.29|
|7613|direct|familiar|1135|169|167|0|0|0|0|1667|144|142|16|1728|-3.05|
|7613|direct|omitted|51|50|52|0|0|0|0|557|1|1|0|576|-3.50|
|7614|staged|familiar|1526|1163|1112|74|29|188|45|1653|1208|1201|1092|1728|1.48|
|7614|staged|omitted|28|18|16|0|0|0|0|516|0|0|0|576|-5.69|
|7614|direct|familiar|1899|129|143|0|0|0|0|1651|154|145|18|1728|-5.13|
|7614|direct|omitted|22|37|46|0|0|0|0|8|47|1|0|576|-4.31|

|Seed|Panel|Family|Exact difference|Strict difference|Kept difference|
|---:|---:|---:|---:|---:|---:|
|7612|validation|familiar|1535|530|326|
|7612|validation|omitted|-36|1|0|
|7612|fresh|familiar|1542|506|302|
|7612|fresh|omitted|-40|1|0|
|7613|validation|familiar|4|0|0|
|7613|validation|omitted|-1|0|0|
|7613|fresh|familiar|35|0|0|
|7613|fresh|omitted|-5|0|0|
|7614|validation|familiar|1034|95|51|
|7614|validation|omitted|-19|0|0|
|7614|fresh|familiar|969|74|29|
|7614|fresh|omitted|-30|0|0|

### All transitions for direct practice

|Seed|Programs|Panel|N|Exact|Strict|Kept|Lost|New|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|practice|2304|1938|35|0|3|35|
|7612|familiar|validation|1728|162|0|0|0|0|
|7612|familiar|fresh|1728|133|0|0|0|0|
|7612|omitted|practice|768|53|2|0|0|2|
|7612|omitted|validation|576|54|0|0|0|0|
|7612|omitted|fresh|576|57|0|0|0|0|
|7613|familiar|practice|2304|1135|5|0|0|5|
|7613|familiar|validation|1728|169|0|0|0|0|
|7613|familiar|fresh|1728|167|0|0|0|0|
|7613|omitted|practice|768|51|0|0|0|0|
|7613|omitted|validation|576|50|0|0|0|0|
|7613|omitted|fresh|576|52|0|0|0|0|
|7614|familiar|practice|2304|1899|38|0|0|38|
|7614|familiar|validation|1728|129|0|0|0|0|
|7614|familiar|fresh|1728|143|0|0|0|0|
|7614|omitted|practice|768|22|0|0|0|0|
|7614|omitted|validation|576|37|0|0|0|0|
|7614|omitted|fresh|576|46|0|0|0|0|

## Where did the answers fail?

All direct readers generated every stop correctly. They
located the first row on at least 1,651 of the 1,728 fresh
familiar originals but found both rows on at most 159.
Direct 7613 found the first row on 557 of 576 fresh BA
originals and the second on just one. Seeds 7612 and 7614
also struggled with the first location on BA. These are
different patterns of failure under the same objective.
The native intermediate key remains unknown.

Within direct practice the two Exact columns count
successes when both locations were right and when only the
first was right. Trace 1 and Trace 2 use auxiliary heads.
The next table follows all 576 fresh BA originals through
the network. Key and order distances measure changes in
state after the corresponding edits.

|Seed|Programs|Row 1|Row 2|Both|Exact|First only|Exact|Trace 1|Trace 2|Stop|Margin|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|1719|159|159|19|1560|112|1720|134|1728|-6.350|
|7612|omitted|3|0|0|0|3|0|4|1|576|-5.865|
|7613|familiar|1667|144|142|16|1525|148|1665|158|1728|-3.049|
|7613|omitted|557|1|1|0|556|52|552|2|576|-3.504|
|7614|familiar|1651|154|145|18|1506|118|1653|154|1728|-5.131|
|7614|omitted|8|47|1|0|7|1|9|48|576|-4.312|

|Seed|Block|Row 1|Row 2|Trace 1|Trace 2|Exact|Margin|Key distance|Order distance|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|2|153|19|2|41|50|-2.43|8094.7|6837.0|
|7612|4|3|38|4|40|46|-2.90|10054.8|9028.5|
|7612|6|72|0|197|1|49|-3.56|12087.9|11351.3|
|7612|8|98|27|151|4|57|-5.87|18526.0|17795.7|
|7613|2|28|21|552|0|50|-2.49|8269.6|7647.0|
|7613|4|557|0|552|0|52|-2.31|9350.3|8530.1|
|7613|6|169|1|133|2|49|-2.51|15625.6|13263.8|
|7613|8|35|25|116|2|52|-3.50|27916.8|23336.3|
|7614|2|30|26|7|34|52|-1.22|2319.1|3386.4|
|7614|4|8|34|9|34|35|-1.87|3868.0|4167.2|
|7614|6|1|47|0|48|59|-2.13|5727.1|5844.4|
|7614|8|45|19|0|49|46|-4.31|9821.2|9733.3|

### Edits and controls

Key and operation changes require different answers. Order
and alternative paths preserve them. Each edit column counts
both responses correct. Flips count changes including stops.
Distinct and Mode give response diversity and the most
frequent response count over all six views.

|Seed|Schedule|Family|Key|Flips|Op 1|Flips|Op 2|Flips|Order|Flips|Alt|Flips|Distinct|Mode|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|familiar|1624|1719|1111|1687|1090|1323|1647|73|1109|614|12|934|
|7612|staged|omitted|1|550|17|537|16|181|8|179|17|556|12|331|
|7612|direct|familiar|9|1554|11|1488|14|1532|21|1513|14|1554|14|1511|
|7612|direct|omitted|7|524|3|426|8|516|10|505|8|518|14|528|
|7613|staged|familiar|30|1603|11|1263|13|1447|67|1281|22|1577|12|1444|
|7613|staged|omitted|4|521|1|231|5|443|10|416|4|529|12|503|
|7613|direct|familiar|19|1596|16|1507|12|1433|34|1462|12|1591|12|1259|
|7613|direct|omitted|3|528|4|457|4|369|14|454|6|525|12|397|
|7614|staged|familiar|705|1650|486|1617|536|1152|912|634|577|1007|12|1275|
|7614|staged|omitted|1|544|10|527|4|64|4|246|13|549|12|464|
|7614|direct|familiar|13|1562|8|1289|19|1524|15|1524|14|1549|13|1215|
|7614|direct|omitted|5|524|2|267|7|480|7|500|6|523|13|424|

On familiar originals direct 7612 changed its response on
1,554 key edits but answered both versions correctly on nine.
Reordering the rows changed 1,513 responses despite
preserving every target. The solver passed every group.
Even reversing the operations passed more strict groups
than these direct readers on both families.

The next two tables give direct results first on originals
and then on strict groups for the solver and shortcuts.
Shift uses another table's output, AB a fixed program and
Reverse the opposite operation order. Gate refers to the
reader. The final table compares AB and BA on the same key
when the two correct answers coincide or differ.

|Seed|Programs|Solver|Constant|Blind|Shift|ID|First|Last|AB|Reverse|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|1728|144|0|154|238|129|144|576|1220|
|7612|omitted|576|48|0|55|43|53|38|68|68|
|7613|familiar|1728|144|144|184|238|129|144|576|1220|
|7613|omitted|576|48|48|45|43|53|38|68|68|
|7614|familiar|1728|144|144|162|238|129|144|576|1220|
|7614|omitted|576|48|48|40|43|53|38|68|68|

|Seed|Programs|Distinct|Mode|Solver|Constant|Blind|Shift|ID|First|Last|AB|Reverse|Gate|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|14|1511|1728|0|0|0|0|0|0|0|33|False|
|7612|omitted|14|528|576|0|0|0|0|0|0|0|11|False|
|7613|familiar|12|1259|1728|0|0|0|0|0|0|0|33|False|
|7613|omitted|12|397|576|0|0|0|0|0|0|0|11|False|
|7614|familiar|13|1215|1728|0|0|0|0|0|0|0|33|False|
|7614|omitted|13|424|576|0|0|0|0|0|0|0|11|False|

|Seed|Endpoints|N|Flips|Both|
|---:|---:|---:|---:|---:|
|7612|equal|68|44|1|
|7612|different|508|329|2|
|7613|equal|68|64|0|
|7613|different|508|468|7|
|7614|equal|68|59|2|
|7614|different|508|454|0|

## If the program stays fixed

This [descriptive audit](../../SUBSTEPS.md#how-much-of-the-practiced-computation-survives-edits)
compares the original, a changed key and a reordered table.
Three requires all three stopped responses correct. Also
located adds both native top locations on the original.
Kept three requires all three views at both readings.
Both wrong flips counts changes of response on key edits
when neither response was correct. Same wrong counts a
repeated wrong response on reordered rows.

|Seed|Panel|Family|Schedule|Exact|Key pair|Order pair|Both wrong flips|Same wrong|Three|Also located|Kept three|Kept six|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|practice|familiar|staged|2287|2271|2236|0–1|4|2220–2236|2218–2236|1766–1965|482|
|7612|practice|familiar|direct|1938|1633|230|6–61|52|35–230|0–230|0–206|0|
|7612|practice|omitted|staged|23|1|10|687–723|546|0–1|0–1|0–1|0|
|7612|practice|omitted|direct|53|6|12|611–668|66|2–6|0|0–6|0|
|7612|validation|familiar|staged|1697|1666|1652|0|1|1621–1652|1620–1652|1234–1427|326|
|7612|validation|familiar|direct|162|21|19|1288–1425|196|0–19|0–19|0–19|0|
|7612|validation|omitted|staged|18|1|6|514–541|400|1|0–1|0–1|0|
|7612|validation|omitted|direct|54|3|5|427–471|77|0–3|0|0–3|0|
|7612|fresh|familiar|staged|1675|1624|1647|0–2|8|1596–1624|1590–1624|1204–1431|302|
|7612|fresh|familiar|direct|133|9|21|1297–1471|194|0–9|0–9|0–9|0|
|7612|fresh|omitted|staged|17|1|8|517–543|389|1|0–1|0–1|0|
|7612|fresh|omitted|direct|57|7|10|417–469|61|0–7|0|0–3|0|
|7613|practice|familiar|staged|540|141|142|1218–1365|419|0–141|0–94|0–44|0|
|7613|practice|familiar|direct|1135|607|166|493–641|193|5–166|0–166|0–102|0|
|7613|practice|omitted|staged|50|3|17|604–671|171|0–3|0–2|0–3|0|
|7613|practice|omitted|direct|51|1|9|611–667|157|0–1|0|0–1|0|
|7613|validation|familiar|staged|173|20|44|1266–1402|374|0–20|0–12|0–11|0|
|7613|validation|familiar|direct|169|6|27|1293–1396|219|0–6|0–6|0–6|0|
|7613|validation|omitted|staged|49|3|10|442–481|132|0–3|0–2|0–2|0|
|7613|validation|omitted|direct|50|6|8|441–482|100|0–6|0|0–2|0|
|7613|fresh|familiar|staged|202|30|67|1229–1354|380|0–30|0–27|0–15|0|
|7613|fresh|familiar|direct|167|19|34|1281–1413|232|0–19|0–16|0–19|0|
|7613|fresh|omitted|staged|47|4|10|431–486|150|0–4|0–1|0–4|0|
|7613|fresh|omitted|direct|52|3|14|427–475|108|0–3|0|0–3|0|
|7614|practice|familiar|staged|1526|1014|1258|175–266|269|746–1014|723–1014|41–1014|41|
|7614|practice|familiar|direct|1899|1574|214|21–80|46|38–214|0–214|0–121|0|
|7614|practice|omitted|staged|28|4|5|674–716|423|0–4|0–2|0|0|
|7614|practice|omitted|direct|22|0|2|679–723|88|0|0|0|0|
|7614|validation|familiar|staged|1163|779|943|104–181|214|559–779|534–779|51–779|51|
|7614|validation|familiar|direct|129|13|23|1324–1483|164|0–13|0–11|0–13|0|
|7614|validation|omitted|staged|18|0|7|505–540|332|0|0|0|0|
|7614|validation|omitted|direct|37|2|3|452–504|45|0–2|0|0–2|0|
|7614|fresh|familiar|staged|1112|705|912|131–209|182|505–705|485–705|29–705|29|
|7614|fresh|familiar|direct|143|13|15|1289–1455|189|0–13|0–13|0–13|0|
|7614|fresh|omitted|staged|16|1|4|513–543|326|0–1|0|0–1|0|
|7614|fresh|omitted|direct|46|5|7|437–489|69|0–5|0|0–4|0|

The lower and upper bounds refer to staged minus direct
for Kept three. A range reflects missing joint counts.
The six-view difference uses observed intersections.

|Seed|Panel|Family|Lower bound|Upper bound|Six-view gain|
|---:|---:|---:|---:|---:|---:|
|7612|practice|familiar|1560|1965|482|
|7612|practice|omitted|-6|1|0|
|7612|validation|familiar|1215|1427|326|
|7612|validation|omitted|-3|1|0|
|7612|fresh|familiar|1195|1431|302|
|7612|fresh|omitted|-3|1|0|
|7613|practice|familiar|-102|44|0|
|7613|practice|omitted|-1|3|0|
|7613|validation|familiar|-6|11|0|
|7613|validation|omitted|-2|2|0|
|7613|fresh|familiar|-19|15|0|
|7613|fresh|omitted|-3|4|0|
|7614|practice|familiar|-80|1014|41|
|7614|practice|omitted|0|0|0|
|7614|validation|familiar|38|779|51|
|7614|validation|omitted|-2|0|0|
|7614|fresh|familiar|16|705|29|
|7614|fresh|omitted|-4|1|0|

Across all four programs, Lost and Gained refer to
correctness before and after reordering at 49,152.

|Seed|Panel|Schedule|N|Original|Reordered|Both|Lost|Gained|Lost familiar|Lost BA|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|practice|staged|3072|2310|2282|2246|64|36|51|13|
|7612|practice|direct|3072|1991|336|242|1749|94|1708|41|
|7613|practice|staged|3072|590|346|159|431|187|398|33|
|7613|practice|direct|3072|1186|319|175|1011|144|969|42|
|7614|practice|staged|3072|1554|1563|1263|291|300|268|23|
|7614|practice|direct|3072|1921|303|216|1705|87|1685|20|
|7612|validation|staged|2304|1715|1694|1658|57|36|45|12|
|7612|validation|direct|2304|216|189|24|192|165|143|49|
|7613|validation|staged|2304|222|204|54|168|150|129|39|
|7613|validation|direct|2304|219|198|35|184|163|142|42|
|7614|validation|staged|2304|1181|1148|950|231|198|220|11|
|7614|validation|direct|2304|166|224|26|140|198|106|34|
|7612|fresh|staged|2304|1692|1709|1655|37|54|28|9|
|7612|fresh|direct|2304|190|205|31|159|174|112|47|
|7613|fresh|staged|2304|249|250|77|172|173|135|37|
|7613|fresh|direct|2304|219|237|48|171|189|133|38|
|7614|fresh|staged|2304|1128|1180|916|212|264|200|12|
|7614|fresh|direct|2304|189|193|22|167|171|128|39|

## Single reads, field choice and externally sequenced calls

Strict isolated reads, strict field choice and externally
sequenced BA all scored zero under both schedules. The
direct readers never practiced the isolated requests.
The [staged readers](STAGED-PAIR.md) previously practiced
the component skills. Neither condition supports a claim
of reliable reuse here.

The first table counts strict groups on 1,152 fresh requests
per prompt and 1,072 conflicting field choices. Supplied BA
requires two correct calls across every view of a group.
Shift and Start score final answers on originals after
offsetting the emitted key or reusing the starting key.
The next table counts stopped originals for direct practice
except for Conflict strict and Path strict.

|Seed|Schedule|Value|Destination|Next key|Conflict|Supplied BA|Shift|Start|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|0|0|0|0|0|0|75|
|7612|direct|0|0|0|0|0|0|42|
|7613|staged|0|0|0|0|0|0|47|
|7613|direct|0|0|0|0|0|0|46|
|7614|staged|0|0|0|0|0|0|52|
|7614|direct|0|0|0|0|0|0|63|

|Seed|Value|Destination|Next key|Conflict strict|Final|Shift|Original|Path strict|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|92|0|0|0|0|0|42|0|
|7613|88|0|0|0|0|0|46|0|
|7614|94|0|0|0|0|0|63|0|

Each interval spans 3,072 updates. C loss is the mean
answer and stop loss for composition practice. Row through
New describe single-value requests on the fresh panel.

|Seed|Step|C loss|Row|Symbol|Stop|Exact|Strict|Kept|Lost|New|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|39936|0.9760|1098|83|1152|83|0|0|0|0|
|7612|43008|0.8892|967|115|1150|115|1|0|0|1|
|7612|46080|0.6082|1058|94|1152|94|0|0|1|0|
|7612|49152|0.4073|1106|92|1152|92|0|0|0|0|
|7613|39936|1.1563|1105|94|1151|94|0|0|0|0|
|7613|43008|1.0992|1125|88|1150|88|0|0|0|0|
|7613|46080|1.0148|1114|89|1151|89|0|0|0|0|
|7613|49152|0.8910|1086|88|1152|88|0|0|0|0|
|7614|39936|0.9531|544|95|1152|95|0|0|0|0|
|7614|43008|0.7860|597|90|1152|90|0|0|0|0|
|7614|46080|0.6217|677|89|1152|89|0|0|0|0|
|7614|49152|0.4421|688|94|1152|94|0|0|0|0|

## What if both readers receive 24,576 composition batches?

On fresh familiar originals the staged endpoints led the
halfway direct readings by 1,528, 23 and 924 answers.
On BA originals the direct readings led by 34 and 36 for
7612 and 7614, while staged 7613 led by five. Just one
fresh BA group passed all six views across these six
endpoints. It was in staged 7612.

Here staged practice used twice as many total positions.
Kept compares adjacent saves within each schedule. Their
composition histories differ at the preceding save, so
the paired difference in retention is left blank.

|Seed|Schedule|Step|V|F|C|Positions|Train s|Run s|Relay s|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|49152|12288|12288|24576|39321600|653.02|1192.98|65.40|
|7612|direct|24576|0|0|24576|19660800|333.57|610.59|32.05|
|7613|staged|49152|12288|12288|24576|39321600|659.82|1186.87|51.29|
|7613|direct|24576|0|0|24576|19660800|333.14|603.85|25.55|
|7614|staged|49152|12288|12288|24576|39321600|659.51|1192.51|61.41|
|7614|direct|24576|0|0|24576|19660800|331.79|609.05|32.45|

|Seed|Schedule|Family|Practice|Replay|Fresh|Strict|Kept|Lost|Gained|Row 1|Row 2|Both|Exact there|Stop|Margin|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|familiar|2287|1697|1675|506|302|76|204|1720|1697|1696|1669|1728|9.75|
|7612|staged|omitted|23|18|17|1|0|0|1|482|5|5|5|576|-11.07|
|7612|direct|familiar|335|148|147|0|0|0|0|1724|158|157|26|1728|-0.60|
|7612|direct|omitted|62|45|51|0|0|0|0|0|0|0|0|576|-0.67|
|7613|staged|familiar|540|173|202|0|0|0|0|1714|146|145|27|1728|-1.09|
|7613|staged|omitted|50|49|47|0|0|0|0|243|15|4|1|576|-1.29|
|7613|direct|familiar|328|183|179|0|0|0|0|1701|127|123|13|1728|-0.43|
|7613|direct|omitted|55|46|42|0|0|0|0|564|0|0|0|576|-0.53|
|7614|staged|familiar|1526|1163|1112|74|29|188|45|1653|1208|1201|1092|1728|1.48|
|7614|staged|omitted|28|18|16|0|0|0|0|516|0|0|0|576|-5.69|
|7614|direct|familiar|415|184|188|0|0|0|0|1636|154|147|17|1728|-0.74|
|7614|direct|omitted|60|41|52|0|0|0|0|150|41|12|0|576|-0.95|

|Seed|Schedule|Family|Key|Flips|Op 1|Flips|Op 2|Flips|Order|Flips|Alt|Flips|Distinct|Mode|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|familiar|1624|1719|1111|1687|1090|1323|1647|73|1109|614|12|934|
|7612|staged|omitted|1|550|17|537|16|181|8|179|17|556|12|331|
|7612|direct|familiar|11|1395|5|1066|8|1198|36|1272|17|1456|12|2852|
|7612|direct|omitted|2|441|3|344|2|400|14|425|5|490|12|944|
|7613|staged|familiar|30|1603|11|1263|13|1447|67|1281|22|1577|12|1444|
|7613|staged|omitted|4|521|1|231|5|443|10|416|4|529|12|503|
|7613|direct|familiar|17|1339|21|1154|9|1277|132|512|21|1561|11|2572|
|7613|direct|omitted|4|521|3|174|1|255|29|202|5|533|11|648|
|7614|staged|familiar|705|1650|486|1617|536|1152|912|634|577|1007|12|1275|
|7614|staged|omitted|1|544|10|527|4|64|4|246|13|549|12|464|
|7614|direct|familiar|25|1458|18|1273|16|1343|81|1082|19|1544|12|2094|
|7614|direct|omitted|2|489|2|237|4|285|26|303|7|526|12|573|

|Seed|Schedule|Value|Destination|Next key|Conflict|Supplied BA|Shift|Start|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|0|0|0|0|0|0|75|
|7612|direct|0|0|0|0|0|0|54|
|7613|staged|0|0|0|0|0|0|47|
|7613|direct|0|0|0|0|0|0|45|
|7614|staged|0|0|0|0|0|0|52|
|7614|direct|0|0|0|0|0|0|50|

|Seed|Panel|Family|Exact difference|Strict difference|Kept difference|
|---:|---:|---:|---:|---:|---:|
|7612|validation|familiar|1549|530|—|
|7612|validation|omitted|-27|1|—|
|7612|fresh|familiar|1528|506|—|
|7612|fresh|omitted|-34|1|—|
|7613|validation|familiar|-10|0|—|
|7613|validation|omitted|3|0|—|
|7613|fresh|familiar|23|0|—|
|7613|fresh|omitted|5|0|—|
|7614|validation|familiar|979|95|—|
|7614|validation|omitted|-23|0|—|
|7614|fresh|familiar|924|74|—|
|7614|fresh|omitted|-36|0|—|

## Retained fresh groups per second

Runner time includes restart, evaluation and save. Relay
is separate and can overlap the save. Use each history's
own seconds. Neither measure includes time queued between
launches. V, F and C count updates. The second table uses
the measured intersections above.

|Seed|Schedule|Step|V|F|C|Positions|Train s|Run s|Relay s|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|49152|12288|12288|24576|39321600|653.02|1192.98|65.40|
|7612|direct|49152|0|0|49152|39321600|666.50|1252.85|110.70|
|7613|staged|49152|12288|12288|24576|39321600|659.82|1186.87|51.29|
|7613|direct|49152|0|0|49152|39321600|666.27|1267.97|126.14|
|7614|staged|49152|12288|12288|24576|39321600|659.51|1192.51|61.41|
|7614|direct|49152|0|0|49152|39321600|665.26|1199.16|59.00|

|Seed|Schedule|Family|Kept|New retained|Run s|Kept/s|New retained/s|
|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|staged|familiar|302|302|1192.98|0.253148|0.253148|
|7612|staged|omitted|0|0|1192.98|0.000000|0.000000|
|7612|direct|familiar|0|0|1252.85|0.000000|0.000000|
|7612|direct|omitted|0|0|1252.85|0.000000|0.000000|
|7613|staged|familiar|0|0|1186.87|0.000000|0.000000|
|7613|staged|omitted|0|0|1186.87|0.000000|0.000000|
|7613|direct|familiar|0|0|1267.97|0.000000|0.000000|
|7613|direct|omitted|0|0|1267.97|0.000000|0.000000|
|7614|staged|familiar|29|29|1192.51|0.024319|0.024319|
|7614|staged|omitted|0|0|1192.51|0.000000|0.000000|
|7614|direct|familiar|0|0|1199.16|0.000000|0.000000|
|7614|direct|omitted|0|0|1199.16|0.000000|0.000000|

For direct practice, Low and High bound new retained groups
from the public totals alone. Charged adds the whole relay
time to runner time. The last three timing columns cover
the four blocks. The others cover only the final block.

|Seed|Programs|Low|High|Low/s|High/s|Charged low/s|Charged high/s|
|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|0|0|0.0000|0.0000|0.0000|0.0000|
|7612|omitted|0|0|0.0000|0.0000|0.0000|0.0000|
|7613|familiar|0|0|0.0000|0.0000|0.0000|0.0000|
|7613|omitted|0|0|0.0000|0.0000|0.0000|0.0000|
|7614|familiar|0|0|0.0000|0.0000|0.0000|0.0000|
|7614|omitted|0|0|0.0000|0.0000|0.0000|0.0000|

|Seed|Setup|Restore|Replay|Split|Train|Probe|Save|Elapsed|Archive|All train|All elapsed|All archive|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|2.23|3.84|49.14|7.46|166.96|58.57|10.17|298.48|16.73|666.50|1252.85|110.70|
|7613|2.22|3.88|50.40|5.58|166.25|58.50|78.82|365.73|84.57|666.27|1267.97|126.14|
|7614|2.21|3.89|50.53|5.56|167.21|58.56|4.28|292.33|10.72|665.26|1199.16|59.00|

## Reproduction

The connection monitoring direct 7613 closed. The original
process reached the endpoint. A second connection confirmed
the source, incoming identity, row digests and archive
receipt after the guard released its lock. The relay took
84.571 seconds. No run was replaced. All three final direct
histories passed split restart, independent CPU checks and
verified archival. No protected evaluation was used.

Use the [comparison runner](../../SUBSTEPS.md#rebuild-the-panels-and-compare-schedules)
at `9b093bd` and the [schedule audit](../../../../../tools/residual/reader_substeps_schedule_pairs.py).
These [paired counts](schedule-pairs-sequence-direct.json) come from three saved
boundaries per arm. Original group flags remain private.
The public checks verify the endpoints, transitions and
bounds. They cannot recover the underlying group assignments.

[7612](compare-7612-sequence-direct-49152.json) · [7613](compare-7613-sequence-direct-49152.json) · [7614](compare-7614-sequence-direct-49152.json)

```sh
python -BS -m tools.residual.reader_substeps_schedule_pairs sequence direct
python -BS -m tools.residual.reader_substeps_schedule_edits sequence direct
python -BS -m tools.residual.reader_substeps_trajectories sequence direct
python -BS -m tools.residual.reader_substeps_curricula sequence direct 49152 --match composition
python -BS -m unittest sss_tests.test_reader_substep_direct_sequence_49152
```

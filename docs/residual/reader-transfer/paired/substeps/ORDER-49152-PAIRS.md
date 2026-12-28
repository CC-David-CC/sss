# Which answers changed when practice moved?

[Main results](ORDER-49152.md) · [All marginal counts](ORDER-49152-TABLES.md) · [Paired counts](order-turnover-49152.json)

Each contrast starts from one verified field checkpoint and compares
the same original requests at 49,152 updates. Base preserves the
practice order. Shift moves intact batches earlier by one third
(phase 1) or two thirds (phase 2) of each window. A correct answer
includes the stop. Both, New, Lost and Neither partition requests by
which readers answered correctly. New and Lost describe differences
between schedules at a fixed time. The [retention tables](ORDER-49152-TABLES.md)
track the same reader across time.

Each table contains 36 familiar requests and 12 omitted BA requests.
There are 64 practice tables and 48 each on validation and fresh.
BA stays out of training even on practice tables. Up, Tied and Down
count tables by the sign of the within-table difference. SD is the
sample standard deviation of that difference in correct originals
per table. It describes variation across tables within this pair of
models. The same phase-zero answers enter two comparisons.

|Init|Stream|Phase|Panel|Orders|Base|Shift|Delta|Both|New|Lost|Neither|Up|Tied|Down|SD|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|7612|1|practice|familiar|2288|2251|-37|2235|16|53|0|10|25|29|1.55|
|7612|7612|1|practice|omitted|304|97|-207|44|53|260|411|1|3|60|1.53|
|7612|7612|1|validation|familiar|1716|1669|-47|1657|12|59|0|4|13|31|1.08|
|7612|7612|1|validation|omitted|232|79|-153|28|51|204|293|0|1|47|1.48|
|7612|7612|1|fresh|familiar|1693|1658|-35|1625|33|68|2|7|11|30|2.33|
|7612|7612|1|fresh|omitted|246|88|-158|34|54|212|276|1|1|46|1.47|
|7613|7613|1|practice|familiar|410|2289|1879|406|1883|4|11|64|0|0|3.08|
|7613|7613|1|practice|omitted|55|64|9|9|55|46|658|28|17|19|1.22|
|7613|7613|1|validation|familiar|177|1708|1531|177|1531|0|20|48|0|0|2.09|
|7613|7613|1|validation|omitted|42|42|0|14|28|28|506|18|16|14|1.09|
|7613|7613|1|fresh|familiar|170|1716|1546|168|1548|2|10|48|0|0|1.84|
|7613|7613|1|fresh|omitted|47|37|-10|8|29|39|500|14|15|19|1.22|
|7614|7614|1|practice|familiar|310|1851|1541|282|1569|28|425|64|0|0|2.46|
|7614|7614|1|practice|omitted|56|50|-6|3|47|53|665|16|25|23|1.09|
|7614|7614|1|validation|familiar|150|1153|1003|118|1035|32|543|48|0|0|2.40|
|7614|7614|1|validation|omitted|41|49|8|4|45|37|490|20|13|15|1.33|
|7614|7614|1|fresh|familiar|170|1137|967|129|1008|41|550|48|0|0|2.32|
|7614|7614|1|fresh|omitted|52|49|-3|8|41|44|483|13|17|18|1.36|
|7612|7612|2|practice|familiar|2288|2302|14|2286|16|2|0|12|51|1|0.55|
|7612|7612|2|practice|omitted|304|571|267|222|349|82|115|64|0|0|1.29|
|7612|7612|2|validation|familiar|1716|1726|10|1714|12|2|0|10|36|2|0.58|
|7612|7612|2|validation|omitted|232|421|189|170|251|62|93|48|0|0|1.58|
|7612|7612|2|fresh|familiar|1693|1728|35|1693|35|0|0|13|35|0|2.25|
|7612|7612|2|fresh|omitted|246|428|182|178|250|68|80|48|0|0|1.34|
|7613|7613|2|practice|familiar|410|2288|1878|409|1879|1|15|64|0|0|3.01|
|7613|7613|2|practice|omitted|55|9|-46|1|8|54|705|4|23|37|0.86|
|7613|7613|2|validation|familiar|177|1703|1526|174|1529|3|22|48|0|0|2.06|
|7613|7613|2|validation|omitted|42|4|-38|0|4|42|530|2|17|29|0.87|
|7613|7613|2|fresh|familiar|170|1717|1547|169|1548|1|10|48|0|0|1.70|
|7613|7613|2|fresh|omitted|47|7|-40|2|5|45|524|2|16|30|0.91|
|7614|7614|2|practice|familiar|310|2298|1988|310|1988|0|6|64|0|0|1.82|
|7614|7614|2|practice|omitted|56|3|-53|0|3|56|709|0|21|43|0.68|
|7614|7614|2|validation|familiar|150|1724|1574|150|1574|0|4|48|0|0|1.40|
|7614|7614|2|validation|omitted|41|7|-34|0|7|41|528|5|17|26|1.05|
|7614|7614|2|fresh|familiar|170|1722|1552|168|1554|2|4|48|0|0|1.51|
|7614|7614|2|fresh|omitted|52|7|-45|1|6|51|518|2|18|28|1.06|
|7613|7612|1|practice|familiar|2214|2288|74|2198|90|16|0|35|22|7|1.69|
|7613|7612|1|practice|omitted|204|4|-200|2|2|202|562|0|0|64|1.23|
|7613|7612|1|validation|familiar|1655|1722|67|1650|72|5|1|30|17|1|1.57|
|7613|7612|1|validation|omitted|133|1|-132|0|1|133|442|0|0|48|1.06|
|7613|7612|1|fresh|familiar|1636|1720|84|1628|92|8|0|35|11|2|1.68|
|7613|7612|1|fresh|omitted|155|5|-150|2|3|153|418|0|0|48|1.08|
|7614|7612|1|practice|familiar|2292|2295|3|2283|12|9|0|12|44|8|0.60|
|7614|7612|1|practice|omitted|67|27|-40|0|27|67|674|6|23|35|1.00|
|7614|7612|1|validation|familiar|1721|1721|0|1714|7|7|0|6|35|7|0.58|
|7614|7612|1|validation|omitted|38|20|-18|2|18|36|520|8|19|21|0.96|
|7614|7612|1|fresh|familiar|1712|1720|8|1704|16|8|0|13|30|5|0.69|
|7614|7612|1|fresh|omitted|39|22|-17|2|20|37|517|10|17|21|1.10|
|7613|7612|2|practice|familiar|2214|2074|-140|1990|84|224|6|6|6|52|1.98|
|7613|7612|2|practice|omitted|204|20|-184|8|12|196|552|0|1|63|1.21|
|7613|7612|2|validation|familiar|1655|1443|-212|1378|65|277|8|1|4|43|3.50|
|7613|7612|2|validation|omitted|133|14|-119|1|13|132|430|0|4|44|1.27|
|7613|7612|2|fresh|familiar|1636|1396|-240|1316|80|320|12|1|2|45|4.67|
|7613|7612|2|fresh|omitted|155|16|-139|7|9|148|412|0|0|48|1.13|
|7614|7612|2|practice|familiar|2292|2072|-220|2060|12|232|0|0|0|64|1.04|
|7614|7612|2|practice|omitted|67|18|-49|0|18|67|683|6|19|39|1.00|
|7614|7612|2|validation|familiar|1721|1548|-173|1541|7|180|0|0|0|48|1.01|
|7614|7612|2|validation|omitted|38|13|-25|1|12|37|526|4|20|24|0.80|
|7614|7612|2|fresh|familiar|1712|1544|-168|1528|16|184|0|0|1|47|1.22|
|7614|7612|2|fresh|omitted|39|16|-23|0|16|39|521|7|20|21|1.01|

## Checking the counts

The [pairing code](../../../../../tools/residual/reader_substeps_order_pairs.py)
binds both sets of responses to the shared parent, the two final
checkpoints and the hashes of their original-answer flags. The
[reducer](../../../../../tools/residual/reader_substeps_order_turnover.py)
uses the three frozen replays and twelve final runs in grid order.
It checks both marginals against each published score and bounds
the dispersion using integer counts. Anyone can audit these constraints
from the aggregates. Recovering the exact overlaps independently
requires the original flags or equivalent model replays.

```sh
python -BS -m tools.residual.reader_substeps_order_turnover check docs/residual/reader-transfer/paired/substeps/order-turnover-49152.json
```

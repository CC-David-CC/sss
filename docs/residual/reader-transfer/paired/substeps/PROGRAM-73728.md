# How much of the practice gain survives a row shuffle?

**At 73,728 updates, seed 7613 lost 1,547 of its 1,857 correct
familiar practice answers when the same rows changed order.**
Only 310 stayed correct. Seeds 7612 and 7614 kept 2,302 of 2,303
and 2,183 of 2,265 respectively. All counts include the stop.

Changing the key alone gave a different impression. On the same
practice tables, 7613 answered both members of 1,508 familiar key
pairs correctly. At least 1,198 of those pairs started with a
correct answer that failed after a row shuffle. This reader could
often respond to a new query on a known layout. The results
identify sensitivity to layout without establishing which internal
mechanism the reader used.

This is a retrospective analysis of the [staged packet histories](EXT-73728.md)
through `87b891f`. It uses the saved outputs of all three readers.
The [six-view benchmark](../../SUBSTEPS.md) and the
[follow-up schedule](../../SUBSTEPS-PERSISTENCE.md) remain fixed.
No additional training, probes or protected data were used.

## Original and reordered answers

Across the four programs on practice tables, 7613 gained 1,160
correct originals between 61,440 and 73,728, but only 30 correct
reordered answers. The corresponding gains for 7614 were 1,871
and 1,903. These totals include BA queries even on practice tables.
BA was absent from every optimizer update.

Both means the original and its reorder were correct at the same
checkpoint. Lost and Gained compare layouts within that checkpoint.
They do not compare training times. For example, 7613 scored 232
on each layout of the fresh panel at 61,440. Only 83 were correct
on both layouts.

|Panel|Seed|Step|N|Original|Reordered|Both|Lost|Gained|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|practice|7612|49152|3072|2592|2590|2514|78|76|
|practice|7612|61440|3072|2146|2137|2116|30|21|
|practice|7612|73728|3072|2303|2303|2302|1|1|
|practice|7613|49152|3072|465|413|276|189|137|
|practice|7613|61440|3072|745|377|226|519|151|
|practice|7613|73728|3072|1905|407|319|1586|88|
|practice|7614|49152|3072|366|322|247|119|75|
|practice|7614|61440|3072|452|366|242|210|124|
|practice|7614|73728|3072|2323|2269|2210|113|59|
|validation|7612|49152|2304|1948|1946|1901|47|45|
|validation|7612|61440|2304|1601|1602|1585|16|17|
|validation|7612|73728|2304|1726|1724|1722|4|2|
|validation|7613|49152|2304|219|219|121|98|98|
|validation|7613|61440|2304|212|201|67|145|134|
|validation|7613|73728|2304|216|194|30|186|164|
|validation|7614|49152|2304|191|219|144|47|75|
|validation|7614|61440|2304|213|231|119|94|112|
|validation|7614|73728|2304|1723|1727|1662|61|65|
|fresh|7612|49152|2304|1939|1951|1887|52|64|
|fresh|7612|61440|2304|1594|1592|1582|12|10|
|fresh|7612|73728|2304|1726|1727|1723|3|4|
|fresh|7613|49152|2304|217|230|126|91|104|
|fresh|7613|61440|2304|232|232|83|149|149|
|fresh|7613|73728|2304|206|224|42|164|182|
|fresh|7614|49152|2304|222|232|166|56|66|
|fresh|7614|61440|2304|205|224|122|83|102|
|fresh|7614|73728|2304|1722|1716|1646|76|70|

### Why the reorder totals are exact

Each of the four programs occurs with all twelve starting keys
per table. The [view census](../BA-VIEWS.md) verifies that five
views each permute the full set of original requests. Subtract
five times the original correct count from the sum of correct
responses across all six views. The remainder is the correct
count on reordered tables. The two family-specific order pair
counts give the number correct on both layouts. This accounting
uses the union of the four programs because operation edits can
cross between familiar and omitted. We cannot split the reordered
total by family using that identity alone.

## Holding the operations fixed

In these tables a group passes **all three** if the original,
a changed key requiring a different answer and a row reorder
requiring the same answer all pass. Key pair and Order pair
include success on the same original. Also located restricts
all three to originals whose first and second top locations
were correct at blocks four and six. Route correctness on the
edits is unknown. Kept three counts groups passing all three at
both this and the preceding listed checkpoint.

The original six-view test also changes the operations and includes
an alternative path. Two thirds of familiar six-view groups contain
at least one omitted BA request. All three isolates a narrower
question. It cannot establish transfer to BA.

### Fresh tables

There are 1,728 familiar and 576 omitted groups. At 73,728,
7614 passed at least 1,569 familiar groups on all three views,
up from at most 14 at 61,440. At least 1,568 also had both
original locations correct. At most 14 of these three-view
successes could have persisted across the two readings.
The increase occurred in the same interval as practice fit.
A sustained delayed rise after fit remains unconfirmed.
No reader passed more than six omitted groups on all three
views at this endpoint.

|Seed|Family|Step|Original|Key pair|Order pair|All three|Also located|Kept three|Six views|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|49152|1693|1668|1682|1657–1668|1657–1668|—|853|
|7612|familiar|61440|1588|1449|1578|1439–1449|1427–1449|1368–1449|428|
|7612|familiar|73728|1725|1722|1723|1720–1722|1719–1722|1431–1449|571|
|7612|omitted|49152|246|105|205|78–105|68–105|—|78|
|7612|omitted|61440|6|0|4|0|0|0|0|
|7612|omitted|73728|1|0|0|0|0|0|0|
|7613|familiar|49152|170|15|100|0–15|0–15|—|0|
|7613|familiar|61440|190|23|65|0–23|0–23|0–15|0|
|7613|familiar|73728|158|14|32|0–14|0–14|0–14|0|
|7613|omitted|49152|47|1|26|0–1|0|—|0|
|7613|omitted|61440|42|5|18|0–5|0–2|0–1|0|
|7613|omitted|73728|48|6|10|0–6|0–4|0–5|0|
|7614|familiar|49152|170|15|126|0–15|0–12|—|0|
|7614|familiar|61440|161|14|91|0–14|0–14|0–14|0|
|7614|familiar|73728|1670|1613|1626|1569–1613|1568–1613|0–14|529|
|7614|omitted|49152|52|2|40|0–2|0|—|0|
|7614|omitted|61440|44|4|31|0–4|0–1|0–2|0|
|7614|omitted|73728|52|3|20|1–3|0–1|0–3|1|

### Replay of the original validation tables

The denominators match the additional fresh tables. These are
separate development panels, each assessed repeatedly.

|Seed|Family|Step|Original|Key pair|Order pair|All three|Also located|Kept three|Six views|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|49152|1716|1704|1709|1697–1704|1696–1704|—|869|
|7612|familiar|61440|1596|1465|1582|1451–1465|1429–1465|1420–1465|427|
|7612|familiar|73728|1726|1724|1722|1720–1722|1720–1722|1443–1465|569|
|7612|omitted|49152|232|87|192|71–87|63–87|—|71|
|7612|omitted|61440|5|0|3|0|0|0|0|
|7612|omitted|73728|0|0|0|0|0|0|0|
|7613|familiar|49152|177|23|94|0–23|0–22|—|0|
|7613|familiar|61440|166|13|51|0–13|0–13|0–13|0|
|7613|familiar|73728|169|16|23|0–16|0–16|0–13|0|
|7613|omitted|49152|42|3|27|0–3|0|—|0|
|7613|omitted|61440|46|2|16|0–2|0–2|0–2|0|
|7613|omitted|73728|47|3|7|0–3|0–3|0–2|0|
|7614|familiar|49152|150|9|117|0–9|0–9|—|0|
|7614|familiar|61440|174|22|96|0–22|0–22|0–9|0|
|7614|familiar|73728|1670|1615|1638|1583–1615|1582–1615|0–22|528|
|7614|omitted|49152|41|2|27|0–2|0|—|0|
|7614|omitted|61440|39|1|23|0–1|0|0–1|0|
|7614|omitted|73728|53|6|24|2–6|0–1|0–1|2|

### Practice tables

There are 2,304 familiar and 768 omitted groups. The original
training requests cover only the familiar programs in their
original layout.

|Seed|Family|Step|Original|Key pair|Order pair|All three|Also located|Kept three|Six views|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|49152|2288|2272|2256|2240–2256|2238–2256|—|1141|
|7612|familiar|61440|2142|1984|2114|1956–1984|1910–1984|1892–1984|596|
|7612|familiar|73728|2303|2302|2302|2301–2302|2301–2302|1953–1984|767|
|7612|omitted|49152|304|115|258|101–115|86–115|—|101|
|7612|omitted|61440|4|0|2|0|0|0|0|
|7612|omitted|73728|0|0|0|0|0|0|0|
|7613|familiar|49152|410|82|249|0–82|0–72|—|0|
|7613|familiar|61440|697|252|207|6–207|0–124|0–82|6|
|7613|familiar|73728|1857|1508|310|51–310|0–310|1–207|51|
|7613|omitted|49152|55|5|27|0–5|0|—|0|
|7613|omitted|61440|48|0|19|0|0|0|0|
|7613|omitted|73728|48|3|9|0–3|0–3|0|0|
|7614|familiar|49152|310|36|208|0–36|0–36|—|0|
|7614|familiar|61440|396|87|208|0–87|0–87|0–36|0|
|7614|familiar|73728|2265|2227|2183|2145–2183|2144–2183|0–87|742|
|7614|omitted|49152|56|2|39|0–2|0|—|0|
|7614|omitted|61440|56|6|34|0–6|0|0–2|0|
|7614|omitted|73728|58|3|27|0–3|0–2|0–3|0|

## Bounds and reproduction

The saved aggregates specify the pair counts but do not preserve
their full joint distribution. Intersect the two success sets
inside the correct originals. The lower bound is the larger of
six-view successes and the sum of pair counts minus correct
originals. The upper bound is the smaller pair count. Apply the
same intersection rule to the originals with both rows located
correctly. The ranges reflect missing intersections. They do not measure sampling uncertainty.

For retention, the two sets of three-view successes must contain
the corresponding six-view sets. Their intersection must include
the known retained six-view successes. Their union must also cover
the known six-view union. Combine those constraints with the panel
size and the two three-view intervals. Display a single count when
the bounds coincide. No independence assumption is required.

[Generator and oracle](../../../../../sss/suites/ascii_school/reader_compose.py) ·
[Panels](../../../../../sss/suites/ascii_school/reader_substeps.py) ·
[Evaluation](../../../../../sss_integration/reader_compose_eval.py) ·
[Analysis](../../../../../tools/residual/reader_substeps_program.py) ·
[Tests](../../../../../sss_tests/test_reader_substep_program.py)

Read the original run settings and aggregate receipts at
[49,152](STAGED.md), [61,440](EXT-61440.md) and [73,728](EXT-73728.md).
The tests enumerate small sets, compare inferred reorder counts
with directly scored responses and regenerate the tables.

```sh
python -BS -m tools.residual.reader_substeps_program 73728
python -BS -m unittest sss_tests.test_reader_substep_program
```

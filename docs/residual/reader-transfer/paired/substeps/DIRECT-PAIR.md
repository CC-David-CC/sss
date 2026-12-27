# Direct two-read practice at 12,288 updates

**None of the six readers passed a strict two-read group
on either development panel.** All six found the first row
on at least 1,697 of 1,728 fresh familiar requests. At most
150 had both locations correct. A correct first location
could coexist with a single constant response.

Both readers start from the same 30,451,712 weights within
seed and receive the same ordered batches of eight examples.
Each has 98,304 training examples including repeats. Only AA,
AB and BB occur in practice. Both readers receive answer and
row supervision. All answers below are free outputs. The
[registered protocol](../../SUBSTEPS.md#internal-composition-and-order-controls)
keeps every arm through 49,152 updates.

## Which reads worked?

Familiar covers 2,304 practice requests and 1,728 originals
on each development panel. Omitted covers 768 BA requests
on the practice tables and 576 on each development panel.
BA on a practice table was never a training request. Replay
uses the original validation tables. Fresh uses 48 different
tables, also measured repeatedly. Exact requires the answer
symbol and stop. Strict requires all six views. Dashes mean
there is no prior composition reading to measure retention.

Row 1, Row 2, Both and Exact there use the fresh originals.
They count correct top locations at blocks four and six,
their intersection and stopped answers correct within that
intersection. Stop measures the second token independently.
Margin is the mean logit difference between the correct
symbol and the highest scoring wrong symbol.

|Seed|Reader|Family|Practice|Replay|Fresh|Replay strict|Fresh strict|Kept|Lost|New|Row 1|Row 2|Both|Exact there|Stop|Margin|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|familiar|192|144|144|0|0|—|—|—|1728|122|122|12|1728|-0.09|
|7612|packet|omitted|64|48|48|0|0|—|—|—|460|47|36|4|576|-0.09|
|7612|sequence|familiar|383|192|219|0|0|—|—|—|1713|142|141|45|1728|-0.58|
|7612|sequence|omitted|53|48|45|0|0|—|—|—|34|2|0|0|576|-0.77|
|7613|packet|familiar|299|182|163|0|0|—|—|—|1726|133|132|9|1728|-0.44|
|7613|packet|omitted|70|41|50|0|0|—|—|—|146|0|0|0|576|-0.84|
|7613|sequence|familiar|218|144|143|0|0|—|—|—|1721|150|150|11|1728|-0.31|
|7613|sequence|omitted|54|47|50|0|0|—|—|—|569|0|0|0|576|-0.38|
|7614|packet|familiar|213|145|151|0|0|—|—|—|1728|138|138|16|1728|-0.15|
|7614|packet|omitted|65|52|46|0|0|—|—|—|540|0|0|0|576|-0.14|
|7614|sequence|familiar|309|188|173|0|0|—|—|—|1697|145|143|30|1728|-0.38|
|7614|sequence|omitted|50|44|49|0|0|—|—|—|0|42|0|0|576|-0.43|

All fresh originals ended with the correct stop. Even the best
practice result on familiar programs was only 383 of 2,304.
There is little evidence of acquisition here, so this reading
cannot establish a failure to generalize after practice fit.
On omitted BA, sequence reader 7613 found 569 first locations
and sequence reader 7614 found none. They answered 50 and 49
originals correctly. Neither located both rows on any request.

## Did outputs track the edits?

Each edit column counts pairs with both responses correct on
the fresh panel. Key and the two operation edits must change
the answer. Reordering and the alternative path keep it fixed.
Flips count changes to either token. Distinct and Mode give
the number of different responses and the frequency of the
most common response across 10,368 familiar or 3,456 BA views.

|Seed|Reader|Family|Key|Flips|Op 1|Flips|Op 2|Flips|Order|Flips|Alt|Flips|Distinct|Mode|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|familiar|0|0|0|0|0|0|144|0|144|0|1|10368|
|7612|packet|omitted|0|0|0|0|0|0|48|0|48|0|1|3456|
|7612|sequence|familiar|32|1545|6|883|12|1018|142|766|21|1588|12|1559|
|7612|sequence|omitted|1|548|0|113|2|202|35|178|7|534|12|661|
|7613|packet|familiar|9|1395|11|1425|14|1406|102|683|24|1502|11|2903|
|7613|packet|omitted|1|358|3|389|2|382|34|153|12|494|11|1227|
|7613|sequence|familiar|8|1057|3|701|4|581|134|111|43|1017|4|6125|
|7613|sequence|omitted|3|419|1|139|0|53|46|49|13|397|4|1603|
|7614|packet|familiar|8|682|12|822|4|933|133|190|73|955|4|7052|
|7614|packet|omitted|0|278|2|184|2|323|42|82|23|317|4|2040|
|7614|sequence|familiar|14|1377|8|773|8|938|113|718|17|1434|11|3694|
|7614|sequence|omitted|2|445|0|63|2|262|34|196|7|488|10|1079|

Packet reader 7612 returned a single response on all 10,368
fresh familiar views despite finding the first row 1,728 times.
It never answered both sides correctly on an edit that required
a change. Its sequence counterpart changed 1,545 responses on
key edits but got only 32 of those pairs right. Even reordering
changed its answer 766 times. Both collapse and excessive
sensitivity can produce a zero strict score.

Control columns count strict fresh groups. Shift reassigns
outputs, ID returns the original key and AB fixes the program.
Reverse swaps the operation order. On AA and BB that swap
preserves the original program but can change an edited one.

|Seed|Reader|Family|Solver|Constant|Blind|Shift|ID|First|Last|AB|Reverse|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|familiar|1728|0|0|0|0|0|0|0|33|
|7612|packet|omitted|576|0|0|0|0|0|0|0|11|
|7612|sequence|familiar|1728|0|0|0|0|0|0|0|33|
|7612|sequence|omitted|576|0|0|0|0|0|0|0|11|
|7613|packet|familiar|1728|0|0|0|0|0|0|0|33|
|7613|packet|omitted|576|0|0|0|0|0|0|0|11|
|7613|sequence|familiar|1728|0|0|0|0|0|0|0|33|
|7613|sequence|omitted|576|0|0|0|0|0|0|0|11|
|7614|packet|familiar|1728|0|0|0|0|0|0|0|33|
|7614|packet|omitted|576|0|0|0|0|0|0|0|11|
|7614|sequence|familiar|1728|0|0|0|0|0|0|0|33|
|7614|sequence|omitted|576|0|0|0|0|0|0|0|11|

## What was visible at each depth?

Each row scores an intermediate readout on the same fresh
requests. Row 1 and Row 2 compare one native top location
at the indicated block with each required row. Trace does
the same for the auxiliary head. Relevant pools three
meaning-changing pairs per original. Nuisance pools two
answer-preserving pairs. Each count requires paired correctness.
Attention and auxiliary agreement alone cannot establish that
the model used the information to answer.

|Seed|Reader|Family|Block|Row 1|Row 2|Trace 1|Trace 2|Exact|Strict|Relevant|Nuisance|Margin|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|familiar|2|24|96|1722|92|136|0|0|255|-0.40|
|7612|packet|familiar|4|1728|91|1704|90|144|0|0|288|-0.36|
|7612|packet|familiar|6|155|122|672|118|144|0|0|288|-0.09|
|7612|packet|familiar|8|20|0|674|118|144|0|0|288|-0.09|
|7612|packet|omitted|2|0|28|536|0|48|0|0|94|-0.36|
|7612|packet|omitted|4|460|5|560|0|48|0|0|96|-0.34|
|7612|packet|omitted|6|0|47|3|32|48|0|0|96|-0.10|
|7612|packet|omitted|8|176|27|2|35|48|0|0|96|-0.09|
|7612|sequence|familiar|2|335|71|1713|92|170|0|33|135|-0.95|
|7612|sequence|familiar|4|1713|91|1714|91|172|0|32|125|-0.95|
|7612|sequence|familiar|6|355|142|219|142|201|0|42|142|-0.63|
|7612|sequence|familiar|8|423|35|190|140|219|0|50|163|-0.58|
|7612|sequence|omitted|2|58|26|56|36|47|0|2|41|-1.28|
|7612|sequence|omitted|4|34|36|24|40|52|0|6|45|-1.30|
|7612|sequence|omitted|6|142|2|89|0|44|0|4|39|-0.85|
|7612|sequence|omitted|8|13|30|74|0|45|0|3|42|-0.77|
|7613|packet|familiar|2|701|51|1727|91|154|0|16|242|-0.33|
|7613|packet|familiar|4|1726|91|1727|91|152|0|22|143|-0.41|
|7613|packet|familiar|6|372|133|351|138|164|0|34|128|-0.44|
|7613|packet|familiar|8|311|154|357|137|163|0|34|126|-0.44|
|7613|packet|omitted|2|316|0|534|2|46|0|5|82|-0.35|
|7613|packet|omitted|4|146|36|531|2|43|0|4|46|-0.65|
|7613|packet|omitted|6|7|0|7|3|50|0|6|46|-0.84|
|7613|packet|omitted|8|8|0|7|5|50|0|6|46|-0.84|
|7613|sequence|familiar|2|100|56|1724|92|147|0|20|175|-0.39|
|7613|sequence|familiar|4|1721|92|1724|92|144|0|18|170|-0.39|
|7613|sequence|familiar|6|84|150|22|156|152|0|24|202|-0.29|
|7613|sequence|familiar|8|262|45|17|161|143|0|15|177|-0.31|
|7613|sequence|omitted|2|35|25|568|1|56|0|6|77|-0.42|
|7613|sequence|omitted|4|569|1|567|1|57|0|4|76|-0.42|
|7613|sequence|omitted|6|32|0|11|0|54|0|6|70|-0.33|
|7613|sequence|omitted|8|8|38|6|0|50|0|4|59|-0.38|
|7614|packet|familiar|2|1119|133|1728|91|134|0|19|197|-0.18|
|7614|packet|familiar|4|1728|91|1728|91|141|0|27|163|-0.18|
|7614|packet|familiar|6|491|138|440|132|147|0|24|193|-0.15|
|7614|packet|familiar|8|86|0|440|132|151|0|24|206|-0.15|
|7614|packet|omitted|2|568|0|448|5|48|0|1|74|-0.16|
|7614|packet|omitted|4|540|2|499|3|54|0|10|65|-0.17|
|7614|packet|omitted|6|189|0|184|1|46|0|3|63|-0.15|
|7614|packet|omitted|8|0|49|184|1|46|0|4|65|-0.14|
|7614|sequence|familiar|2|221|81|1704|92|147|0|16|207|-0.26|
|7614|sequence|familiar|4|1697|93|1703|92|147|0|12|132|-0.42|
|7614|sequence|familiar|6|719|145|832|147|165|0|25|124|-0.39|
|7614|sequence|familiar|8|322|76|851|144|173|0|30|130|-0.38|
|7614|sequence|omitted|2|67|27|6|37|55|0|5|74|-0.23|
|7614|sequence|omitted|4|0|38|3|37|46|0|3|45|-0.46|
|7614|sequence|omitted|6|0|42|2|42|47|0|4|41|-0.44|
|7614|sequence|omitted|8|15|39|2|42|49|0|4|41|-0.43|

## Was prior single-read practice useful for the sequence reader?

Subtract direct from staged for the sequence reader. First
hold total updates at 12,288, when staged has trained on
single reads alone. Then compare after 12,288 composition
updates. In the second table staged has had 24,576 extra
updates on single reads and field selection. The [packet
comparison](DIRECT-FIRST.md) uses the same definitions.
The two contrasts answer different questions.

|Seed|Panel|Family|Exact difference|Strict difference|Kept difference|
|---:|---:|---:|---:|---:|---:|
|7612|validation|familiar|-35|0|—|
|7612|validation|omitted|5|0|—|
|7612|fresh|familiar|-90|0|—|
|7612|fresh|omitted|8|0|—|
|7613|validation|familiar|0|0|—|
|7613|validation|omitted|2|0|—|
|7613|fresh|familiar|-2|0|—|
|7613|fresh|omitted|6|0|—|
|7614|validation|familiar|-21|0|—|
|7614|validation|omitted|13|0|—|
|7614|fresh|familiar|-48|0|—|
|7614|fresh|omitted|1|0|—|

|Seed|Panel|Family|Exact difference|Strict difference|Kept difference|
|---:|---:|---:|---:|---:|---:|
|7612|validation|familiar|1380|373|—|
|7612|validation|omitted|-24|0|—|
|7612|fresh|familiar|1354|378|—|
|7612|fresh|omitted|-13|0|—|
|7613|validation|familiar|18|0|—|
|7613|validation|omitted|-9|0|—|
|7613|fresh|familiar|23|0|—|
|7613|fresh|omitted|-3|0|—|
|7614|validation|familiar|1259|245|—|
|7614|validation|omitted|-35|0|—|
|7614|fresh|familiar|1249|217|—|
|7614|fresh|omitted|-37|0|—|

At equal total updates the staged sequence readers answered
90, 2 and 48 fewer fresh familiar requests correctly. After
equal composition practice, the differences were +1,354, +23
and +1,249, with 378, 0 and 217 additional strict groups.
On omitted BA, exact differences were −13, −3 and −37 with
no strict gain. The larger gains for two seeds apply to
familiar operation orders after extra practice. They do not
show a matched-cost advantage or reliable transfer to BA.

## Cost and reproduction

Train covers updates and input transfer. Run includes setup,
evaluation, restart checks and checkpoint serialization.
Relay measures checkpoint transport and verification and
can overlap the save. All columns after Positions are seconds.

|Seed|Reader|Positions|Train s|Run s|Relay s|
|---:|---:|---:|---:|---:|---:|
|7612|packet|9830400|239.50|392.40|16.63|
|7612|sequence|9830400|166.62|313.12|16.63|
|7613|packet|9830400|259.18|531.18|17.12|
|7613|sequence|9830400|166.51|312.40|14.73|
|7614|packet|9830400|260.19|547.74|32.26|
|7614|sequence|9830400|165.31|311.66|16.13|

The sequence readers ran serially. Packet 7612 ran alone,
while packet 7613 and 7614 [ran together](DIRECT-TIMING.md).
For the single-stream 7612 comparison, training took 166.62
seconds for sequence and 239.50 for packet. Report the other
readers individually because their execution schedules differ.
No strict groups were available for a retention comparison.

Use the [generator](../../../../../sss/suites/ascii_school/reader_substeps.py),
[oracle](../../../../../sss/suites/ascii_school/reader_compose.py)
and [runner](../../../../../sss_integration/reader_substeps_compare.py)
at `9b093bd`. Set schedule to direct, end to 12288 and
architecture to packet or sequence for each of 7612–7614.
Keep separate output sinks and verify archive readback.
The [paired audit](../../../../../tools/residual/reader_substeps_control_pairs.py)
checks order, starting weights and all six histories.
[Packet receipts](DIRECT-TIMING.md) and sequence receipts
[7612](compare-7612-sequence-direct-12288.json), [7613](compare-7613-sequence-direct-12288.json), [7614](compare-7614-sequence-direct-12288.json)
are aggregate data. No blind examples were accessed.

```sh
python -BS -m tools.residual.reader_substeps_control_pairs direct 12288
python -BS -m tools.residual.reader_substeps_curricula sequence direct 12288
python -BS -m tools.residual.reader_substeps_curricula sequence direct 36864 --match composition
python -BS -m unittest sss_tests.test_reader_substep_control_pairs
```

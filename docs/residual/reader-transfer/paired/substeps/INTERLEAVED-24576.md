# What changed when both readers practiced all three tasks together?

**Only packet 7612 answered every edit for any familiar
two-read request. It passed 54 of 1,728 fresh groups. All six
readers scored zero on the 576 omitted BA groups.** The reversed
operation control passed 33 and 11 respectively. Even the
54 familiar successes are new since the last boundary.
One seed at one reading cannot establish a lasting advantage.

Within each seed, both 30,451,712-parameter readers started
from the same weights. Both used 24,576 updates of eight
requests with identical order and minibatch partners, repeating
one value batch, one field batch and two composition batches.
Each reader processed 19,660,800 positions. Compare against
the [first reading](INTERLEAVED-PAIR.md). The
[schedule comparison](../../SUBSTEPS.md) continues to 49,152.

## When did one read work?

![Single-read location, stopped answers and strict groups](interleaved-24576.svg)

At 24,576 updates, five readers found at least 1,146 of
1,152 requested rows. Strict successes among those five
ranged from zero to 1,060. Packet 7612 kept 873 of its
949 successes from 21,504 and gained 187. Packet 7614
kept just 33 of 52 and gained 547. Sequence 7613 gained
360 from zero as practice answers rose from 148 to 1,178
of 1,536. That last jump coincided with learning the practice
set. We need further readings to test whether it persists.

Seed 7613 reverses the ranking for single reads. Its packet
reader found 1,151 rows yet answered only 98 originals.
Sequence 7614 found 90 rows and answered 96 originals.
Counts of correct locations alone would hide the first failure.

See [packet](EQUAL-C-PACKET.md) and [sequence](EQUAL-C-SEQUENCE.md)
for the same checkpoints with field selection, two supplied
calls and controls at equal composition practice. The plot
tracks single reads. Two-operation requests are measured
separately every 12,288 total updates.

## Native two-read requests

Practice, Replay and Fresh count stopped original answers.
Practice uses 2,304 familiar originals and 768 omitted BA
originals. BA is excluded from all updates. Replay and Fresh
each have 1,728 familiar and 576 omitted groups. Replay uses
original validation tables. Fresh uses 48 additional development
tables first introduced for this study. Strict requires every
[view](../BA-VIEWS.md) correct. Kept, lost and new compare
fresh strict groups to the preceding boundary. Both and Exact
there use top locations at blocks four and six. Margin gives
the true symbol logit minus its strongest rival.

|Seed|Reader|Family|Practice|Replay|Fresh|Replay strict|Fresh strict|Kept|Lost|New|Row 1|Row 2|Both|Exact there|Stop|Margin|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|familiar|1389|964|975|48|54|0|0|54|1726|1292|1292|939|1728|0.31|
|7612|packet|omitted|59|38|40|0|0|0|0|0|418|0|0|0|576|-5.04|
|7612|sequence|familiar|200|145|129|0|0|0|0|0|1723|130|130|27|1728|-0.32|
|7612|sequence|omitted|79|44|55|0|0|0|0|0|573|1|1|0|576|-2.61|
|7613|packet|familiar|190|141|143|0|0|0|0|0|1727|146|146|14|1728|-0.10|
|7613|packet|omitted|66|49|50|0|0|0|0|0|270|49|24|1|576|-0.10|
|7613|sequence|familiar|207|154|138|0|0|0|0|0|1714|474|474|44|1727|-0.33|
|7613|sequence|omitted|71|56|54|0|0|0|0|0|121|9|0|0|576|-0.39|
|7614|packet|familiar|405|259|226|0|0|0|0|0|1728|1164|1164|172|1728|-0.50|
|7614|packet|omitted|55|57|54|0|0|0|0|0|576|43|43|4|576|-3.89|
|7614|sequence|familiar|192|144|144|0|0|0|0|0|142|128|11|0|1728|-0.24|
|7614|sequence|omitted|64|48|48|0|0|0|0|0|32|0|0|0|576|-0.24|

## Which changes mattered?

On omitted BA, packet 7612 changed its response to 477
of 576 key edits. Only one pair had both answers right.
Sequence 7614 kept every response unchanged on reordering,
but only 48 pairs were correct. It produced a single response
across all 3,456 views. These are different ways to fail the
same test.

The first three edits change the target. Order and alternative
paths preserve it. Count pairs with two correct stopped answers
and report all response flips separately. Distinct and Mode
measure response diversity and dominant count across views.
The second table gives strict successes for the solver and
negative controls. AB fixes the operations and Reverse exchanges
them. A matched shortcut blocks a claim of transfer.

|Seed|Reader|Family|Key|Flips|Op 1|Flips|Op 2|Flips|Order|Flips|Alt|Flips|Distinct|Mode|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|familiar|538|1633|423|1603|417|1524|835|526|525|1057|12|1195|
|7612|packet|omitted|1|477|21|525|17|468|24|299|19|541|13|466|
|7612|sequence|familiar|4|789|4|899|2|828|105|444|87|605|8|6893|
|7612|sequence|omitted|5|403|2|441|2|328|42|145|27|269|8|1850|
|7613|packet|familiar|1|101|0|112|5|905|83|684|131|142|3|6123|
|7613|packet|omitted|0|26|0|20|3|285|24|284|47|22|3|2169|
|7613|sequence|familiar|6|887|5|815|1|446|123|230|102|499|11|6817|
|7613|sequence|omitted|4|341|1|201|1|296|43|170|26|291|11|2245|
|7614|packet|familiar|26|1361|18|1413|24|1314|170|482|131|827|13|2942|
|7614|packet|omitted|5|504|10|505|6|506|30|223|17|477|13|854|
|7614|sequence|familiar|0|0|0|0|0|0|144|0|144|0|1|10368|
|7614|sequence|omitted|0|0|0|0|0|0|48|0|48|0|1|3456|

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

## Through the eight blocks

Packet 7614 found both familiar rows at the designated
blocks on 1,164 originals. It answered 172 of those correctly.
On BA it still found all 576 first rows, then just 43 second
rows. Packet 7612 found zero second rows on BA even though
it answered 40 originals. A top location is an observation
about attention. These readings do not establish which row
caused an answer.

At each measured block, Row gives native and Trace gives
auxiliary top locations. Relevant adds the three target-changing
pair counts. Nuisance adds the two target-preserving counts.
These are repeated measurements of the same questions.

|Seed|Reader|Family|Block|Row 1|Row 2|Trace 1|Trace 2|Exact|Strict|Relevant|Nuisance|Margin|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|familiar|2|1728|91|1698|92|148|0|16|254|-1.30|
|7612|packet|familiar|4|1726|91|1718|91|130|0|25|214|-2.88|
|7612|packet|familiar|6|122|1292|346|139|780|15|844|1072|-0.31|
|7612|packet|familiar|8|50|87|355|147|975|54|1378|1360|0.31|
|7612|packet|omitted|2|556|4|511|0|46|0|9|66|-1.27|
|7612|packet|omitted|4|418|5|505|0|46|0|14|50|-2.55|
|7612|packet|omitted|6|36|0|129|0|44|0|35|47|-4.12|
|7612|packet|omitted|8|16|16|119|0|40|0|39|43|-5.04|
|7612|sequence|familiar|2|85|96|1722|91|144|0|0|288|-0.39|
|7612|sequence|familiar|4|1723|91|1726|91|126|0|12|161|-0.62|
|7612|sequence|familiar|6|449|130|982|138|144|0|8|225|-0.34|
|7612|sequence|familiar|8|448|75|986|141|129|0|10|192|-0.32|
|7612|sequence|omitted|2|24|23|572|0|48|0|0|96|-0.38|
|7612|sequence|omitted|4|573|0|574|0|47|0|7|76|-1.54|
|7612|sequence|omitted|6|387|1|572|0|51|0|8|79|-1.86|
|7612|sequence|omitted|8|295|12|573|0|55|0|9|69|-2.61|
|7613|packet|familiar|2|42|20|1728|91|92|0|0|147|-0.22|
|7613|packet|familiar|4|1727|91|1728|91|113|0|0|205|-0.20|
|7613|packet|familiar|6|534|146|692|136|145|0|1|287|-0.13|
|7613|packet|familiar|8|51|44|696|132|143|0|6|214|-0.10|
|7613|packet|omitted|2|15|19|452|9|27|0|0|37|-0.20|
|7613|packet|omitted|4|270|18|411|15|29|0|0|46|-0.20|
|7613|packet|omitted|6|0|49|202|2|48|0|0|96|-0.13|
|7613|packet|omitted|8|0|38|196|5|50|0|3|71|-0.10|
|7613|sequence|familiar|2|288|42|1717|89|135|0|8|171|-0.63|
|7613|sequence|familiar|4|1714|92|1718|89|106|0|11|121|-1.46|
|7613|sequence|familiar|6|84|474|280|175|157|0|21|217|-0.58|
|7613|sequence|familiar|8|424|119|295|188|138|0|12|225|-0.33|
|7613|sequence|omitted|2|5|52|152|31|44|0|4|60|-0.65|
|7613|sequence|omitted|4|121|29|128|32|38|0|6|25|-1.64|
|7613|sequence|omitted|6|60|9|127|10|47|0|6|48|-0.68|
|7613|sequence|omitted|8|137|13|131|8|54|0|6|69|-0.39|
|7614|packet|familiar|2|72|16|1726|91|146|0|2|258|-1.40|
|7614|packet|familiar|4|1728|91|1726|91|151|0|35|246|-3.12|
|7614|packet|familiar|6|103|1164|604|138|146|0|37|204|-0.99|
|7614|packet|familiar|8|3|57|576|140|226|0|68|301|-0.50|
|7614|packet|omitted|2|0|45|520|7|48|0|0|87|-1.54|
|7614|packet|omitted|4|576|0|511|7|58|0|9|91|-3.22|
|7614|packet|omitted|6|49|43|367|13|50|0|19|37|-2.80|
|7614|packet|omitted|8|5|43|364|11|54|0|21|47|-3.89|
|7614|sequence|familiar|2|46|94|145|86|144|0|0|288|-0.25|
|7614|sequence|familiar|4|142|92|154|91|144|0|0|288|-0.24|
|7614|sequence|familiar|6|80|128|103|144|144|0|0|288|-0.24|
|7614|sequence|familiar|8|116|69|103|139|144|0|0|288|-0.24|
|7614|sequence|omitted|2|16|30|48|2|48|0|0|96|-0.24|
|7614|sequence|omitted|4|32|9|48|0|48|0|0|96|-0.23|
|7614|sequence|omitted|6|40|0|48|0|48|0|0|96|-0.23|
|7614|sequence|omitted|8|24|26|40|0|48|0|0|96|-0.24|

## Cost and reproduction

The sequence readers used 335–336 seconds of training
per seed, rounded to the nearest second, against 472–476
for packet readers. No reader earned any retained strict BA
success per second. Training time alone cannot distinguish
their ability to transfer.

Train gives cumulative training seconds. Run includes training,
probes, split checks and saving. Relay times overlap with
saving. Keep them separate.

|Seed|Reader|Positions|Train s|Run s|Relay s|
|---:|---:|---:|---:|---:|---:|
|7612|packet|19660800|475.82|763.21|31.35|
|7612|sequence|19660800|336.32|606.94|25.25|
|7613|packet|19660800|473.57|765.03|38.06|
|7613|sequence|19660800|334.62|605.78|27.46|
|7614|packet|19660800|472.49|759.99|32.96|
|7614|sequence|19660800|336.35|613.30|32.66|

Follow the [original procedure](../../SUBSTEPS.md) at `9b093bd`.
The two linked schedule reports give per-seed aggregate files
and checks. All six continuation boundaries, restart checks
and archive readbacks passed. No protected evaluation.
The [paired reducer](../../../../../tools/residual/reader_substeps_control_pairs.py)
and [chart](../../../../../tools/residual/reader_substeps_interleaved_chart.py)
read only public aggregates.

```sh
python -BS -m tools.residual.reader_substeps_control_pairs interleaved 24576
python -BS -m tools.residual.reader_substeps_interleaved_chart 24576
python -BS -m unittest sss_tests.test_reader_substep_interleaved_chart
```

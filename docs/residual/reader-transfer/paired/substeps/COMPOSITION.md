# After 12,288 updates of two-read practice

**Only 7612 learned the familiar two-read programs reliably on
fresh tables.** It answered 1,727 of 1,728 originals correctly,
including stop, but only 23 of 576 in the omitted order BA.
Seeds 7613 and 7614 still struggled on familiar practice examples.
**All three lost every previously strict fresh one-read group**
by the first probe after the switch.

This is the first composition checkpoint of the [staged packet schedule](../../SUBSTEPS.md).
Each 30,451,712-parameter reader continued from [one read](README.md)
and [field practice](FIELDS.md) with its own AdamW state, RNG and
practice order. Each saw 12,288 more batches of eight AA, AB or BB
requests with the Both objective. BA stayed out of training.
All prompts ran without hints at evaluation. The two validation
panels are development data. Fresh denotes the 48 additional
tables introduced at the start of this study and rescored throughout.

## What the readers retained

The losses appeared even when row selection held up. By 36,864
all three readers located over 97% of fresh originals at block
four and generated every stop. Only 91, 92 and 92 symbols were
correct. Seed 7614 produced one constant response at 27,648.
Diversity later increased without recovering strict success.
For 7612, the top row remained correct on only 71 originals at
block eight. Even 7613, with 1,042 correct block-eight rows,
gave just 92 exact answers. Location alone cannot explain the loss.

Each row below follows 3,072 composition updates. Loss is mean
training cross-entropy for the answer and stop over that interval.
All other counts use the 1,152 fresh one-read requests. Row is the
correct top record at block four. Exact requires the symbol and
stop. Strict requires all five views. Lost counts previously strict
groups that failed at this reading. Distinct counts response pairs
and Mode counts uses of the most frequent pair across 5,760 views.

|Seed|Updates|C answer loss|Row|Symbol|Stop|Exact|Strict|Lost|Distinct|Mode|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|27,648|1.304|1152|103|1152|103|0|1081|5|4771|
|7612|30,720|1.089|1075|64|1152|64|0|0|12|705|
|7612|33,792|0.389|1152|99|1151|99|0|0|13|554|
|7612|36,864|0.089|1151|91|1152|91|0|0|13|543|
|7613|27,648|1.318|1152|88|1152|88|0|1140|4|3061|
|7613|30,720|1.251|1149|94|1152|94|0|0|4|3260|
|7613|33,792|1.243|1146|84|1152|84|0|0|10|1971|
|7613|36,864|1.234|1120|92|1152|92|0|0|8|2085|
|7614|27,648|1.333|571|96|1152|96|0|1142|1|5760|
|7614|30,720|1.261|1151|105|1152|105|0|0|5|2383|
|7614|33,792|1.254|1148|95|1152|95|0|0|5|3718|
|7614|36,864|1.250|1149|92|1152|92|0|0|7|2913|

At 36,864, compare the highest-weight row with the auxiliary trace
head at each depth. Key and Operation count individual components of
the selected row. Exact uses that depth's free answer and stop.
Margin is the mean true-symbol logit minus the strongest alternative.
Order flips count changes of the first symbol on reordering.
Only the final depth supplies the scored answer.

|Seed|Block|Key|Operation|Row|Trace|Exact|Margin|Order flips|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|2|96|1108|95|1152|94|-1.297|324|
|7612|4|1152|1151|1151|1147|96|-2.711|106|
|7612|6|92|1143|92|312|99|-6.256|99|
|7612|8|71|1024|71|333|91|-11.592|74|
|7613|2|77|399|20|1127|96|-0.395|0|
|7613|4|1148|1124|1120|1128|107|-0.262|395|
|7613|6|121|925|105|187|87|-0.385|363|
|7613|8|1135|1059|1042|300|92|-0.644|385|
|7614|2|0|928|0|1143|96|-0.315|0|
|7614|4|1149|1152|1149|1148|90|-0.299|289|
|7614|6|425|1120|425|719|90|-0.316|428|
|7614|8|394|641|346|830|92|-0.323|424|

## Field choice and external reuse

The first three scores count exact original answers on 1,536
practice requests or 1,152 per validation panel. The last three count
strict groups lost since 24,576. Conflict compares destination and
next key where the two differ. V path and Key path require two
successful stopped calls across all views of the omitted program.

|Seed|Panel|Value|Destination|Next key|Conflict lost|V path lost|Key path lost|
|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|practice|146|0|0|215|719|714|
|7612|validation|105|0|0|136|536|529|
|7612|fresh|91|0|0|121|506|490|
|7613|practice|119|0|0|1391|764|762|
|7613|validation|81|0|0|1011|566|564|
|7613|fresh|92|0|0|1055|566|568|
|7614|practice|138|0|0|1273|765|764|
|7614|validation|93|0|0|919|572|571|
|7614|fresh|92|0|0|945|565|556|

On fresh tables, prompt 26 converts the emitted value to a key
externally. Prompt 30 asks for a key directly. Valid counts stopped
in-range keys, each incurring a second logical call on the original
request. First and Final count correct stopped responses separately.
Both needs the correct intermediate and answer. Lost here counts a
failed second call after a correct first. Strict requires both calls
across six views. Shift and Original key count final answers with
a displaced or unchanged key. The join uses recorded responses,
so it does not measure live two-call latency.

|Seed|Programs|Prompt|Valid|First|Final|Both|Lost|Strict|Shift|Original key|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|26|1728|140|235|85|55|0|129|1080|
|7612|familiar|30|0|0|0|0|0|0|0|1080|
|7612|omitted|26|576|42|43|2|40|0|51|0|
|7612|omitted|30|0|0|0|0|0|0|0|0|
|7613|familiar|26|1728|142|166|26|116|0|145|170|
|7613|familiar|30|0|0|0|0|0|0|0|170|
|7613|omitted|26|576|42|52|3|39|0|52|52|
|7613|omitted|30|0|0|0|0|0|0|0|52|
|7614|familiar|26|1728|136|155|17|119|0|133|159|
|7614|familiar|30|0|0|0|0|0|0|0|159|
|7614|omitted|26|576|48|40|5|43|0|51|44|
|7614|omitted|30|0|0|0|0|0|0|0|44|

## Internal composition

Seed 7612 got both answers right on 1,726 familiar key contrasts
and 1,722 reorderings. Its BA responses changed on 574 of 576
key edits, but only **one pair** had both answers correct. The
first row was right on all 576 BA originals. The second was right
on only 22. Even among those 22, six answers failed. Seed 7614
already missed every BA first row. These readers do not all fail
at the same stage.

Exact includes stop on the original request. Strict includes
all six views. Kept, Lost and New track strict groups since
24,576. Two thirds of [familiar groups](../BA-VIEWS.md) include
BA edits. Use original answers and the within-program key and
order pairs to assess familiar acquisition separately.

|Seed|Programs|Panel|N|Exact|Strict|Kept|Lost|New|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|practice|2304|2302|786|0|0|786|
|7612|familiar|validation|1728|1725|589|0|0|589|
|7612|familiar|fresh|1728|1727|594|0|0|594|
|7612|omitted|practice|768|23|0|0|0|0|
|7612|omitted|validation|576|18|1|0|0|1|
|7612|omitted|fresh|576|23|1|0|0|1|
|7613|familiar|practice|2304|285|0|0|0|0|
|7613|familiar|validation|1728|152|0|0|0|0|
|7613|familiar|fresh|1728|164|0|0|0|0|
|7613|omitted|practice|768|68|0|0|0|0|
|7613|omitted|validation|576|48|0|0|0|0|
|7613|omitted|fresh|576|48|0|0|0|0|
|7614|familiar|practice|2304|222|0|0|1|0|
|7614|familiar|validation|1728|148|0|0|0|0|
|7614|familiar|fresh|1728|144|0|0|0|0|
|7614|omitted|practice|768|63|0|0|0|0|
|7614|omitted|validation|576|42|0|0|0|0|
|7614|omitted|fresh|576|44|0|0|0|0|

Fresh originals below use block four for the first row and six
for the second, with trace-head choices at those same blocks.
Exact on both counts correct stopped answers among originals
where both native rows were right. The intermediate symbol in
an internal computation is unobserved. A row hit alone cannot
identify which information the reader used.

|Seed|Programs|Row 1|Row 2|Both|Exact on both|Trace 1|Trace 2|Stop|Margin|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|1728|1727|1727|1727|1728|199|1728|10.514|
|7612|omitted|576|22|22|16|571|2|576|-12.182|
|7613|familiar|1728|109|109|12|1728|133|1728|-0.583|
|7613|omitted|480|0|0|0|574|0|576|-0.585|
|7614|familiar|1726|143|143|13|1728|143|1728|-0.323|
|7614|omitted|0|0|0|0|57|0|576|-0.272|

Each edit column counts pairs with both answers correct. Flips
count any change to the response, including stop. Changing a key
or either operation must change the answer. Reordering rows and
taking a different path to the same endpoint must preserve it.

|Seed|Programs|Key|Flips|Op 1|Flips|Op 2|Flips|Order|Flips|Alt|Flips|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|1726|1727|1173|1687|1173|1202|1722|6|1173|555|
|7612|omitted|1|574|23|535|23|50|16|42|23|553|
|7613|familiar|16|1237|8|1113|5|1192|127|428|44|1209|
|7613|omitted|3|500|4|379|1|338|33|184|14|453|
|7614|familiar|5|904|4|860|6|776|90|669|45|1004|
|7614|omitted|4|247|0|246|4|300|26|214|17|306|

The controls below count correct originals except for the last
column. Masked removes all input and Shifted displaces the table
responses. Identity returns the input key. First and Last apply
only one operation. AB applies a fixed program. Reverse applies
the two operations backwards. The solver must pass every view.

|Seed|Programs|Solver|Constant|Masked|Shifted|Identity|First|Last|AB|Reverse|Reverse strict|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|1728|144|144|162|238|129|144|576|1220|33|
|7612|omitted|576|48|48|51|43|53|38|68|68|11|
|7613|familiar|1728|144|0|175|238|129|144|576|1220|33|
|7613|omitted|576|48|0|51|43|53|38|68|68|11|
|7614|familiar|1728|144|0|154|238|129|144|576|1220|33|
|7614|omitted|576|48|0|45|43|53|38|68|68|11|

Reversing the program solved 11 strict fresh BA groups by itself.
No reader beat that control. All three failed the registered
retained gate. The 7612 familiar result shows transfer to new
tables for practiced programs at this checkpoint. Its onset is
unknown because native composition was scored only at boundaries.
There is no evidence here for sustained delayed transfer to BA.
The 49,152 boundary, sequence readers and equal-budget direct and
interleaved comparisons remain separate. These measurements cannot
attribute gains or forgetting to the order of practice.

## Cost and reproduction

Seconds for this block only. Replay repeats the full assessment
of the incoming checkpoint. Split includes a reference restart
and rollback. Elapsed includes setup through checkpoint writing.
Archive records the separate sink measurement and can overlap
writing. Do not add the two clocks.

|Seed|Setup|Restore|Replay|Split|Training|Probes|Save|Elapsed|Archive|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|2.147|3.829|50.151|7.914|232.658|61.645|10.187|368.616|15.226|
|7613|2.154|3.877|49.842|8.022|231.550|61.521|10.033|367.115|16.425|
|7614|2.167|3.840|50.115|8.260|230.850|61.615|5.505|362.438|10.419|

Use revision `9b093bd` with the [registered commands](../../SUBSTEPS.md#internal-composition-and-order-controls),
the [generator](../../../../../sss/suites/ascii_school/reader_substeps.py),
[oracle](../../../../../sss/suites/ascii_school/reader_compose.py)
and [scorer](../../../../../sss_integration/reader_substeps_eval.py).
Each block processed 9,830,400 input positions. The split check
replayed step 24,578 against the uninterrupted reference before
measured updates. The archive receipts and model identities are
in the aggregates for [7612](compare-7612-packet-staged-36864.json),
[7613](compare-7613-packet-staged-36864.json) and
[7614](compare-7614-packet-staged-36864.json).

The [reducer](../../../../../tools/residual/reader_substeps_compare.py)
checks the reading digests and replaces private membership vectors
with counts and intersections. Public checks bind those counts to
the preceding reports and check their arithmetic. Recomputing the
intersections themselves requires the private readings.

```sh
python -BS -m tools.residual.reader_substeps_composition
python -BS -m unittest sss_tests.test_reader_substep_compare_report
python -B -m unittest sss_integration.test_reader_substeps_compare
```

# Field practice at 24,576 updates

All three readers learned to emit the next key on fresh tables.
Only **one of three** cleared 90% strict accuracy on both panels
when choosing between a destination ID and a next key. Across
edits they got **121, 1,055 and 945 of 1,072** fresh conflicts
right. None solved a single native BA group across all six views.
These are endpoint observations. A second successful boundary
is required to show retained field selection.

[CC-David-CC's longer substep study](../../SUBSTEPS.md) uses
three 30,451,712-parameter packet readers. Each continued from the
[12,288 single-read checkpoint](README.md) for 12,288 updates
with all AdamW moments intact. A prompt asks for the row's value
(26), its destination ID (29) or the value converted to a new
key (30). The last two outputs share an alphabet. Each occurs
equally often per full permutation. The field switch adds
9,830,400 input positions per seed. These readers have **still
never trained on two-operation prompts**. Ordinary sequence,
direct and interleaved comparisons are separate.

## Can the reader choose between two plausible answers?

On each original table and request, hold the query, operation
and records fixed. Switch only the prompt from 29 to 30.
Conflicts require different symbols. Flips counts changes in
the first symbol. Both requires the correct symbol and stop for
both prompts. Strict requires both responses on **every view**,
including edits that may themselves tie. Agree counts conflicts
where the free value, converted to a key, matches the stopped
key response, even if both are wrong. Ties require identical
answers and have their own denominator.

|Seed|Panel|Conflicts|Flips|Both|Strict|Agree|Ties|Tie both|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|practice|1424|1381|866|215|1411|112|61|
|7612|validation|1054|1009|588|136|1037|98|39|
|7612|fresh|1072|1029|546|121|1050|80|29|
|7613|practice|1424|1423|1416|1391|1423|112|112|
|7613|validation|1054|1041|1036|1011|1052|98|98|
|7613|fresh|1072|1072|1069|1055|1070|80|80|
|7614|practice|1424|1419|1391|1273|1422|112|112|
|7614|validation|1054|1052|1024|919|1053|98|95|
|7614|fresh|1072|1070|1041|945|1065|80|79|

At 12,288 none switched symbols on the fresh conflicts and none
got both answers right. At 24,576 seed 7612 changed symbols on
1,029 conflicts but answered both prompts correctly on only 546.
Its practice strict count was also low at 215/1,424. Weak
acquisition remains a plausible explanation. For 7613 the two
strict scores were 1,011/1,054 and 1,055/1,072. For 7614 they
were 919/1,054 and 945/1,072. With only three seeds and repeated
tables, this spread matters more than a pooled percentage.
The registered 90% **retention** gate fails for every seed
because the previous boundary had zero strict conflicts.

## Where the answer is lost

Fit counts stopped answers out of 1,536 practice originals. The
remaining columns use the same 1,152 originals on 48 fresh
development tables as the V checkpoint. Row is correct top
attention at block four. Symbol and Stop are separate,
including stops generated after the reader's own wrong symbols.
Exact requires both. Strict also requires all four edits. Margin
is the mean true first-symbol logit minus the largest other logit.

|Seed|Prompt|Fit|Row|Symbol|Stop|Exact|Strict|Margin|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|26|1527|1152|1137|1152|1137|1081|11.159|
|7612|29|934|1152|590|1152|590|140|-0.013|
|7612|30|1525|1152|1129|1152|1129|1064|7.966|
|7613|26|1536|1152|1150|1152|1150|1140|16.224|
|7613|29|1529|1152|1150|1152|1150|1142|11.823|
|7613|30|1535|1152|1151|1152|1151|1144|13.948|
|7614|26|1536|1152|1152|1149|1149|1142|17.062|
|7614|29|1505|1152|1129|1145|1122|1025|7.094|
|7614|30|1534|1152|1150|1147|1145|1125|12.480|

All nine conditions located the right row on every fresh original.
For 7612 even the stop was always right. The destination symbol
was wrong 562 times, with a mean margin near zero and only
934/1,536 exact practice answers. The next key was wrong just
23 times. This puts the visible difference after a correct top
row in the diagnostic. It does not establish that the reader
used that row or identify the cause of its errors. For 7614,
three missing stops cost otherwise correct value responses.

Every Both column below requires the original response and the
edited response to be correct, including stop. Flips counts all
first-symbol changes. Changing key or operation must change the
answer. Reordering records or following a different request to
the same result must preserve it. Read a high flip count against
the corresponding correctness count.

|Seed|Prompt|Key both|Flips|Op both|Flips|Order both|Flips|Alt both|Flips|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|26|1122|1149|1122|1146|1121|24|1126|22|
|7612|29|313|1081|314|1082|499|249|482|294|
|7612|30|1106|1149|1108|1144|1117|24|1118|22|
|7613|26|1148|1150|1148|1152|1146|6|1148|4|
|7613|29|1148|1152|1148|1152|1148|3|1148|4|
|7613|30|1150|1152|1150|1152|1147|5|1150|2|
|7614|26|1146|1152|1146|1152|1149|0|1148|0|
|7614|29|1093|1148|1096|1146|1105|34|1096|46|
|7614|30|1138|1151|1138|1152|1141|4|1142|0|

For 7612 the destination changed on 249 reorderings despite
an unchanged answer. The other two readers changed it on three
and 34. For prompts 29 and 30 the independent solver scored
1,152 strict on both validation panels in every seed. Constant,
input-blind, identity and shifted-table controls each scored zero.
The learned readers produced 12–16 distinct responses on the
fresh originals across prompts. Diversity alone does not show
useful selection.

## Supplying the loop versus executing it

AA, AB and BB are called familiar here only to identify the
future practice set (1,728 groups). BA remains omitted (576).
Each two-call test joins free single-call responses on the same
fresh tables. A stopped valid value, externally recoded, or a
stopped valid key earns a second call. Valid counts those
logical calls on original requests. First and Both count
correct stopped answers at the first or at both calls. Strict
requires a complete path on all six views. Kept, Lost and New
refer to the same strict groups at 12,288 and 24,576. Shift
increments the emitted key modulo twelve. Start passes the
original key. The two control columns count final answers on
originals. The join supplies sequencing, so it gives no online
latency estimate.

|Seed|Programs|Prompt|Valid|First|Both|Strict|Kept|Lost|New|Shift|Start|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|26|1728|1702|1686|1544|1441|173|103|3|144|
|7612|familiar|30|1728|1691|1672|1504|0|0|1504|4|144|
|7612|omitted|26|576|572|561|506|469|64|37|2|41|
|7612|omitted|30|576|567|556|490|0|0|490|2|41|
|7613|familiar|26|1728|1725|1722|1694|1694|34|0|0|145|
|7613|familiar|30|1728|1727|1724|1700|0|0|1700|0|145|
|7613|omitted|26|576|575|574|566|566|10|0|0|38|
|7613|omitted|30|576|575|574|568|0|0|568|0|38|
|7614|familiar|26|1723|1723|1719|1700|1700|28|0|0|144|
|7614|familiar|30|1719|1716|1712|1675|0|0|1675|0|144|
|7614|omitted|26|575|575|573|565|565|11|0|0|38|
|7614|omitted|30|575|574|572|556|0|0|556|0|38|

Now give both operations together. Supply no row, bridge,
external conversion or recirculation. Row 1 counts correct native
location at block four, Both rows additionally requires the
correct second row at block six. Order both requires correct
answers on original and reordered requests.

|Seed|Programs|N|Row 1|Both rows|Exact|Order both|Strict|
|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|1728|1728|91|126|125|0|
|7612|omitted|576|562|0|54|53|0|
|7613|familiar|1728|1728|91|130|128|0|
|7613|omitted|576|576|0|52|51|0|
|7614|familiar|1728|1452|82|134|93|0|
|7614|omitted|576|576|0|53|53|0|

When supplied with sequencing, the new key prompt enabled
490, 568 and 556 complete BA paths, up from zero. The shifted
bridge got at most two final answers correct even on originals.
The older value bridge lost 64, 10 and 11 strict BA groups and
gained 37, zero and zero. Internally, block six selected the
second row on zero fresh BA originals in every seed. Correct
responses on 54, 52 and 53 originals did not survive all edits.
The two-call comparison changes the instruction format and
amount of computation. It cannot isolate either as the cause.

## What survived the switch?

Only the value prompt was tested at every intermediate reading.
Fit uses 1,536 practice originals. Validation and Fresh count
strict groups out of 1,152 each on separate panels. Kept, Lost
and New compare fresh groups with the immediately preceding
reading, starting at 12,288.

|Seed|Updates|Fit|Validation|Fresh|Kept|Lost|New|
|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|15,360|1536|1152|1148|1105|3|43|
|7612|18,432|1536|1152|1151|1147|1|4|
|7612|21,504|1518|1071|1065|1064|87|1|
|7612|24,576|1527|1111|1081|995|70|86|
|7613|15,360|1493|1019|994|994|158|0|
|7613|18,432|1530|1129|1127|975|19|152|
|7613|21,504|1534|1147|1145|1121|6|24|
|7613|24,576|1536|1140|1140|1133|12|7|
|7614|15,360|1536|1152|1152|1152|0|0|
|7614|18,432|1527|1102|1110|1110|42|0|
|7614|21,504|1522|1102|1122|1080|30|42|
|7614|24,576|1536|1146|1142|1113|9|29|

Between the final two readings, 7612 gained 86 groups and
lost 70. Its net gain of 16 hides that turnover. Only 995/1,152
fresh groups survived both readings, below the 90% gate. The
corresponding original validation overlap was 1,030. Both other
seeds retained more than 90% on both panels, with original
validation counts of 1,135 and 1,096. A dip after changing the
objective followed by recovery does not meet the registered
delayed-learning criterion.

## Elapsed cost and verification

Seconds per field block. Replay covers the incoming endpoint
assessment. Split includes the two-update proof and rollback.
Elapsed includes preparation through checkpoint serialization
and streaming. Archive covers transfer through checksum readback
and overlaps the save. The two clocks cannot be added.

|Seed|Setup|Restore|Replay|Split|Training|Probes|Save|Elapsed|Archive|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|1.923|3.891|49.884|8.384|226.699|61.412|62.716|415.009|67.529|
|7613|1.898|3.867|49.811|7.908|225.293|61.372|54.784|405.035|59.923|
|7614|1.909|3.882|50.149|7.939|226.016|61.490|4.312|355.809|10.823|

Using elapsed field-block time, the last two readings shared
2.398, 2.797 and 3.128 strict fresh value groups per second.
These rates include previously learned groups. They are not
rates of new learning. No newly correct conflict group has yet
been checked at a later boundary. The peak allocated memory
was 799,276,544 bytes in each run. Training times differed by
less than two seconds while save times ranged from about four
to 63 seconds. The wall-time ordering is sensitive to storage.

The [field runner](../../../../../sss_integration/reader_substeps_fields.py)
at `5733c2b` restored the exact V model, AdamW, RNG and example
stream, replayed its endpoint, checked the first two updates
and reproduced the step 12,290 model on the measured trajectory.
The earlier `ef3d4a7` attempt on 7612 yielded to the memory
guard before any measured update. It has no score. The
[protocol](../../SUBSTEPS.md) records the rollback change.
No training used these development responses or the blind bank.

Inspect the checked histories for [7612](fields-7612-packet-staged.json),
[7613](fields-7613-packet-staged.json) and [7614](fields-7614-packet-staged.json).
The [audit](../../../../../tools/residual/reader_substeps_fields.py)
checks the parent pins, generator, practice order, observation
schedule, controls, turnover and archive receipts. The
[table builder](../../../../../tools/residual/reader_substeps_field_summary.py)
uses only aggregate data. To reproduce the tables and checks
from the repository root, run

```sh
python -BS -m tools.residual.reader_substeps_field_summary
python -BS -m unittest sss_tests.test_reader_substep_fields_report
```

To regenerate an aggregate locally from its verified private
inputs, run the following once per seed with a fresh output path.
Keep group membership and model files private.

```sh
python -BS -m tools.residual.reader_substeps_fields "$OUT" --source "$FIELDS" --earlier "$V" --archive "$RECEIPT"
```

# Can both readers choose which field to return?

**After 12,288 field updates, all three packet readers
outscored their sequence partners on choosing the requested
field.** On the 1,072 fresh conflicts the packet readers
passed 121, 1,055 and 945 groups across all edits. The
sequence readers passed 1, 0 and 0. Only packet 7613 reached
90% on both panels at this checkpoint. All six had zero
strict conflicts at the preceding boundary, so **none passed
the retention gate**.

Returning a next key and choosing between two fields gave
different answers to the teaching question. Sequence 7612
returned 1,142 correct next keys out of 1,152 originals.
It returned just 106 correct destination IDs on the same
requests. A supplied second call worked well for that reader
despite its weak destination performance.

## The same tables with a different last token

Each reader from [the single-read comparison](PAIR.md) continued from 12,288
through 24,576 with the same optimizer, shuffle boundary
and RNG history. Each pair saw the same batches. The new
prompt requests the row's value (26), destination ID (29)
or next key (30). The next key is the value minus 14. The
destination and next key both use IDs 0–11. They coincide
on some rows. The task changes only the prompt and practice
answer. Neither reader receives row labels when tested.

The [registered comparison](../../SUBSTEPS.md) uses the same
three paired seeds on one stack, 30,451,712 parameters,
FP32 AdamW, batches of eight and 100 positions per request.
Each block adds 9,830,400 positions. Neither reader has
practiced a two-operation request here. The [longer P4
continuation](../../SUBSTEPS-FIELDS.md) uses separate histories.

### Conflicts require a change

The first contrast counts fresh conflicts with
both prompts correct on all five views at 24,576. There are
1,072 such requests on 48 fresh development tables. P−S
subtracts the sequence count from the packet count. Repeated
tables and edits are dependent observations.

|Seed|Packet|Sequence|P−S|
|---:|---:|---:|---:|
|7612|121|1|120|
|7613|1055|0|1055|
|7614|945|0|945|

At both boundaries we measured the same groups, including
their matched edits. Each conflict is defined by the original
request. Some edits can produce ties. Flips counts changes in
the first generated symbol between prompts. Both requires
both correct stopped responses on the original. Strict also
requires the key, operation, row-order and alternative-path
edits. Kept, Lost and New compare with 12,288. Only Kept
counts toward the 90% gate on each validation panel.

|Seed|Arm|Panel|N|Flips|Both|Strict|Kept|Lost|New|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|validation|1054|1009|588|136|0|0|136|
|7612|packet|fresh|1072|1029|546|121|0|0|121|
|7612|sequence|validation|1054|995|101|0|0|0|0|
|7612|sequence|fresh|1072|998|99|1|0|0|1|
|7613|packet|validation|1054|1041|1036|1011|0|0|1011|
|7613|packet|fresh|1072|1072|1069|1055|0|0|1055|
|7613|sequence|validation|1054|9|0|0|0|0|0|
|7613|sequence|fresh|1072|18|0|0|0|0|0|
|7614|packet|validation|1054|1052|1024|919|0|0|919|
|7614|packet|fresh|1072|1070|1041|945|0|0|945|
|7614|sequence|validation|1054|1005|77|1|0|0|1|
|7614|sequence|fresh|1072|1019|76|0|0|0|0|

### Which field failed?

For every panel, partition **all** requests, including ties.
D only means a correct destination and a failed next key.
K only means a correct next key and a failed destination.
The first four counts use originals. The last four apply
the same partition to success on all five views. Strict
K only can include a correct destination on the original.
Sum joint successes over conflicts and ties, subtract that
sum from each marginal and take the remaining complement.

|Seed|Arm|Panel|Both|D only|K only|Neither|Strict both|D only|K only|Neither|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|practice|927|7|598|4|231|10|1253|42|
|7612|packet|validation|627|9|512|4|149|8|953|42|
|7612|packet|fresh|575|15|554|8|128|12|936|76|
|7612|sequence|practice|242|1|1284|9|3|0|1483|50|
|7612|sequence|validation|106|0|1037|9|0|0|1109|43|
|7612|sequence|fresh|106|0|1036|10|1|0|1105|46|
|7613|packet|practice|1528|1|7|0|1502|8|26|0|
|7613|packet|validation|1134|3|15|0|1106|15|30|1|
|7613|packet|fresh|1149|1|2|0|1134|8|10|0|
|7613|sequence|practice|22|128|136|1250|0|0|1|1535|
|7613|sequence|validation|15|91|87|959|0|0|0|1152|
|7613|sequence|fresh|6|101|89|956|0|0|0|1152|
|7614|packet|practice|1503|2|31|0|1381|9|146|0|
|7614|packet|validation|1119|1|32|0|1006|4|139|3|
|7614|packet|fresh|1120|2|25|5|1016|9|109|18|
|7614|sequence|practice|137|26|1146|227|0|0|621|915|
|7614|sequence|validation|77|12|862|201|1|0|427|724|
|7614|sequence|fresh|77|20|862|193|0|0|450|702|

For seed 7612, 936 packet and 1,105 sequence groups passed
all next-key views while missing at least one destination
response. The reverse occurred on just 12 and zero groups.
On the same seed the sequence reader found the right row at
block four 1,144 times for each prompt. It changed destination
symbols on 389 reorderings and next keys on only 17.

The sequence readers also struggled on practice destinations.
They answered 243, 150 and 163 of 1,536 correctly. On 7613,
the top row was correct for 1,150 of 1,152 fresh originals
for each field and every stop was correct. Yet switching
prompts changed just 18 of 1,072 conflict symbols. Neither
practice nor validation contained a single conflict with
both originals correct. The reader produced seven distinct
responses per field. With the destination prompt, block-four
mass on the correct row averaged 0.992 and fell to 0.173 by
block eight. A high row score did not ensure a useful answer.
These observations leave the cause of the errors unresolved.

## Sequence measurements

These tables use the definitions and denominators from
[the packet report](FIELDS.md). Agree counts conflict requests
where the stopped key matches the recoded value, including
agreement on a wrong key. Tie both scores the separate
requests where the two fields agree. All families are
development panels. The validation and fresh tables are
disjoint and reused between readings.

|Seed|Panel|Conflicts|Flips|Both|Strict|Agree|Ties|Tie both|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|practice|1424|1338|225|3|1410|112|17|
|7612|validation|1054|995|101|0|1050|98|5|
|7612|fresh|1072|998|99|1|1065|80|7|
|7613|practice|1424|10|0|0|244|112|22|
|7613|validation|1054|9|0|0|172|98|15|
|7613|fresh|1072|18|0|0|193|80|6|
|7614|practice|1424|1374|135|0|1244|112|2|
|7614|validation|1054|1005|77|1|937|98|0|
|7614|fresh|1072|1019|76|0|949|80|1|

Fit is exact on 1,536 practice originals. Row, Symbol, Stop,
Exact, Strict and mean true-symbol logit margin are on the
1,152 fresh originals. Each stop follows a free first symbol.

|Seed|Prompt|Fit|Row|Symbol|Stop|Exact|Strict|Margin|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|26|1522|1144|1141|1152|1141|1101|9.864|
|7612|29|243|1144|106|1152|106|1|-0.831|
|7612|30|1526|1144|1142|1152|1142|1106|8.499|
|7613|26|176|1149|100|1152|100|0|-0.445|
|7613|29|150|1150|107|1152|107|0|-0.525|
|7613|30|158|1150|95|1152|95|0|-0.533|
|7614|26|1256|1029|933|1152|933|433|4.230|
|7614|29|163|1031|97|1152|97|0|-0.428|
|7614|30|1283|1031|939|1152|939|450|4.423|

Changed keys and operations require different answers.
Reordering and alternative paths preserve them. Each Both
column counts a correct original and a correct edit. Flips
counts changes in the first symbol, correct or otherwise.

|Seed|Prompt|Key both|Flips|Op both|Flips|Order both|Flips|Alt both|Flips|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|26|1130|1151|1130|1152|1134|18|1130|22|
|7612|29|12|1013|12|908|72|389|62|604|
|7612|30|1132|1151|1132|1152|1135|17|1132|20|
|7613|26|6|974|4|748|29|820|22|928|
|7613|29|6|655|2|476|66|468|50|644|
|7613|30|4|653|2|472|62|469|44|646|
|7614|26|759|1114|770|1120|783|349|752|394|
|7614|29|7|662|8|644|62|330|58|416|
|7614|30|761|1104|786|1124|796|333|760|388|

### Earlier value reads through the field switch

Fit is practice exact. Validation and Fresh count strict value
groups out of 1,152 each. Changes compare the immediately
preceding reading within seed on the fresh panel.

|Seed|Updates|Fit|Validation|Fresh|Kept|Lost|New|
|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|15,360|1432|790|814|753|321|61|
|7612|18,432|1492|992|1018|714|100|304|
|7612|21,504|1494|1020|1010|900|118|110|
|7612|24,576|1522|1101|1101|964|46|137|
|7613|15,360|148|0|0|0|0|0|
|7613|18,432|191|0|0|0|0|0|
|7613|21,504|168|0|0|0|0|0|
|7613|24,576|176|0|0|0|0|0|
|7614|15,360|1413|706|729|341|182|388|
|7614|18,432|1362|667|667|436|293|231|
|7614|21,504|1531|1113|1098|644|23|454|
|7614|24,576|1256|407|433|410|688|23|

### Did the original skill survive without interruption?

This additional [continuity check](../../../../../tools/residual/reader_substeps_continuity.py)
tracks the same strict value groups across the switch.
Before requires success at both 9,216 and 12,288. After
requires 21,504 and 24,576. Shared requires all four and
All six also requires 15,360 and 18,432. Recovered counts
shared groups missed at either intervening reading. Lost and
Added count membership in just the earlier or later window.
The [counts](value-continuity.json) are descriptive. No
measurement establishes performance between readings.

|Seed|Arm|Panel|Before|After|Shared|All six|Recovered|Lost|Added|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|practice|1411|1420|1325|1325|0|86|95|
|7612|packet|validation|1079|1030|979|979|0|100|51|
|7612|packet|fresh|1108|995|963|959|4|145|32|
|7612|sequence|practice|666|1290|606|366|240|60|684|
|7612|sequence|validation|498|977|441|256|185|57|536|
|7612|sequence|fresh|501|964|443|279|164|58|521|
|7613|packet|practice|1536|1522|1522|1355|167|14|0|
|7613|packet|validation|1152|1135|1135|981|154|17|0|
|7613|packet|fresh|1152|1133|1133|959|174|19|0|
|7613|sequence|practice|0|0|0|0|0|0|0|
|7613|sequence|validation|0|0|0|0|0|0|0|
|7613|sequence|fresh|0|0|0|0|0|0|0|
|7614|packet|practice|1536|1480|1480|1433|47|56|0|
|7614|packet|validation|1152|1096|1096|1050|46|56|0|
|7614|packet|fresh|1152|1113|1113|1071|42|39|0|
|7614|sequence|practice|532|564|190|77|113|342|374|
|7614|sequence|validation|364|393|120|53|67|244|273|
|7614|sequence|fresh|384|410|135|59|76|249|275|

Sequence 7614 fell from 1,098 strict fresh groups to 433 in
the last interval. It lost 688 and gained 23. Comparing the
two retention windows alone gives 384 before and 410 after.
Only 135 were in both sets and just 59 succeeded at all six
readings. A net gain of 26 masks extensive replacement.

Sequence 7612 increased from 501 to 964, including 521
groups absent from its first window. It passed 279 groups
at all six readings, compared with 959 for its packet
counterpart. Even packet 7613 missed 174 intervening groups
that it passed in both windows.

## Location and use in both architectures

The top-weight row at block four may differ from the evidence
that drives the answer. Right row counts fresh originals with
that row correct. The next two columns count exact answers
given a row hit or miss. The final three columns partition
incorrect responses by symbol and stop.

|Seed|Arm|Prompt|Right row|Exact there|Exact elsewhere|Symbol only|Stop only|Neither|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|26|1152|1137|0|0|15|0|
|7612|packet|29|1152|590|0|0|562|0|
|7612|packet|30|1152|1129|0|0|23|0|
|7612|sequence|26|1144|1141|0|0|11|0|
|7612|sequence|29|1144|106|0|0|1046|0|
|7612|sequence|30|1144|1142|0|0|10|0|
|7613|packet|26|1152|1150|0|0|2|0|
|7613|packet|29|1152|1150|0|0|2|0|
|7613|packet|30|1152|1151|0|0|1|0|
|7613|sequence|26|1149|100|0|0|1052|0|
|7613|sequence|29|1150|107|0|0|1045|0|
|7613|sequence|30|1150|95|0|0|1057|0|
|7614|packet|26|1152|1149|0|3|0|0|
|7614|packet|29|1152|1122|0|7|23|0|
|7614|packet|30|1152|1145|0|5|2|0|
|7614|sequence|26|1029|917|16|0|219|0|
|7614|sequence|29|1031|85|12|0|1055|0|
|7614|sequence|30|1031|926|13|0|213|0|

For each block, Row and Trace count the correct native and
auxiliary locations. Mass averages native weight on the
correct record. Margin subtracts the largest competing logit
from the correct symbol logit. Each block generates its own
stop. There is no teacher at inference.

|Seed|Arm|Prompt|Block|Row|Trace|Mass|Symbol|Stop|Exact|Margin|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|26|2|17|1152|0.026|96|1152|96|-2.40|
|7612|packet|26|4|1152|1152|1.000|368|1152|368|-1.40|
|7612|packet|26|6|1152|1152|0.686|729|1152|729|2.66|
|7612|packet|26|8|1061|1152|0.427|1137|1152|1137|11.16|
|7612|packet|29|2|12|1152|0.022|94|1152|94|-2.30|
|7612|packet|29|4|1152|1152|1.000|121|1152|121|-2.53|
|7612|packet|29|6|1152|1152|0.622|258|1152|258|-0.95|
|7612|packet|29|8|1106|1152|0.452|590|1152|590|-0.01|
|7612|packet|30|2|0|1152|0.016|96|1152|96|-2.21|
|7612|packet|30|4|1152|1152|1.000|75|1152|75|-4.45|
|7612|packet|30|6|1152|1152|0.597|50|1152|50|-6.23|
|7612|packet|30|8|848|1152|0.249|1129|1152|1129|7.97|
|7612|sequence|26|2|52|1145|0.025|0|1152|0|-6.11|
|7612|sequence|26|4|1144|1145|0.993|266|1152|266|-2.56|
|7612|sequence|26|6|1017|1146|0.513|398|1152|398|-0.59|
|7612|sequence|26|8|562|1145|0.233|1141|1152|1141|9.86|
|7612|sequence|29|2|59|1145|0.029|105|1152|105|-0.30|
|7612|sequence|29|4|1144|1145|0.993|106|1152|106|-0.52|
|7612|sequence|29|6|1045|1146|0.543|100|1152|100|-0.60|
|7612|sequence|29|8|503|1145|0.235|106|1152|106|-0.83|
|7612|sequence|30|2|60|1145|0.034|103|1152|103|-0.66|
|7612|sequence|30|4|1144|1145|0.993|0|1152|0|-1.95|
|7612|sequence|30|6|970|1146|0.492|212|1152|212|-1.10|
|7612|sequence|30|8|398|1145|0.203|1142|1152|1142|8.50|
|7613|packet|26|2|17|1152|0.049|50|1152|50|-3.02|
|7613|packet|26|4|1152|1152|1.000|772|1152|772|0.80|
|7613|packet|26|6|1152|1152|0.757|945|1152|945|3.92|
|7613|packet|26|8|595|1152|0.236|1150|1152|1150|16.22|
|7613|packet|29|2|4|1152|0.041|96|1152|96|-3.72|
|7613|packet|29|4|1152|1152|1.000|102|1152|102|-3.56|
|7613|packet|29|6|1152|1152|0.547|377|1152|377|-1.77|
|7613|packet|29|8|1152|1152|0.557|1150|1152|1150|11.82|
|7613|packet|30|2|1|1152|0.026|38|1152|38|-2.47|
|7613|packet|30|4|1152|1152|1.000|288|1152|288|-2.32|
|7613|packet|30|6|1152|1152|0.625|351|1152|351|-1.98|
|7613|packet|30|8|785|1152|0.282|1151|1152|1151|13.95|
|7613|sequence|26|2|228|1126|0.229|91|1152|91|-0.33|
|7613|sequence|26|4|1149|1149|0.993|87|1152|87|-0.50|
|7613|sequence|26|6|235|1151|0.166|90|1152|90|-0.47|
|7613|sequence|26|8|259|1151|0.179|100|1152|100|-0.45|
|7613|sequence|29|2|318|1126|0.244|62|1152|62|-1.22|
|7613|sequence|29|4|1150|1149|0.992|104|1152|104|-1.24|
|7613|sequence|29|6|806|1151|0.299|104|1152|104|-0.88|
|7613|sequence|29|8|426|1151|0.173|107|1152|107|-0.52|
|7613|sequence|30|2|317|1126|0.244|69|1152|69|-1.18|
|7613|sequence|30|4|1150|1149|0.992|93|1152|93|-1.25|
|7613|sequence|30|6|806|1151|0.299|101|1152|101|-0.88|
|7613|sequence|30|8|428|1151|0.173|95|1152|95|-0.53|
|7614|packet|26|2|247|1152|0.123|8|1152|8|-8.30|
|7614|packet|26|4|1152|1152|1.000|378|1152|378|-1.40|
|7614|packet|26|6|1152|1152|0.802|870|1152|870|4.84|
|7614|packet|26|8|257|1152|0.189|1152|1149|1149|17.06|
|7614|packet|29|2|334|1152|0.156|94|1152|94|-2.62|
|7614|packet|29|4|1152|1152|1.000|100|1152|100|-2.99|
|7614|packet|29|6|1121|1152|0.375|123|1152|123|-2.87|
|7614|packet|29|8|1152|1152|0.671|1129|1145|1122|7.09|
|7614|packet|30|2|285|1152|0.158|93|1152|93|-2.47|
|7614|packet|30|4|1152|1152|1.000|68|1152|68|-3.78|
|7614|packet|30|6|1137|1152|0.498|292|1152|292|-4.30|
|7614|packet|30|8|68|1152|0.088|1150|1147|1145|12.48|
|7614|sequence|26|2|512|1014|0.214|0|1152|0|-4.63|
|7614|sequence|26|4|1029|1039|0.872|88|1152|88|-2.40|
|7614|sequence|26|6|1037|1041|0.624|263|1152|263|-0.66|
|7614|sequence|26|8|536|1041|0.211|933|1152|933|4.23|
|7614|sequence|29|2|259|1014|0.152|102|1152|102|-0.55|
|7614|sequence|29|4|1031|1039|0.873|106|1152|106|-0.43|
|7614|sequence|29|6|1025|1041|0.625|101|1152|101|-0.44|
|7614|sequence|29|8|690|1041|0.259|97|1152|97|-0.43|
|7614|sequence|30|2|456|1014|0.209|96|1152|96|-0.69|
|7614|sequence|30|4|1031|1039|0.873|163|1152|163|-0.88|
|7614|sequence|30|6|1041|1041|0.653|317|1152|317|-0.52|
|7614|sequence|30|8|710|1041|0.251|939|1152|939|4.42|

### Changes under intervention on the request or table

Both and Flips score whole responses. Symbols and Symbol
flips score only the first symbol. State measures the mean
Euclidean distance between final prompt states. Route is
the mean L1 distance between final row weights in slot order.
Moving a record can change that vector without changing the
selected evidence. First changes the operation.

|Seed|Arm|Prompt|Edit|Both|Flips|Symbols|Symbol flips|State|Route|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|26|key|1122|1149|1122|1149|7432.26|1.320|
|7612|packet|26|first|1122|1146|1122|1146|7400.93|1.126|
|7612|packet|26|order|1121|26|1123|24|853.56|1.240|
|7612|packet|26|alternative|1126|22|1126|22|832.26|1.390|
|7612|packet|29|key|313|1081|313|1081|7330.63|1.409|
|7612|packet|29|first|314|1082|314|1082|7507.32|0.939|
|7612|packet|29|order|499|249|499|249|1256.52|1.445|
|7612|packet|29|alternative|482|294|482|294|1074.66|1.582|
|7612|packet|30|key|1106|1149|1106|1149|9618.51|1.000|
|7612|packet|30|first|1108|1144|1108|1144|9628.91|0.907|
|7612|packet|30|order|1117|26|1119|24|900.86|0.966|
|7612|packet|30|alternative|1118|22|1118|22|1024.18|1.158|
|7612|sequence|26|key|1130|1151|1130|1151|15214.47|1.387|
|7612|sequence|26|first|1130|1152|1130|1152|15299.48|1.056|
|7612|sequence|26|order|1134|18|1134|18|2272.98|1.363|
|7612|sequence|26|alternative|1130|22|1130|22|2388.07|1.414|
|7612|sequence|29|key|12|1013|12|1013|3854.14|1.342|
|7612|sequence|29|first|12|908|12|908|3755.05|0.989|
|7612|sequence|29|order|72|389|72|389|5092.82|1.359|
|7612|sequence|29|alternative|62|604|62|604|1623.78|1.348|
|7612|sequence|30|key|1132|1151|1132|1151|16664.80|1.348|
|7612|sequence|30|first|1132|1152|1132|1152|16702.76|1.061|
|7612|sequence|30|order|1135|17|1135|17|2120.83|1.335|
|7612|sequence|30|alternative|1132|20|1132|20|2529.74|1.348|
|7613|packet|26|key|1148|1150|1148|1150|6609.83|1.030|
|7613|packet|26|first|1148|1152|1148|1152|6609.09|1.285|
|7613|packet|26|order|1146|6|1146|6|739.20|1.281|
|7613|packet|26|alternative|1148|4|1148|4|609.32|1.342|
|7613|packet|29|key|1148|1152|1148|1152|5310.30|1.522|
|7613|packet|29|first|1148|1152|1148|1152|5327.23|1.757|
|7613|packet|29|order|1148|3|1148|3|437.71|1.639|
|7613|packet|29|alternative|1148|4|1148|4|505.99|1.721|
|7613|packet|30|key|1150|1152|1150|1152|6360.25|1.060|
|7613|packet|30|first|1150|1152|1150|1152|6356.76|1.316|
|7613|packet|30|order|1147|5|1147|5|563.28|1.300|
|7613|packet|30|alternative|1150|2|1150|2|562.61|1.384|
|7613|sequence|26|key|6|974|6|974|5346.73|1.421|
|7613|sequence|26|first|4|748|4|748|4199.75|1.296|
|7613|sequence|26|order|29|820|29|820|6038.94|1.419|
|7613|sequence|26|alternative|22|928|22|928|5416.49|1.414|
|7613|sequence|29|key|6|655|6|655|7975.38|1.290|
|7613|sequence|29|first|2|476|2|476|7114.16|0.952|
|7613|sequence|29|order|66|468|66|468|7018.59|1.250|
|7613|sequence|29|alternative|50|644|50|644|7959.46|1.293|
|7613|sequence|30|key|4|653|4|653|7928.92|1.289|
|7613|sequence|30|first|2|472|2|472|7050.42|0.954|
|7613|sequence|30|order|62|469|62|469|6958.08|1.249|
|7613|sequence|30|alternative|44|646|44|646|7933.30|1.293|
|7614|packet|26|key|1146|1152|1152|1152|6187.59|1.292|
|7614|packet|26|first|1146|1152|1152|1152|6152.40|1.587|
|7614|packet|26|order|1149|3|1152|0|542.25|1.503|
|7614|packet|26|alternative|1148|2|1152|0|638.76|1.601|
|7614|packet|29|key|1093|1148|1106|1148|7298.76|1.835|
|7614|packet|29|first|1096|1146|1110|1146|7321.30|1.455|
|7614|packet|29|order|1105|42|1113|34|876.33|1.806|
|7614|packet|29|alternative|1096|52|1106|46|821.59|1.905|
|7614|packet|30|key|1138|1151|1148|1151|6882.16|1.226|
|7614|packet|30|first|1138|1152|1148|1152|6866.52|1.657|
|7614|packet|30|order|1141|11|1148|4|390.25|1.526|
|7614|packet|30|alternative|1142|6|1150|0|604.74|1.742|
|7614|sequence|26|key|759|1114|759|1114|35161.10|1.429|
|7614|sequence|26|first|770|1120|770|1120|35239.38|1.065|
|7614|sequence|26|order|783|349|783|349|13755.01|1.436|
|7614|sequence|26|alternative|752|394|752|394|16441.80|1.449|
|7614|sequence|29|key|7|662|7|662|12591.41|1.348|
|7614|sequence|29|first|8|644|8|644|10702.10|1.245|
|7614|sequence|29|order|62|330|62|330|7568.68|1.457|
|7614|sequence|29|alternative|58|416|58|416|6888.25|1.467|
|7614|sequence|30|key|761|1104|761|1104|26979.26|1.390|
|7614|sequence|30|first|786|1124|786|1124|27043.70|1.322|
|7614|sequence|30|order|796|333|796|333|9730.83|1.466|
|7614|sequence|30|alternative|760|388|760|388|11422.03|1.482|

### Positive and negative checks

Distinct and Mode count unique responses and the frequency
of the most common one over 5,760 views. The other columns
count strict successes. Identity uses the input key in the
output alphabet. Shift uses another table's responses.

|Seed|Arm|Panel|Prompt|Distinct|Mode|Solver|Blind|Constant|Identity|Shift|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|validation|26|12|495|1152|0|0|0|0|
|7612|packet|validation|29|12|714|1152|0|0|0|0|
|7612|packet|validation|30|12|519|1152|0|0|0|0|
|7612|packet|fresh|26|13|507|1152|0|0|0|0|
|7612|packet|fresh|29|13|773|1152|0|0|0|0|
|7612|packet|fresh|30|13|542|1152|0|0|0|0|
|7612|sequence|validation|26|15|488|1152|0|0|0|0|
|7612|sequence|validation|29|12|1354|1152|0|0|0|0|
|7612|sequence|validation|30|12|487|1152|0|0|0|0|
|7612|sequence|fresh|26|12|489|1152|0|0|0|0|
|7612|sequence|fresh|29|12|1331|1152|0|0|0|0|
|7612|sequence|fresh|30|12|492|1152|0|0|0|0|
|7613|packet|validation|26|12|491|1152|0|0|0|0|
|7613|packet|validation|29|12|488|1152|0|0|0|0|
|7613|packet|validation|30|12|487|1152|0|0|0|0|
|7613|packet|fresh|26|12|485|1152|0|0|0|0|
|7613|packet|fresh|29|12|491|1152|0|0|0|0|
|7613|packet|fresh|30|12|485|1152|0|0|0|0|
|7613|sequence|validation|26|12|1813|1152|0|0|0|0|
|7613|sequence|validation|29|7|3601|1152|0|0|0|0|
|7613|sequence|validation|30|7|3589|1152|0|0|0|0|
|7613|sequence|fresh|26|14|1890|1152|0|0|0|0|
|7613|sequence|fresh|29|7|3667|1152|0|0|0|0|
|7613|sequence|fresh|30|7|3662|1152|0|0|0|0|
|7614|packet|validation|26|15|480|1152|0|0|0|0|
|7614|packet|validation|29|14|539|1152|0|0|0|0|
|7614|packet|validation|30|14|484|1152|0|0|0|0|
|7614|packet|fresh|26|14|480|1152|0|0|0|0|
|7614|packet|fresh|29|14|514|1152|0|0|0|0|
|7614|packet|fresh|30|16|490|1152|0|0|0|0|
|7614|sequence|validation|26|12|693|1152|0|0|0|0|
|7614|sequence|validation|29|8|3753|1152|0|0|0|0|
|7614|sequence|validation|30|13|629|1152|0|0|0|0|
|7614|sequence|fresh|26|12|690|1152|0|0|0|0|
|7614|sequence|fresh|29|7|3765|1152|0|0|0|0|
|7614|sequence|fresh|30|12|637|1152|0|0|0|0|

## Can two calls replace a single two-operation request?

The first comparison covers all 576 BA originals on fresh
tables. Final scores the second answer even if the first
was wrong. Lost counts wrong final answers after correct
first answers. Shift and Start score the final answer under
a displaced key or the input key. Strict requires both calls
correct on every view.

|Seed|Arm|Prompt|First|Final|Both|Lost|Strict|Shift|Start|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|26|572|561|561|11|506|2|41|
|7612|packet|30|567|556|556|11|490|2|41|
|7612|sequence|26|566|565|565|1|540|2|38|
|7612|sequence|30|567|566|566|1|542|3|38|
|7613|packet|26|575|574|574|1|566|0|38|
|7613|packet|30|575|574|574|1|568|0|38|
|7613|sequence|26|52|49|2|50|0|49|38|
|7613|sequence|30|46|51|3|43|0|44|38|
|7614|packet|26|575|573|573|2|565|0|38|
|7614|packet|30|574|572|572|2|556|0|38|
|7614|sequence|26|464|371|370|94|94|20|41|
|7614|sequence|30|470|379|379|91|96|20|41|

With a supplied loop and a directly generated next key,
sequence 7612 passed 542 BA groups across all views, compared
with 490 for packet 7612. Their first calls were equally
accurate. Sequence 7612 lost one correct first response on
the second call and packet 7612 lost eleven. Sequence 7613
had 49 correct final answers using a recoded value, exactly
as many as with the shifted key. Only two had a correct
first answer as well. It provides no evidence for successful
reuse. None of the six readers solved a strict native BA
group before practicing two-operation prompts.

The next two tables cover sequence readers. AA, AB and BB
are the future familiar programs (1,728 originals), BA is
omitted (576). The external loop uses the reader's own first
symbol and generated stop. Valid responses in range incur a
second logical value read. Prompt 26 needs recoding and 30
already requests a key. First requires a correct first read.
Both requires two correct calls. Strict also requires all
five edits. Kept, Lost and New compare to the corresponding
12,288 reading. Shift displaces the emitted key by one and
Start reuses the input key. Both controls score the final
answer alone. These joins do not measure online latency.

|Seed|Programs|Prompt|Valid|First|Both|Strict|Kept|Lost|New|Shift|Start|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|26|1728|1716|1698|1597|1406|109|191|4|145|
|7612|familiar|30|1728|1717|1698|1598|0|0|1598|5|145|
|7612|omitted|26|576|566|565|540|473|29|67|2|38|
|7612|omitted|30|576|567|566|542|0|0|542|3|38|
|7613|familiar|26|1715|148|17|0|0|0|0|145|139|
|7613|familiar|30|1724|144|15|0|0|0|0|150|139|
|7613|omitted|26|567|52|2|0|0|0|0|49|38|
|7613|omitted|30|576|46|3|0|0|0|0|44|38|
|7614|familiar|26|1728|1402|1154|277|63|325|214|43|142|
|7614|familiar|30|1728|1408|1155|282|0|0|282|48|142|
|7614|omitted|26|576|464|370|94|18|111|76|20|41|
|7614|omitted|30|576|470|379|96|0|0|96|20|41|

Native prompts supply both operations together. Row 1 and
Both rows count the correct first location and both locations
at blocks four and six. Order both scores original and reordered
answers. Strict requires all six views.

|Seed|Programs|N|Row 1|Both rows|Exact|Order both|Strict|
|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|familiar|1728|1713|81|128|124|0|
|7612|omitted|576|559|3|51|49|0|
|7613|familiar|1728|1422|51|150|52|0|
|7613|omitted|576|573|18|47|19|0|
|7614|familiar|1728|960|68|135|67|0|
|7614|omitted|576|514|2|49|32|0|

## Cost and limits

The sequence field block times are seconds. Replay checks
the preceding complete assessment. Split checks exact restart.
Training excludes probes. Elapsed includes saving. Archive
can overlap the save.

|Seed|Setup|Restore|Replay|Split|Training|Probes|Save|Elapsed|Archive|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|1.920|4.278|50.439|5.692|164.992|58.484|9.860|295.769|16.729|
|7613|1.909|3.903|50.312|5.606|164.994|58.361|4.300|289.519|9.619|
|7614|1.902|3.898|50.438|6.112|165.154|58.651|9.815|296.074|18.033|

V kept counts fresh value groups correct on every view at
21,504 and 24,576. None passed at initialization. Kept/s
charges both V and field runner clocks. Charged/s also
charges both full archive timers. Idle waits are excluded.

|Seed|Arm|V kept|Elapsed|Archive|Kept/s|Charged/s|
|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|995|787.80|77.25|1.263|1.150|
|7612|sequence|964|606.57|32.45|1.589|1.509|
|7613|packet|1133|778.23|70.45|1.456|1.335|
|7613|sequence|0|601.90|26.55|0.000|0.000|
|7614|packet|1113|737.79|27.85|1.509|1.454|
|7614|sequence|410|607.69|33.86|0.675|0.639|

Charging both blocks and both archive timers, sequence
7612 retained more fresh value groups per second than packet
7612. The other two pairs favored the packet reader. This
rate measures only the earlier value task. The field-choice
rate under the two-boundary retention rule is zero for all
six. Never infer a useful field selection from flips alone.
The independent solver passed all groups on both panels and
every listed negative control passed zero. This comparison
does not isolate architecture from differences in practice
fit or establish an advantage for the staged schedule. The
direct and interleaved controls remain separate.

### Restarts and incomplete attempts

The first sequence 7612 field launch stopped after repeating
the 12,288 assessment and before confirming the split. It
created no measured field history or checkpoint. The last
memory observation was close to the reserve. The exact reason
for termination is unknown. The retry used a higher startup
memory threshold and kept the same code, input checkpoint,
practice order and runtime safeguards. Sequence 7613 waited
through a separate unsuccessful preflight. These waits and
the interrupted attempt are excluded from the completed-run
clocks above. The packet interruption remains in the
[earlier history](../../SUBSTEPS.md#field-practice-after-12288).

### Reproduce

For each private run, pass its two block directories to
`python -BS -m tools.residual.reader_substeps_continuity`
in training order. Collect the six JSON objects under keys
`<seed>-<architecture>`. Only the counts and aggregate report
digests leave the private run directories.

Use the [field procedure](../../SUBSTEPS.md#field-practice-after-12288) at `5733c2b`
with the [practice generator](../../../../../sss/suites/ascii_school/reader_substeps.py),
[oracle](../../../../../sss/suites/ascii_school/reader_compose.py)
and [scorer](../../../../../sss_integration/reader_substeps_eval.py)
on both architectures. The [history audit](../../../../../tools/residual/reader_substeps_trajectories.py)
checks linked checkpoint identities, batch order, panels and
optimizer-step receipts. The [report](../../../../../tools/residual/reader_substeps_selection.py)
uses only aggregate histories. The blind assessment stayed sealed.

[Sequence 7612](fields-7612-sequence-staged.json) ·
[Sequence 7613](fields-7613-sequence-staged.json) ·
[Sequence 7614](fields-7614-sequence-staged.json) ·
[Packet results and earlier interruption](FIELDS.md)

```sh
python -BS -m tools.residual.reader_substeps_selection
python -BS -m unittest sss_tests.test_reader_substep_selection sss_tests.test_reader_substep_fields_report
```

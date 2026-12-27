# One lookup at matched exposure

**All three packet readers retained at least 90% of the
single-read groups on both development panels. None of the
three sequence readers did.** On fresh tables the packet
advantage ranged from 607 to 1,152 retained groups out of
1,152. The packet reader retained more groups on every one of
the 48 tables in each seed pair. On seed 7612, the sequence
reader still retained 24 groups that the packet reader lost.

Packet training took 225–228 seconds per seed versus 164–166
for sequence training. Counting the full runner and archive
times, packet readers retained **2.89–3.00 new fresh groups
per second**, compared with **0–1.53** for sequence readers.
The curves below show why a single final accuracy can obscure
both progress and losses.

![Matched single-read development curves for all six runs](single-read.svg)

## The comparison

Within each seed, we checked the same initial weights, tables,
practice examples and shuffled batches against the receipts.
The packet reader (P) operated on rows. The causal sequence
reader (S) operated on tokens. The sequence row score sums
the four fields per record for each head and averages across
heads. Both readers trained on the correct row at block four,
trace supervision and the answer with stop. Neither received
any evidence label at inference. This [first stage](../../SUBSTEPS.md)
measures learning under this supervision. It cannot establish
which architecture learns faster without it.

The comparison uses 30,451,712 parameters, FP32, AdamW,
batch eight and 100 positions per example on one execution
stack. Each seed completed 12,288 updates, or 64 passes over
the same 1,536 requests. The original validation and fresh
panels each contain 48 disjoint development tables with
1,152 original requests. Fresh refers to the additional tables
introduced in this study. Both panels were measured repeatedly.
None of the development examples entered training.

Strict requires the stopped answer on the original and four
paired edits. Kept means strict at **both 9,216 and 12,288**.
Below, P−S compares kept counts on the same fresh requests.
The 2,304 columns are earlier strict counts. Row+exact requires
a correct top row at block four and a correct final answer.

|Seed|P at 2304|S at 2304|P kept|S kept|P−S|P row+exact|S row+exact|
|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|664|0|1108|501|607|1144|1136|
|7613|1123|0|1152|0|1152|1152|91|
|7614|979|0|1152|384|768|1152|958|

### Were the same groups retained?

Both, P only, S only and Neither partition the requests by
retention on each panel. New excludes groups already correct on all five
views at initialization. A table win means the reader kept
more groups on that table. SD is the sample standard deviation
of the paired difference in retained counts per table, each
with 24 requests. Tables and edits repeat across checkpoints.
These counts describe variation within three seed pairs.

|Seed|Panel|Both|P only|S only|Neither|P new|S new|P wins|Ties|S wins|SD|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|practice|597|814|69|56|1411|666|64|0|0|4.64|
|7612|validation|458|621|40|33|1079|498|48|0|0|3.31|
|7612|fresh|477|631|24|20|1108|501|48|0|0|4.06|
|7613|practice|0|1536|0|0|1536|0|64|0|0|0.00|
|7613|validation|0|1152|0|0|1152|0|48|0|0|0.00|
|7613|fresh|0|1152|0|0|1152|0|48|0|0|0.00|
|7614|practice|532|1004|0|0|1536|532|64|0|0|3.50|
|7614|validation|364|788|0|0|1152|364|48|0|0|3.08|
|7614|fresh|384|768|0|0|1152|384|48|0|0|3.78|

## Practice fit and late changes

Fit is the first update ending two consecutive readings with
at least 95% exact practice answers. Retained is the first
update ending two consecutive readings sharing at least 90%
strict groups on each validation panel. Sustained requires
the retained criterion to continue through 12,288. Delayed
also requires fresh strict below half at both first fit
readings and a wait of at least 3,072 further updates before
the retained gate. A dash means the event was unobserved.
Replay is the original validation strict score at 12,288,
followed by the retained subset. Lost and New in this table
refer to changes on the fresh panel since 9,216.

|Seed|Arm|Fit|Retained|Sustained|Delayed|Replay|Kept|Fresh kept|Lost|New|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|4608|4608|True|False|1079|1079|1108|44|0|
|7612|sequence|—|—|False|False|1049|498|501|49|573|
|7613|packet|2304|3072|True|False|1152|1152|1152|0|0|
|7613|sequence|—|—|False|False|1|0|0|0|0|
|7614|packet|2304|4608|True|False|1152|1152|1152|0|0|
|7614|sequence|—|—|False|False|525|364|384|438|139|

There were three distinct sequence outcomes.

* **7612 learned late.** It went from zero strict groups at
  6,144 to 550 and then 1,074. Its endpoint was only 34 groups
  behind its packet counterpart, yet it retained 607 fewer
  across the final interval. Practice fit rose alongside
  validation. Only the last reading crossed 95% practice exact.
* **7613 underfit.** It answered just 219 of 1,536 practice
  originals at the end. Its failure on fresh tables cannot
  establish a transfer delay after fit.
* **7614 regressed.** It rose from zero strict to 822 at 9,216,
  then lost 438 of those and gained 139, ending at 523.
  Reordering changed 115 responses at 9,216 and 240 at 12,288.
  Practice accuracy also fell.

The packet readers reached the retained gate by 4,608. Packet
7612 later lost 44 fresh groups despite keeping the correct
block-four row on every original. No reader met the delayed
rise criterion. These observations end before field practice.

### All readings

Fit counts exact practice originals out of 1,536. Row, Exact
and Strict cover 1,152 fresh requests. Row is the block-four
location. Exact requires both the symbol and generated stop.

|Seed|Step|P fit|P row|P exact|P strict|S fit|S row|S exact|S strict|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|0|0|42|0|0|0|48|0|0|
|7612|96|128|270|96|0|128|48|96|0|
|7612|288|128|1150|96|0|128|64|96|0|
|7612|576|191|1152|124|0|128|102|96|0|
|7612|1,152|963|1152|720|217|128|216|96|0|
|7612|1,728|1401|1152|1043|820|128|215|96|0|
|7612|2,304|1329|1076|994|664|128|385|96|0|
|7612|3,072|1531|1152|1150|1142|128|682|96|0|
|7612|4,608|1536|1152|1152|1143|128|976|95|0|
|7612|6,144|1536|1152|1152|1152|139|1026|92|0|
|7612|9,216|1536|1152|1152|1152|1286|1144|958|550|
|7612|12,288|1506|1152|1144|1108|1512|1152|1136|1074|
|7613|0|0|57|0|0|0|52|0|0|
|7613|96|128|553|96|0|128|47|96|0|
|7613|288|129|1148|90|0|128|52|96|0|
|7613|576|256|1152|192|3|128|101|96|0|
|7613|1,152|1201|1152|901|501|128|172|96|0|
|7613|1,728|1463|1152|1088|893|128|731|96|0|
|7613|2,304|1527|1152|1146|1123|128|1121|96|0|
|7613|3,072|1536|1152|1152|1152|133|1150|115|0|
|7613|4,608|1536|1152|1152|1152|133|1144|90|0|
|7613|6,144|1524|1152|1141|1100|152|1144|84|0|
|7613|9,216|1536|1152|1152|1152|198|1151|98|0|
|7613|12,288|1536|1152|1152|1152|219|1138|92|0|
|7614|0|0|24|0|0|0|48|0|0|
|7614|96|125|570|94|0|128|48|96|0|
|7614|288|130|1149|98|0|133|95|94|0|
|7614|576|128|1151|96|0|128|107|96|0|
|7614|1,152|753|1152|543|71|128|120|96|0|
|7614|1,728|1491|1151|1112|979|134|221|90|0|
|7614|2,304|1481|1152|1111|979|128|248|96|0|
|7614|3,072|1518|1148|1120|1089|129|637|94|0|
|7614|4,608|1536|1152|1152|1152|125|1103|98|0|
|7614|6,144|1536|1152|1152|1152|121|1122|98|0|
|7614|9,216|1536|1152|1152|1152|1413|1150|1076|822|
|7614|12,288|1536|1152|1152|1152|1307|1093|963|523|

## Did the reader use the evidence?

At 12,288 every reader generated the correct stop for all
1,152 fresh originals. That isolates a symbol error in each
failed response. Sequence 7613 found 1,138 correct rows at
block four but answered just 91 of those requests correctly.
By block six its top row matched only 15 times, while the trace
head still located 1,137. The final margin was negative.
A later decline in row hits can also coexist with good answers.
Sequence 7612 finished with 673 top-row hits at block eight
and 1,136 correct responses.

Each depth reads the same 1,152 fresh originals. Key and
Operation refer to the highest-weight record. Row requires
both. Mass is mean native weight on the true row. Trace is
the auxiliary locator. Margin is the mean logit of the
correct symbol minus the highest incorrect logit. The final
answer comes from block eight. A location hit alone provides
no evidence that intervening on it would change the output.

|Seed|Arm|Block|Key|Operation|Row|Mass|Trace|Symbol|Stop|Exact|Margin|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|2|97|678|56|0.0315|1152|96|1152|96|-5.00|
|7612|packet|4|1152|1152|1152|1.0000|1152|558|1152|558|-2.70|
|7612|packet|6|1151|1151|1151|0.5478|1152|715|1152|715|4.21|
|7612|packet|8|1151|920|920|0.3800|1152|1144|1152|1144|19.26|
|7612|sequence|2|70|579|38|0.0278|1151|103|1152|103|-1.98|
|7612|sequence|4|1152|1152|1152|0.9988|1151|559|1152|559|0.07|
|7612|sequence|6|1146|1150|1146|0.5646|1151|709|1152|709|1.65|
|7612|sequence|8|888|797|673|0.2899|1152|1136|1152|1136|9.71|
|7613|packet|2|55|28|2|0.0332|1152|96|1152|96|-3.62|
|7613|packet|4|1152|1152|1152|1.0000|1152|479|1152|479|-1.21|
|7613|packet|6|1152|1152|1152|0.6226|1152|881|1152|881|4.96|
|7613|packet|8|1104|1124|1104|0.5528|1152|1152|1152|1152|19.04|
|7613|sequence|2|499|895|258|0.2248|1099|95|1152|95|-0.60|
|7613|sequence|4|1138|1152|1138|0.9837|1123|92|1152|92|-0.32|
|7613|sequence|6|25|267|15|0.0240|1137|91|1152|91|-0.34|
|7613|sequence|8|712|1005|710|0.2724|1133|92|1152|92|-0.37|
|7614|packet|2|1152|1152|1152|0.5226|1152|192|1152|192|-3.55|
|7614|packet|4|1152|1152|1152|1.0000|1152|192|1152|192|-3.51|
|7614|packet|6|1152|1152|1152|0.7699|1152|340|1152|340|-1.63|
|7614|packet|8|1152|1152|1152|0.7187|1152|1152|1152|1152|18.66|
|7614|sequence|2|629|887|499|0.2028|1078|99|1152|99|-0.81|
|7614|sequence|4|1114|1131|1093|0.9447|1080|333|1152|333|-0.36|
|7614|sequence|6|1101|1141|1090|0.6435|1082|466|1152|466|0.48|
|7614|sequence|8|956|1007|868|0.3601|1081|963|1152|963|5.08|

The first four columns below partition the fresh originals
by first symbol and stop. Each subsequent Exact column counts
correct final responses in the preceding block-four subset.

|Seed|Arm|Exact|Symbol only|Stop only|Neither|Row hit|Exact|Row missed|Exact|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|1144|0|8|0|1152|1144|0|0|
|7612|sequence|1136|0|16|0|1152|1136|0|0|
|7613|packet|1152|0|0|0|1152|1152|0|0|
|7613|sequence|92|0|1060|0|1138|91|14|1|
|7614|packet|1152|0|0|0|1152|1152|0|0|
|7614|sequence|963|0|189|0|1093|958|59|5|

### Meaningful and nuisance changes

Changing the key or operation (first) must change the answer. Reordering
rows and taking an alternative path preserve it. Both counts
pairs with both stopped answers correct. Symbols checks just
the first symbol. Each Flips column counts changes whether
correct or wrong. State is the mean Euclidean distance between
the two final prompt states. Route is mean L1 distance between
their final row-weight vectors. Row slots are positional, so a
large distance after reordering may track a moved fact.

|Seed|Arm|Edit|Both|Flips|Symbols|Symbol flips|State|Route|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|key|1136|1149|1136|1149|2472.52|1.341|
|7612|packet|first|1136|1152|1136|1152|2471.28|1.041|
|7612|packet|order|1132|18|1132|18|128.23|1.395|
|7612|packet|alternative|1136|16|1136|16|227.34|1.620|
|7612|sequence|key|1120|1150|1120|1150|4890.08|1.453|
|7612|sequence|first|1122|1150|1122|1150|4930.30|1.030|
|7612|sequence|order|1116|32|1116|32|655.08|1.392|
|7612|sequence|alternative|1122|28|1122|28|935.59|1.452|
|7613|packet|key|1152|1152|1152|1152|2126.12|1.619|
|7613|packet|first|1152|1152|1152|1152|2136.87|1.743|
|7613|packet|order|1152|0|1152|0|100.44|1.640|
|7613|packet|alternative|1152|0|1152|0|143.81|1.718|
|7613|sequence|key|7|912|7|912|2331.35|1.313|
|7613|sequence|first|12|850|12|850|1939.74|1.377|
|7613|sequence|order|25|798|25|798|2087.66|1.410|
|7613|sequence|alternative|12|928|12|928|2370.11|1.411|
|7614|packet|key|1152|1152|1152|1152|1234.68|1.895|
|7614|packet|first|1152|1152|1152|1152|1233.50|1.427|
|7614|packet|order|1152|0|1152|0|87.96|1.754|
|7614|packet|alternative|1152|0|1152|0|99.17|1.859|
|7614|sequence|key|801|1128|801|1128|12602.72|1.451|
|7614|sequence|first|802|1126|802|1126|12611.91|1.272|
|7614|sequence|order|855|240|855|240|2969.73|1.387|
|7614|sequence|alternative|836|268|836|268|3613.35|1.432|

### Collapse and recovery

At 2,304, sequence 7612 and 7613 each returned a single response
across all views. Sequence 7614 repeated its dominant response
5,752 times. By 12,288 sequence 7613 produced ten responses
and changed its answer on 912 key edits. Only seven of those
pairs had two correct answers. It also changed 798 answers
under reordering. The reader had escaped constant output while
remaining highly sensitive to irrelevant changes.

Distinct and Mode count unique responses and the frequency
of the most common response across 5,760 views. Key and Order
both count pairs of exact answers. Flips count changes to the
full response. Compare diversity with correct contrasts.

|Seed|Arm|Step|Distinct|Mode|Symbol|Stop|Row|Row+exact|Key both|Flips|Order both|Flips|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|0|4|4837|0|0|42|0|0|359|0|39|
|7612|packet|2304|13|810|994|1152|1076|986|859|1124|961|106|
|7612|packet|6144|12|480|1152|1152|1152|1152|1152|1152|1152|0|
|7612|packet|9216|12|480|1152|1152|1152|1152|1152|1152|1152|0|
|7612|packet|12288|12|522|1144|1152|1152|1144|1136|1149|1132|18|
|7612|sequence|0|4|5581|0|0|48|0|0|70|0|44|
|7612|sequence|2304|1|5760|96|1152|385|33|0|0|96|0|
|7612|sequence|6144|5|4781|92|1152|1026|79|2|320|69|281|
|7612|sequence|9216|12|725|958|1152|1144|956|798|1133|870|203|
|7612|sequence|12288|12|512|1136|1152|1152|1136|1120|1150|1116|32|
|7613|packet|0|4|4970|0|0|57|0|0|318|0|40|
|7613|packet|2304|12|508|1146|1152|1152|1146|1140|1151|1141|6|
|7613|packet|6144|12|512|1141|1152|1152|1141|1130|1150|1132|18|
|7613|packet|9216|12|480|1152|1152|1152|1152|1152|1152|1152|0|
|7613|packet|12288|12|480|1152|1152|1152|1152|1152|1152|1152|0|
|7613|sequence|0|3|5744|0|0|52|0|0|8|0|4|
|7613|sequence|2304|1|5760|96|1152|1121|95|0|0|96|0|
|7613|sequence|6144|5|3676|84|1152|1144|84|4|656|41|585|
|7613|sequence|9216|10|2891|98|1152|1151|98|6|791|38|705|
|7613|sequence|12288|10|1821|92|1152|1138|91|7|912|25|798|
|7614|packet|0|6|4563|0|193|24|0|0|410|0|93|
|7614|packet|2304|12|655|1111|1152|1152|1111|1070|1147|1100|25|
|7614|packet|6144|12|480|1152|1152|1152|1152|1152|1152|1152|0|
|7614|packet|9216|12|480|1152|1152|1152|1152|1152|1152|1152|0|
|7614|packet|12288|12|480|1152|1152|1152|1152|1152|1152|1152|0|
|7614|sequence|0|1|5760|0|0|48|0|0|0|0|0|
|7614|sequence|2304|2|5752|96|1152|248|24|0|4|96|2|
|7614|sequence|6144|5|5080|98|1152|1122|96|1|237|84|163|
|7614|sequence|9216|13|583|1077|1151|1150|1074|1005|1137|1012|115|
|7614|sequence|12288|12|647|963|1152|1093|958|801|1128|855|240|

The controls below count strict groups on the fresh panel at
12,288. Identity recodes the input key as a value. Constant
always emits the same stopped value. Fixed applies A regardless
of the request. Blind masks the entire input. Shift uses predictions
from a different table. The solver must pass every group.

|Seed|Arm|Distinct|Mode|Solver|Identity|Constant|Fixed|Blind|Shift|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|12|522|1152|0|0|0|0|0|
|7612|sequence|12|512|1152|0|0|0|0|0|
|7613|packet|12|480|1152|0|0|0|0|0|
|7613|sequence|10|1821|1152|0|0|0|0|0|
|7614|packet|12|480|1152|0|0|0|0|0|
|7614|sequence|12|647|1152|0|0|0|0|0|

## Can the output drive another read?

Sequence 7612 completed both calls on every view for 502 of
576 BA groups, close to packet 7612 at 533. Sequence 7613
answered 45 BA originals correctly on the final call, versus
47 with a shifted bridge. Only four had both calls correct.
It fails the wrong-key control. None of the six readers solved
even one strict group using a native two-operation request.
This is a test of unpracticed composition, with no evidence
that these readers can independently execute the supplied loop.

These readers have practiced only one operation. For comparison
with later measurements, familiar denotes AA, AB and BB (1,728
fresh originals), omitted denotes BA (576). Valid counts stopped
first values in range, each costing a second logical call.
The external loop recodes each emitted value as a new key
and joins to the reader's free second answer. First and Final
score each response, Both requires both correct and Lost counts
incorrect final answers following a correct first. Strict needs
both across all six views. Shift and Start count correct final
answers with a displaced key or the original key. The last
two columns use a single native two-operation request without
external control flow. Joined results do not measure online
two-call latency or retained two-call success.

|Seed|Arm|Programs|Valid|First|Final|Both|Lost|Strict|Shift|Start|Native|Native strict|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|familiar|1728|1714|1705|1705|9|1614|12|145|125|0|
|7612|packet|omitted|576|574|568|568|6|533|3|36|53|0|
|7612|sequence|familiar|1728|1703|1682|1682|21|1515|11|144|129|0|
|7612|sequence|omitted|576|569|560|560|9|502|3|37|53|0|
|7613|packet|familiar|1728|1728|1728|1728|0|1728|0|144|129|0|
|7613|packet|omitted|576|576|576|576|0|576|0|38|53|0|
|7613|sequence|familiar|1728|128|151|13|115|0|151|136|141|0|
|7613|sequence|omitted|576|56|45|4|52|0|47|54|56|0|
|7614|packet|familiar|1728|1728|1728|1728|0|1728|0|144|129|0|
|7614|packet|omitted|576|576|576|576|0|576|0|38|53|0|
|7614|sequence|familiar|1728|1451|1223|1222|229|388|28|134|125|0|
|7614|sequence|omitted|576|475|400|400|75|129|9|39|50|0|

## Compute and retention

Each row below covers the whole block. New counts fresh groups
absent at initialization and retained at both final readings.
Seconds include setup, split verification and rollback, training,
probes and saving. New/s divides by runner elapsed time. Charged/s
also charges the whole archive timer, which can overlap writing.
Idle waiting for a slot is excluded. Compare elapsed times and
the number of exposures separately.

|Seed|Arm|New|Setup|Split|Train|Probe|Save|Elapsed|Archive|New/s|Charged/s|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|1108|8.872|10.047|225.468|123.881|4.402|372.793|9.721|2.972|2.897|
|7612|sequence|501|8.976|10.054|164.025|117.465|10.127|310.801|15.724|1.612|1.534|
|7613|packet|1152|9.148|9.740|225.284|124.530|4.372|373.193|10.522|3.087|3.002|
|7613|sequence|0|9.078|9.885|165.976|117.772|9.552|312.384|16.928|0.000|0.000|
|7614|packet|1152|9.060|9.896|228.335|124.640|9.928|381.982|17.031|3.016|2.887|
|7614|sequence|384|8.890|10.141|165.145|117.478|9.844|311.618|15.825|1.232|1.173|

### Gains and losses by interval

Kept, Lost and New compare each fresh reading with the immediately
preceding one. Answer loss averages practice symbol and stop
cross-entropy within the interval. Training and elapsed seconds
are cumulative at the end of each probe.

|Seed|Arm|Step|Kept|Lost|New|Answer loss|Train s|Elapsed s|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|packet|96|0|0|0|1.5472|1.83|36.01|
|7612|packet|288|0|0|0|1.2914|5.34|47.20|
|7612|packet|576|0|0|0|1.2738|10.63|60.26|
|7612|packet|1152|0|0|217|0.7862|20.92|78.37|
|7612|packet|1728|203|14|617|0.2180|31.24|96.45|
|7612|packet|2304|479|341|185|0.1452|41.67|114.65|
|7612|packet|3072|660|4|482|0.0518|56.09|136.84|
|7612|packet|4608|1133|9|10|0.0244|84.17|172.78|
|7612|packet|6144|1143|0|9|0.0172|112.27|208.67|
|7612|packet|9216|1152|0|0|0.0137|169.11|273.29|
|7612|packet|12288|1108|44|0|0.0029|225.47|368.29|
|7612|sequence|96|0|0|0|1.5321|1.36|34.90|
|7612|sequence|288|0|0|0|1.2902|4.06|44.84|
|7612|sequence|576|0|0|0|1.2744|7.78|55.93|
|7612|sequence|1152|0|0|0|1.2668|15.54|71.10|
|7612|sequence|1728|0|0|0|1.2585|23.06|85.96|
|7612|sequence|2304|0|0|0|1.2553|30.64|100.90|
|7612|sequence|3072|0|0|0|1.2549|40.93|118.58|
|7612|sequence|4608|0|0|0|1.2543|61.75|146.88|
|7612|sequence|6144|0|0|0|1.2502|82.57|175.11|
|7612|sequence|9216|0|0|550|0.7278|123.36|223.31|
|7612|sequence|12288|501|49|573|0.0882|164.03|300.58|
|7613|packet|96|0|0|0|1.5252|1.89|36.21|
|7613|packet|288|0|0|0|1.2976|5.42|47.49|
|7613|packet|576|0|0|3|1.1758|10.59|60.52|
|7613|packet|1152|0|3|501|0.6357|20.92|78.73|
|7613|packet|1728|377|124|516|0.1581|31.33|96.95|
|7613|packet|2304|868|25|255|0.0626|41.85|115.27|
|7613|packet|3072|1123|0|29|0.0528|55.98|137.22|
|7613|packet|4608|1152|0|0|0.0000|84.08|173.23|
|7613|packet|6144|1100|52|0|0.0219|112.37|209.33|
|7613|packet|9216|1100|0|52|0.0145|168.65|273.41|
|7613|packet|12288|1152|0|0|0.0137|225.28|368.72|
|7613|sequence|96|0|0|0|1.4703|1.43|34.91|
|7613|sequence|288|0|0|0|1.2888|4.16|44.90|
|7613|sequence|576|0|0|0|1.2751|7.90|56.04|
|7613|sequence|1152|0|0|0|1.2657|15.37|70.94|
|7613|sequence|1728|0|0|0|1.2598|22.82|85.78|
|7613|sequence|2304|0|0|0|1.2597|30.39|100.74|
|7613|sequence|3072|0|0|0|1.2561|40.73|118.48|
|7613|sequence|4608|0|0|0|1.2492|61.43|146.65|
|7613|sequence|6144|0|0|0|1.2459|82.33|174.96|
|7613|sequence|9216|0|0|0|1.2391|123.89|223.94|
|7613|sequence|12288|0|0|0|1.2303|165.98|302.73|
|7614|packet|96|0|0|0|1.5217|1.90|36.32|
|7614|packet|288|0|0|0|1.2934|5.55|47.74|
|7614|packet|576|0|0|0|1.2756|10.87|60.92|
|7614|packet|1152|0|0|71|0.8253|21.45|79.40|
|7614|packet|1728|65|6|914|0.2009|32.14|97.90|
|7614|packet|2304|814|165|165|0.0538|42.94|116.52|
|7614|packet|3072|927|52|162|0.1072|57.33|138.74|
|7614|packet|4608|1089|0|63|0.0064|85.58|174.90|
|7614|packet|6144|1152|0|0|0.0088|114.09|211.21|
|7614|packet|9216|1152|0|0|0.0089|171.64|276.55|
|7614|packet|12288|1152|0|0|0.0000|228.33|371.95|
|7614|sequence|96|0|0|0|1.5026|1.36|34.84|
|7614|sequence|288|0|0|0|1.2881|3.91|44.61|
|7614|sequence|576|0|0|0|1.2751|7.60|55.66|
|7614|sequence|1152|0|0|0|1.2649|15.12|70.56|
|7614|sequence|1728|0|0|0|1.2569|22.96|85.76|
|7614|sequence|2304|0|0|0|1.2559|30.92|101.06|
|7614|sequence|3072|0|0|0|1.2544|41.34|118.88|
|7614|sequence|4608|0|0|0|1.2547|62.33|147.32|
|7614|sequence|6144|0|0|0|1.2510|82.70|175.09|
|7614|sequence|9216|0|0|822|0.6463|123.63|223.44|
|7614|sequence|12288|384|438|139|0.1933|165.15|301.68|

## Reproduction and limits

This comparison supports using the packet reader for retained
single lookups under this training recipe. Initialization and
exposure match within seed. Elapsed time and practice fit
differ, and runs were sequential with packet first. Three
seed pairs on the same tables cannot separate all effects of
architecture, optimization and supervision. The edits test
behavioral dependence. They do not show which internal state
caused the answer. The [later packet results](STAGED.md)
also show that a learned single read can be lost during
composition practice. The direct and interleaved schedules
are needed to judge the value of staging.

Use the [first-block instructions](../../SUBSTEPS.md#first-block-reproduction)
at `b5526e1` for each seed and both architectures. The
[generator](../../../../../sss/suites/ascii_school/reader_substeps.py),
[oracle](../../../../../sss/suites/ascii_school/reader_compose.py),
[free scorer](../../../../../sss_integration/reader_substeps_eval.py)
and [training objective](../../../../../sss_integration/reader_address.py)
are shared. The earlier [interrupted packet attempt](../../SUBSTEPS.md#implementation-and-the-original-7612-failure)
remains separate. Neither Level 0 nor the general text session
lesson is supported by this specialist. The blind bank stayed sealed.

[Packet measurements](README.md) ·
[Sequence 7612](public-7612-sequence-staged.json) ·
[Sequence 7613](public-7613-sequence-staged.json) ·
[Sequence 7614](public-7614-sequence-staged.json) ·
[Paired intersections](value-overlap.json)

The [overlap reducer](../../../../../tools/residual/reader_substeps_overlap.py)
checks each step file against the run, aligns by seed and panel
and retains only aggregate intersection counts and descriptive
statistics. Rebuilding those counts requires private histories.
The [report](../../../../../tools/residual/reader_substeps_paired.py)
checks the published counts against both aggregate histories.
From the repository root, run

```sh
python -BS -m tools.residual.reader_substeps_paired
python -BS -m tools.residual.reader_substeps_chart
python -BS -m unittest sss_tests.test_reader_substep_overlap sss_tests.test_reader_substep_summary
```

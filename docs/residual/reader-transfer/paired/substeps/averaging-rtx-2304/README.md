# Which corrections survive a change of view?

[Design and replay](../AVERAGING-STUDY.md) · [Original proposal](../../../UPDATE-AVERAGING.md)

6 of six 30,451,712-parameter forks. Each child starts at step 24,576 and processes 55,296 presentations in 2,304 updates. Each seed is one independent parent. Three synchronized replicas form one update.

![Practice, fresh answers and strict BA retention by update rule](progress.svg)

Mean update in the plot is mean delta in the tables. It averages three separate AdamW changes. Mean gradient averages three clipped gradients before one AdamW step.

## Primary comparison

Count BA groups solved under all six views at **both** 1,728 and 2,304 new updates on fresh tables, out of 576. BA never enters practice. Difference equals mean-delta count minus mean-gradient count. Compare only complete pairs. These exploratory results cannot establish equivalence.

|Parent|Mean gradient|Mean delta|Difference|
|---:|---:|---:|---:|
|7612|0|0|+0|
|7613|0|0|+0|
|7614|2|0|-2|

## What was retained?

Each entry counts successes at both final readings. Single, destination ID and next key require five views per question out of 1,152. Familiar originals and six-view groups are out of 1,728. A familiar group can contain a BA edit. The two BA columns use the same 576 requests as above. Named requires both the original answer and a separately renamed equivalent. All require a stop.

|Seed|Rule|Single|ID|Next key|Familiar original|Familiar group|BA original|BA named|
|---:|---|---:|---:|---:|---:|---:|---:|---:|
|7612|[mean_delta](7612-mean_delta.json)|0|0|0|109|0|13|0|
|7612|[mean_gradient](7612-mean_gradient.json)|0|0|0|443|0|20|1|
|7613|[mean_delta](7613-mean_delta.json)|0|0|0|55|0|5|0|
|7613|[mean_gradient](7613-mean_gradient.json)|0|0|0|33|0|6|0|
|7614|[mean_delta](7614-mean_delta.json)|0|0|0|1608|416|0|0|
|7614|[mean_gradient](7614-mean_gradient.json)|0|0|0|1690|555|53|4|

## How much new learning per training second?

Count strict fresh groups missed before training on this device and solved at both final readings. For each panel, B groups passed at entry and K passed at both readings out of N. Their overlap is unknown from these totals. The new count lies between max(0, K − B) and min(K, N − B). A single value means both limits coincide. The limits describe possible counts. They do not quantify sampling uncertainty.

Each rate divides the new count by all 2,304 updates’ training seconds, including synchronization in training. Evaluation, proof and saving are excluded. Timing on a shared desktop can vary. Independent timing replications would be needed for a speed ranking.

|Seed|Rule|Program|N|Entry|Kept|New|Train s|New/s|
|---:|---|---|---:|---:|---:|---:|---:|---:|
|7612|mean_delta|Familiar|1728|0|0|0|362.34|0.0000|
|7612|mean_delta|BA|576|0|0|0|362.34|0.0000|
|7612|mean_gradient|Familiar|1728|0|0|0|336.79|0.0000|
|7612|mean_gradient|BA|576|0|0|0|336.79|0.0000|
|7613|mean_delta|Familiar|1728|0|0|0|381.59|0.0000|
|7613|mean_delta|BA|576|0|0|0|381.59|0.0000|
|7613|mean_gradient|Familiar|1728|0|0|0|366.35|0.0000|
|7613|mean_gradient|BA|576|0|0|0|366.35|0.0000|
|7614|mean_delta|Familiar|1728|0|416|416|373.00|1.1153|
|7614|mean_delta|BA|576|0|0|0|373.00|0.0000|
|7614|mean_gradient|Familiar|1728|0|555|555|349.55|1.5878|
|7614|mean_gradient|BA|576|0|2|2|349.55|0.0057|

## Development trajectory

Familiar originals count 2,304 practice and 1,728 fresh questions. BA original and BA group count 576 fresh questions. New and lost describe changes since the previous reading on the full BA group. NLL measures mean negative log probability in nats of the correct first BA symbol.

|Seed|Rule|New steps|Practice|Fresh|BA original|BA group|New|Lost|NLL|Train s|Eval s|
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|mean_delta|0|213|126|54|0|—|—|16.9442|0.00|96.21|
|7612|mean_delta|576|193|144|50|0|0|0|2.5187|93.04|189.36|
|7612|mean_delta|1152|219|149|44|0|0|0|2.5078|176.58|283.27|
|7612|mean_delta|1728|273|194|58|0|0|0|2.5012|271.72|374.50|
|7612|mean_delta|2304|1026|678|56|0|0|0|2.8139|362.34|464.54|
|7612|mean_gradient|0|213|126|54|0|—|—|16.9442|0.00|79.20|
|7612|mean_gradient|576|192|144|48|0|0|0|2.5192|76.74|169.05|
|7612|mean_gradient|1152|189|142|48|0|0|0|2.5047|164.80|268.29|
|7612|mean_gradient|1728|736|531|68|0|0|0|2.6215|249.93|375.01|
|7612|mean_gradient|2304|1346|987|55|0|0|0|4.4519|336.79|488.26|
|7613|mean_delta|0|209|130|52|0|—|—|20.5548|0.00|85.19|
|7613|mean_delta|576|227|145|50|0|0|0|2.4988|100.03|170.53|
|7613|mean_delta|1152|228|141|43|0|0|0|2.5083|193.48|257.98|
|7613|mean_delta|1728|253|135|40|0|0|0|2.5145|285.54|345.53|
|7613|mean_delta|2304|644|391|38|0|0|0|2.6538|381.59|433.67|
|7613|mean_gradient|0|209|130|52|0|—|—|20.5548|0.00|86.11|
|7613|mean_gradient|576|201|158|50|0|0|0|2.4988|87.75|172.11|
|7613|mean_gradient|1152|196|146|49|0|0|0|2.5134|170.15|266.14|
|7613|mean_gradient|1728|224|147|44|0|0|0|2.5115|283.07|369.99|
|7613|mean_gradient|2304|270|169|37|0|0|0|2.5246|366.35|478.70|
|7614|mean_delta|0|206|134|53|0|—|—|23.6278|0.00|82.87|
|7614|mean_delta|576|338|230|41|0|0|0|2.5803|97.35|168.89|
|7614|mean_delta|1152|1996|1474|13|0|0|0|9.3398|192.01|257.96|
|7614|mean_delta|1728|2167|1618|4|0|0|0|12.3197|278.15|348.31|
|7614|mean_delta|2304|2246|1666|0|0|0|0|14.5586|373.00|438.14|
|7614|mean_gradient|0|206|134|53|0|—|—|23.6278|0.00|104.43|
|7614|mean_gradient|576|217|137|49|0|0|0|2.5585|86.98|211.54|
|7614|mean_gradient|1152|2067|1516|89|5|5|0|5.7150|172.57|302.93|
|7614|mean_gradient|1728|2254|1691|73|6|6|5|10.4434|261.14|392.45|
|7614|mean_gradient|2304|2304|1727|98|10|8|4|12.4122|349.55|479.91|

## What happens to the skills learned before the fork?

This breakdown was added after the first 576-update reading. It changes no training or decisions. A cell shows originals / strict groups out of 1,152 on fresh tables. Strict requires all five views. Value asks for a payload, ID asks for the destination, and next key asks for the payload expressed as a lookup key. Gains and losses track strict value groups since the preceding reading on the same device.

|Seed|Rule|Updates|Value|ID|Next key|Value gained|Value lost|
|---:|---|---:|---:|---:|---:|---:|---:|
|7612|mean_delta|0|1137 / 1081|590 / 140|1129 / 1064|—|—|
|7612|mean_delta|576|99 / 0|67 / 0|0 / 0|0|1081|
|7612|mean_delta|1152|119 / 0|1 / 0|0 / 0|0|0|
|7612|mean_delta|1728|202 / 1|5 / 0|0 / 0|1|0|
|7612|mean_delta|2304|111 / 0|18 / 0|0 / 0|0|1|
|7612|mean_gradient|0|1137 / 1081|590 / 140|1129 / 1064|—|—|
|7612|mean_gradient|576|96 / 0|2 / 0|0 / 0|0|1081|
|7612|mean_gradient|1152|142 / 0|0 / 0|0 / 0|0|0|
|7612|mean_gradient|1728|106 / 0|19 / 0|0 / 0|0|0|
|7612|mean_gradient|2304|59 / 0|25 / 0|0 / 0|0|0|
|7613|mean_delta|0|1150 / 1140|1150 / 1142|1151 / 1144|—|—|
|7613|mean_delta|576|103 / 0|0 / 0|0 / 0|0|1140|
|7613|mean_delta|1152|101 / 0|0 / 0|0 / 0|0|0|
|7613|mean_delta|1728|193 / 0|0 / 0|0 / 0|0|0|
|7613|mean_delta|2304|154 / 0|2 / 0|0 / 0|0|0|
|7613|mean_gradient|0|1150 / 1140|1150 / 1142|1151 / 1144|—|—|
|7613|mean_gradient|576|108 / 0|0 / 0|0 / 0|0|1140|
|7613|mean_gradient|1152|96 / 0|0 / 0|0 / 0|0|0|
|7613|mean_gradient|1728|127 / 0|0 / 0|0 / 0|0|0|
|7613|mean_gradient|2304|157 / 0|0 / 0|0 / 0|0|0|
|7614|mean_delta|0|1149 / 1142|1122 / 1025|1145 / 1125|—|—|
|7614|mean_delta|576|170 / 3|81 / 0|0 / 0|0|1139|
|7614|mean_delta|1152|55 / 0|81 / 0|8 / 0|0|3|
|7614|mean_delta|1728|77 / 0|105 / 0|2 / 0|0|0|
|7614|mean_delta|2304|76 / 0|93 / 0|1 / 0|0|0|
|7614|mean_gradient|0|1149 / 1142|1122 / 1025|1145 / 1125|—|—|
|7614|mean_gradient|576|160 / 0|3 / 0|1 / 0|0|1142|
|7614|mean_gradient|1152|137 / 0|18 / 0|12 / 0|0|0|
|7614|mean_gradient|1728|158 / 0|9 / 0|2 / 0|0|0|
|7614|mean_gradient|2304|155 / 0|3 / 0|0 / 0|0|0|

## Do both answers survive the edit?

Each entry counts original requests answered correctly with a stop at the last reading. Order, key and rename require a correct response to both original and edited versions. A key change requires a different answer. An order change keeps the target fixed. Renaming consistently changes the alphabet of the whole table and question. The rename probe is additional to the original six-view test. These columns overlap.

|Seed|Rule|Program|N|Original|Order|Key|Rename|All six|
|---:|---|---|---:|---:|---:|---:|---:|---:|
|7612|mean_delta|Familiar|1728|678|568|260|277|4|
|7612|mean_delta|BA|576|56|48|5|5|0|
|7612|mean_gradient|Familiar|1728|987|911|576|584|49|
|7612|mean_gradient|BA|576|55|50|6|5|0|
|7613|mean_delta|Familiar|1728|391|312|77|91|0|
|7613|mean_delta|BA|576|38|27|1|2|0|
|7613|mean_gradient|Familiar|1728|169|140|16|16|0|
|7613|mean_gradient|BA|576|37|26|3|4|0|
|7614|mean_delta|Familiar|1728|1666|1656|1609|1642|478|
|7614|mean_delta|BA|576|0|0|0|0|0|
|7614|mean_gradient|Familiar|1728|1727|1725|1726|1725|687|
|7614|mean_gradient|BA|576|98|89|11|17|10|

## Device transfer and costs

Old and new use the same saved weights, before any new updates. Changes count fresh strict groups gained or lost when replaying on the new runtime. Hosts differ in both hardware and software.

|Parent|Rule|Skill|Old exact|New exact|Old strict|New strict|Gained|Lost|
|---:|---|---|---:|---:|---:|---:|---:|---:|
|7612|mean_delta|26|1137|1137|1081|1081|0|0|
|7612|mean_delta|29|590|590|140|140|0|0|
|7612|mean_delta|30|1129|1129|1064|1064|0|0|
|7612|mean_delta|familiar|126|126|0|0|0|0|
|7612|mean_delta|omitted|54|54|0|0|0|0|
|7612|mean_gradient|26|1137|1137|1081|1081|0|0|
|7612|mean_gradient|29|590|590|140|140|0|0|
|7612|mean_gradient|30|1129|1129|1064|1064|0|0|
|7612|mean_gradient|familiar|126|126|0|0|0|0|
|7612|mean_gradient|omitted|54|54|0|0|0|0|
|7613|mean_delta|26|1150|1150|1140|1140|0|0|
|7613|mean_delta|29|1150|1150|1142|1142|0|0|
|7613|mean_delta|30|1151|1151|1144|1144|0|0|
|7613|mean_delta|familiar|130|130|0|0|0|0|
|7613|mean_delta|omitted|52|52|0|0|0|0|
|7613|mean_gradient|26|1150|1150|1140|1140|0|0|
|7613|mean_gradient|29|1150|1150|1142|1142|0|0|
|7613|mean_gradient|30|1151|1151|1144|1144|0|0|
|7613|mean_gradient|familiar|130|130|0|0|0|0|
|7613|mean_gradient|omitted|52|52|0|0|0|0|
|7614|mean_delta|26|1149|1149|1142|1142|0|0|
|7614|mean_delta|29|1122|1122|1025|1025|0|0|
|7614|mean_delta|30|1145|1145|1125|1125|0|0|
|7614|mean_delta|familiar|134|134|0|0|0|0|
|7614|mean_delta|omitted|53|53|0|0|0|0|
|7614|mean_gradient|26|1149|1149|1142|1142|0|0|
|7614|mean_gradient|29|1122|1122|1025|1025|0|0|
|7614|mean_gradient|30|1145|1145|1125|1125|0|0|
|7614|mean_gradient|familiar|134|134|0|0|0|0|
|7614|mean_gradient|omitted|53|53|0|0|0|0|

Training speed uses 24 presentations per update. Clipped counts each view separately across 6,912 gradient norms. Setup includes input construction. Proof includes the same-view and exact restart checks. Save includes local readbacks. Peak measures allocated device memory at sampled boundaries. Archive time is excluded.

|Seed|Rule|Presentations/s|Clipped|Setup s|Proof s|Saves s|Peak MiB|Final file MiB|
|---:|---|---:|---:|---:|---:|---:|---:|---:|
|7612|mean_delta|152.6|6912|4.7|21.6|12.0|1754.1|813.5|
|7612|mean_gradient|164.2|6912|3.7|12.8|5.2|1749.0|348.8|
|7613|mean_delta|144.9|6912|5.8|21.9|11.0|1754.1|813.5|
|7613|mean_gradient|150.9|6912|5.8|14.8|5.5|1749.0|348.8|
|7614|mean_delta|148.2|5502|4.2|20.2|13.3|1754.1|813.5|
|7614|mean_gradient|158.2|4207|4.5|14.8|5.5|1749.0|348.8|

See each linked record for verification digests, runtime versions, separate clipping counts, validation scores and remaining transitions.

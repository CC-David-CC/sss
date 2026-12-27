# Elapsed cost of the two field budgets

**The extra 24,576 field updates per seed added 1,095 retained
fresh field groups across three seeds in 13,227 seconds.** The
three readers shared the machine. Count each reader's successes
separately and charge the time interval once. Repeated tables and
readers do not make these independent estimates.

The [original field results](P4-49152.md) count correct selection
under both prompts and their edits on 1,072 fresh conflicts per
seed. Retained means a group passed at the last two readings
3,072 updates apart. No conflicts passed before field practice.
The first two lines give cumulative yield since the end of
single-read practice. The last gives the **net increase** between
the two retained sets, with losses subtracted. These rows overlap.

|Start|End|Seconds|7612|7613|7614|Total|Groups/s|
|---:|---:|---:|---:|---:|---:|---:|---:|
|12288|24576|6437|436|807|857|2100|0.32624|
|12288|49152|19664|1052|1072|1071|3195|0.16248|
|24576|49152|13227|616|265|214|1095|0.08279|

The slower incremental rate coincides with less room to improve.
It cannot establish how much field practice helps [composition](../../SUBSTEPS-FIELD-SWITCH.md).
Both forks inherit the first 9,159 seconds of this continuation.
The late fork also inherits 13,227 seconds of further field practice.
The actual cost of generating these parents is **22,386 seconds**
from the first continuation launch through the last archive receipt.
The original 2,304-update models already existed at the start.
No cost for creating them is included here.

## Where the time went

Times are whole seconds on one host. Each seed runs from its
logged start through the recorded write of the local acknowledgement
after verified archive readback. Wave runs from the earliest start
to the latest acknowledgement in the successful cohort. Gap counts
all intervening time since the preceding cohort. The cumulative
clock includes the [failed initial transfer](P4.md) before 12,288,
the three [interrupted runs](P4-30720.md) before the successful
30,720 cohort, setup gaps, independent CPU checks and waits between
jobs. The individual cost of each failed attempt is unknown.
No failed attempt contributes a successful update or score.

|End|Gap|7612|7613|7614|Wave|Cumulative|
|---:|---:|---:|---:|---:|---:|---:|
|6144|0|908|913|926|1089|1089|
|12288|56|1450|1448|1489|1577|2722|
|15360|403|1398|1407|1410|1485|4610|
|18432|36|1359|1360|1366|1448|6094|
|21504|22|1368|1376|1418|1500|7616|
|24576|24|1429|1425|1420|1519|9159|
|27648|29|1347|1373|1375|1481|10669|
|30720|778|1375|1370|1416|1540|12987|
|33792|26|1392|1396|1454|1620|14633|
|36864|23|1366|1363|1375|1481|16137|
|39936|26|1374|1402|1409|1508|17671|
|43008|30|1356|1380|1380|1491|19192|
|46080|107|1363|1366|1393|1493|20792|
|49152|117|1364|1378|1389|1477|22386|

|Start|End|Seed|Positions|Train|Probes|Run|Archive|
|---:|---:|---:|---:|---:|---:|---:|---:|
|2304|12288|7612|7987200|1119.19|982.38|2194.28|75|
|2304|12288|7613|7987200|1163.79|983.68|2238.75|71|
|2304|12288|7614|7987200|1220.00|983.46|2294.63|70|
|12288|24576|7612|9830400|1445.49|3564.76|5196.60|154|
|12288|24576|7613|9830400|1440.30|3567.83|5192.96|155|
|12288|24576|7614|9830400|1523.35|3569.44|5283.15|152|
|24576|49152|7612|19660800|2803.50|7129.25|10407.44|335|
|24576|49152|7613|19660800|2823.27|7136.56|10442.01|336|
|24576|49152|7614|19660800|3012.22|7136.43|10598.09|377|

The second table breaks down successful runs by stage. Train
includes the measured optimizer updates. Probes include boundary
replay and later evaluation. Run includes both, startup,
restoration, restart checks and checkpoint creation. Archive is
the separate receiver clock. Concurrent seeds overlap in time.
During the extra field stage, evaluation and boundary replay
accounted for 68% of the sum of successful runner seconds.
These are instrumented research timings. A less frequent test
schedule could change both overhead and the observed retention
curve.

## Checks and reproduction

[Timing receipts](p4-prefix-clock.json) ·
[Audit](../../../../../tools/residual/reader_substeps_prefix_clock.py) ·
[Tests](../../../../../sss_tests/test_reader_substep_prefix_clock.py) ·
[Single reads](P4.md) · [Fields](../../SUBSTEPS-FIELDS.md)

For each wave the records contain its three archive hashes and
four offsets per seed in seed order. The offsets mark the logged
start, readiness of the held checkpoint, completion of the CPU
aggregate check and archive acknowledgement. All share the first
start as zero. Reproduce these observations only on the original
files with their timestamps intact. A copied file's modification
time may have changed. The public replay verifies archive identities,
event order, durations against the runner and receiver clocks, and
agreement with retained counts. It cannot independently recover the
original timestamps.

Pass the fourteen original successful wave directories in the order
shown above for a private reduction. The default command uses only
the public receipts.

```sh
python -BS -m tools.residual.reader_substeps_prefix_clock --sources "${WAVES[@]}"
python -BS -m tools.residual.reader_substeps_prefix_clock
python -BS -m unittest sss_tests.test_reader_substep_prefix_clock
```

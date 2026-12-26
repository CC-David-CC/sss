# Reusing 22 of 24 records after a request change

**Repeat answered 768/768 calls correctly after updating two records.**
Updating just the current record gave 247. At the stricter family
level the difference was 48/48 versus zero. Route reached 43/48
against 47/48 for full computation, missing the registered threshold
of 44. Neither other reader could solve a family even with a complete
new forward.

[Design and reproduction](../CACHE.md) · [All outcomes](cache1.json) ·
[Generator at ba08ed4](../../../../sss/suites/ascii_school/reader_cache.py) ·
[Oracle](../../../../sss/suites/ascii_school/reader_crossing.py) ·
[Sparse computation](../../../../sss_integration/reader_cache.py) ·
[Runner at ba08ed4](../../../../sss_integration/reader_cache_run.py) ·
[Audit at 000a5c0](../../../../tools/residual/reader_cache.py) ·
[Tests](../../../../sss_tests/test_reader_cache_audit.py)

## The type of change mattered

Each reader started with the previous request's projected keys and
values for one fixed table. A two-block lookup selected the current
record. The previous lookup supplied the other address. Pair rewrote
both isolated records with the new header, then performed the neural
read through stop. Neither record was chosen using the answer.
A strict family includes all 16 responses, crossing requests with
recodings and row orders. Each per-request column counts 384 calls.

| Intervention | Repeat key | Repeat relation | Strict /48 | Route key | Route relation | Strict /48 |
|---|---:|---:|---:|---:|---:|---:|
|Full recomputation|384|384|48|383|383|47|
|Pair|384|384|48|374|383|43|
|Scan addresses|384|384|48|374|383|43|
|Both payloads and all fresh keys|384|384|48|383|382|46|
|Current only|153|94|0|162|141|0|
|Current and erase previous payload|304|384|16|260|267|0|
|Offset previous address|156|94|0|162|139|0|
|Shift both|10|5|0|4|4|0|
|Only projected keys|358|0|0|347|125|0|
|Only projected values|2|384|0|0|32|0|
|Stale or old-header rewrite|0|0|0|0|0|0|

On Repeat, refreshing **only keys** preserved most changed-key
answers and none of the changed-relation answers. Refreshing
**only values** reversed the pattern. Route also benefited from
key updates on changed keys, but value updates alone solved only
32 relation calls. The component difference is exploratory. It
cannot establish a universal division of labor. A query key is
an input token. A projected key is an internal attention vector.

On Repeat the paired strict gain over each of Stale, Shift, Sham,
Single and Offset was 48 [48, 48]. Pair retained all 16 Erase
successes and gained 32 [25, 38]. It tied Full, Scan pair and
Fresh keys on all families. Unlike [the earlier erasure
intervention](ERASURE.md), this one left the other keys stale
and used new tables. A direct comparison across those panels
cannot isolate the effect of the keys. Route lost four families
against Full, −4 [−8, −1]. Its difference from Fresh keys was
−3 [−7, 1], with one gain and four losses. Scan addresses did
not help. Intervals resample 48 families with fixed readers.

## Paired edits and controls

Cells give both correct / changed response. There are 192 key
pairs, 192 relation pairs, 384 recodings and 384 order pairs.
Only order should preserve the response. Margin averages true
symbol logit minus the best competing logit.

| Reader and update | Key | Relation | Recoding | Order | Margin |
|---|---:|---:|---:|---:|---:|
|Repeat Pair|192/192|192/192|384/384|384/0|19.26|
|Repeat Single|1/9|1/6|86/374|94/94|−5.06|
|Repeat Erase|112/189|192/192|332/365|330/36|13.09|
|Repeat keys|166/191|0/192|166/382|176/6|−3.91|
|Repeat values|0/190|192/192|192/382|193/3|0.39|
|Route Pair|182/192|191/192|375/384|377/4|9.54|
|Route Full|191/192|191/192|382/384|382/2|9.73|

Every independent scan solved 48 families. Blind, own-table,
diagonal, shifted and constant controls all solved zero. There
were no location collisions. Repeat, Route and New selected both
addresses correctly on 768 calls. Baseline did so on 764. New
answered 58 with Pair and 58 with Full. Baseline answered 58
and 62 respectively. Accurate addresses did not guarantee use.
Frozen checkpoint and weight identities matched on exit. Both
cache replays, ordinary ordering and old-header writes reproduced
the expected symbols and stops on every reader. The largest
absolute logit difference was below 0.000014.

## Work and time

On two CPU threads per reader at batch eight, the following times
in seconds cover all 768 calls. Setup includes a previous free
forward and its selector. Pair includes only the next three
columns. Free is complete ordinary generation on a fresh header.
Total includes table checks, all interventions and comparisons.

| Reader | Setup | Locate | Write | Read | Pair | Free | Total |
|---|---:|---:|---:|---:|---:|---:|---:|
|Repeat|83.20|8.85|4.52|3.30|16.66|75.68|633.60|
|Route|79.08|8.62|4.50|3.26|16.38|71.56|609.54|
|Baseline|86.54|10.21|4.65|3.43|18.29|80.48|631.14|
|New|86.54|10.08|4.79|3.43|18.31|77.33|642.93|

A cache uses 786,432 bytes plus location scores and input storage.
One update projected 310 positions across layers against 1,592
for the ordinary decoder, which also reprocesses the table for
stop. The reference bank read alone took 3.33 s on Repeat,
excluding its construction. This externally scheduled single
change leaves accumulated errors, learned scheduling and GPU
speed open.

```sh
python -BS -m tools.residual.reader_cache docs/residual/reader-transfer/paired/cache1.json
python -BS -m unittest sss_tests.test_reader_cache sss_tests.test_reader_cache_audit
python -B -m unittest sss_integration.test_reader_cache sss_integration.test_reader_cache_run
```

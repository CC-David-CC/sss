# Changing the request 16 times on the same table

**One of four frozen readers passed the two-record reuse test.**
Repeat answered 6,144/6,144 requests, including stop, while rewriting
only the predicted current and previous records. Updating just the
current record gave 1,036 correct. Moving only the previous address
gave 1,121. Full recomputation also answered every request. This
extends the [single switch](CACHE.md) to a changing cache with an
externally chosen update rule. The reader never had to learn when
to use that rule.

[Design and commands](../STREAM.md) · [Measurements](history1.json) ·
[Generator at 83aa919](../../../../sss/suites/ascii_school/reader_stream.py) ·
[Oracle and execution at 83aa919](../../../../sss_integration/reader_stream.py) ·
[Audit at 9218904](../../../../tools/residual/reader_stream.py) ·
[Outcome tests](../../../../sss_tests/test_reader_stream_audit.py)

## What persisted

Each of 48 new development tables had eight parallel versions.
A block required correct generation on all eight versions of four
successive requests. Retention required both final blocks. An episode
required all four blocks. Loss and gain compare block three with four.
Each arm used the same eight starting calls per table, excluded from
the 6,144 subsequent answers. Pair inherited the changed cache at
each step. Clean restarted from the ordinary forward for the preceding
request, then made the same two writes. Full recomputed each response.

| Reader and method | Correct | Blocks 1, 2, 3, 4 | Retained | Lost | Gained | Episodes |
|---|---:|---|---:|---:|---:|---:|
|Repeat Pair|6,144|48, 48, 48, 48|48|0|0|48|
|Repeat Clean|6,144|48, 48, 48, 48|48|0|0|48|
|Repeat Full|6,144|48, 48, 48, 48|48|0|0|48|
|Route Pair|6,063|41, 46, 43, 40|38|5|2|37|
|Route Clean|6,039|37, 38, 35, 32|22|13|10|16|
|Route Full|6,140|47, 48, 48, 47|47|1|0|46|
|Baseline Pair|478|0, 0, 0, 0|0|0|0|0|
|Baseline Full|488|0, 0, 0, 0|0|0|0|0|
|New Pair and Full, each|540|0, 0, 0, 0|0|0|0|0|

None of the four alternatives below retained a single table.
Single rewrites only the current record. Erase also clears the
previous value. Shift moves both addresses. Offset moves just the
previous one. Counts include generation through stop.

| Reader | Single | Erase | Shift | Offset |
|---|---:|---:|---:|---:|
|Repeat|1,036|3,032|1,207|1,121|
|Route|991|2,029|1,287|1,037|
|Baseline|535|513|490|511|
|New|540|432|540|540|

Repeat exceeded each alternative by 48 retained tables, with all
2,000 paired whole-table resamples giving 48. Route exceeded each
by 38 [32, 43] but missed the required 44. Route Pair trailed Full
by 9 [4, 15]. Resetting the cache reduced retention on Route by
16 [10, 23]. All 22 tables Clean retained also passed Pair. This
runs against the predicted rescue from accumulated damage. A reset
changes many records together, so the comparison cannot identify
which earlier write helped. Neither failed reader qualified because
even Full retained zero tables.

## Finding both records was insufficient

Repeat, Route and New selected both records correctly on all 6,144
changes. Baseline did so on 6,116. New emitted one symbol throughout
Pair. Route disagreed with Full 77 times while Repeat matched it
throughout. Mean true-symbol margins for Pair versus Full were
19.604 versus 19.182 for Repeat and 9.527 versus 9.761 for Route.
The independent scan solved all 48 tables on every reader. Blind,
constant, shifted-table and previous-answer controls each retained
zero. Replaying the ordinary cache changed no symbol or stop and
never exceeded the tolerance on any reader.

Entries give both correct / changed output. History compares the
matched returns and their immediate predecessors across permutations
of the earlier requests. The key and relation columns are subsets
of adjacent transitions. Only order and history should be invariant.

| Pair reader | Adjacent /6,144 | Key /768 | Relation /768 | Payload /3,072 | Order /3,072 | History /1,536 |
|---|---:|---:|---:|---:|---:|---:|
|Repeat|6144/6144|768/768|768/768|3072/3072|3072/0|1536/0|
|Route|5985/6128|766/768|767/768|3013/3072|3011/53|1533/3|
|Baseline|15/2373|2/293|1/191|0/23|171/785|79/428|
|New|0/0|0/0|0/0|0/0|270/0|172/0|

At returns 4, 8, 12 and 16, Pair differed from Full on 768, 1,536,
2,304 and 3,072 projected records out of 9,216 on every reader
(maximum absolute component difference above 0.0001). This same
growth accompanied perfect answers, occasional errors and collapse.
The count alone does not diagnose useful memory.

## CPU cost

Times in seconds, FP32, two threads per reader, batch eight,
PyTorch 2.7.1+cu118 on CPU. Pair charges the shared lookup once
plus its writes and reads. Full includes the ordinary uncached
stop calculation. Each starts after setup. Replay is the separate
numerical check. All includes generation, validation, controls and
the other interventions.

| Reader | Setup | Lookup | Write | Read | Pair | Full | Replay | All |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|Repeat|39.34|69.62|36.47|26.39|132.48|557.30|28.15|1460.39|
|Route|38.83|68.91|35.98|25.98|130.87|556.26|27.64|1440.34|
|Baseline|39.15|70.27|36.40|26.85|133.53|556.74|28.40|1456.59|
|New|39.76|70.79|36.77|26.91|134.47|562.00|28.60|1475.50|

Repeat spent 4.21 times as long on Full as on Pair after setup.
Including setup, Pair retained 0.279 tables per second versus 0.080
for Full. The corresponding Route rates were 0.224 and 0.079, with
a loss of nine tables at equal exposure. Both failed readers scored
zero per second. Each sparse switch projected 310 positions across
layers against 1,592 for Full. These execution-specific timings
do not estimate GPU speed or separate the benefit of caching stop.
The frozen readers differ in training history. Replication across
seeds, adaptive scheduling and generalization beyond this request
distribution remain open.

```sh
python -BS -m tools.residual.reader_stream docs/residual/reader-transfer/paired/history1.json
python -BS -m unittest sss_tests.test_reader_stream sss_tests.test_reader_stream_audit
python -B -m unittest sss_integration.test_reader_stream
```

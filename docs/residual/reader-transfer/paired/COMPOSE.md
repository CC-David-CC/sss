# Both single-operation controls failed

On validation after 576 updates each model returned one constant response on all 5,760 views. Both had 96/1,152 correct originals and **zero strict groups**. Neither met the 90% learned-positive requirement. This blocks architectural claims from the two-operation screen at this budget. The six other cells remain separate tests of what goes wrong.

[Protocol and run commands](../COMPOSE.md) · [Aggregate readings](positives.jsonl) · [Audit](../../../../tools/residual/reader_compose.py) · [Tests](../../../../sss_tests/test_reader_compose_report.py)

## Validation originals

Each of 48 tables has 12 keys and two operations. A group includes the original, key change, relation change, row reordering and an alternate request to the same endpoint. Location counts are on originals at the last layer. Free answers require a correct symbol and stop.

| Model | Step | Free /1152 | Helper location /1152 | Top attention /1152 | Distinct replies across views |
|---|---:|---:|---:|---:|---:|
| Packet |0|0|33|29|2|
| Packet |96|97|213|46|2|
| Packet |288|96|1151|216|1|
| Packet |576|96|1152|194|1|
| Sequence |0|0|50|54|2|
| Sequence |96|96|48|47|1|
| Sequence |288|96|51|50|1|
| Sequence |576|96|48|47|1|

Both models got 128 of 1,536 practice originals at the endpoint. Both solved zero of 2,304 relevant pairs and 192 of 2,304 nuisance pairs on validation with no answer changes. The solver passed every group. Masking all inputs, moving each input to another table, using a constant and returning the key passed zero groups. First-only, last-only and reversing the instruction are valid solvers for one operation. Those checks become discriminating only on longer requests.

Neither gained, retained or lost a strict group between 288 and 576. The packet trace learned location without a useful free answer. The ordinary model also failed on location. This combination motivates the separate [credit intervention](../CREDIT.md). It does not establish that location has no value or that either model would fail at a longer budget.

| Model | Setup and restart s | Update s | Probe s | Total s | Peak allocated bytes |
|---|---:|---:|---:|---:|---:|
|Packet|6.80|63.37|288.04|358.23|1091498496|
|Sequence|6.71|49.55|256.07|312.34|1065103872|

Each run used one P4, seed 7610 and 460,800 training positions at revision `36b5a98`. The two initial model digests and order digests matched. Probe time includes waits inside the process. Total excludes launch, final output writes, external verification and archive. These instrumented single runs do not establish speed differences. Use the protocol commands for the two single cells, then run the reducer at this report revision.

```sh
python -BS -m tools.residual.reader_compose "$OUT/positives.jsonl" --positives --source "$ROOT"
python -BS -m tools.residual.reader_compose docs/residual/reader-transfer/paired/positives.jsonl --positives
python -BS -m unittest sss_tests.test_reader_compose_report sss_tests.test_reader_compose
```

## Completed two-operation comparison

[All eight trajectories, including the two unchanged controls](compose8.jsonl)

Seed 7610 omits BA in practice. All six two-operation cells failed every strict validation group at all four readings. Final practice strict was also zero in both strata for every learner. The table counts original whole answers at 576. Familiar programs are AA, AB and BB. The omitted program on validation requires both new content and new composition.

| Learner and row hints | Practice familiar /2304 | Practice BA /768 | Validation familiar /1728 | Validation BA /576 | Updates / probes / total s |
|---|---:|---:|---:|---:|---:|
|Packet off|192|64|144|48|90.8 / 561.3 / 659.5|
|Sequence off|192|64|144|48|49.5 / 508.7 / 566.1|
|Packet correct|187|64|142|49|63.8 / 501.7 / 573.0|
|Sequence correct|192|64|144|48|50.6 / 509.9 / 568.2|
|Packet shuffled|192|64|144|48|67.7 / 503.1 / 602.8|
|Sequence shuffled|192|64|144|48|51.0 / 510.5 / 569.4|

At 96 and 288 all six gave a single response within each validation stratum. At 576 the packet model with correct hints gave three distinct replies in each. On BA it flipped 322 of 1,728 relevant pairs and solved just two. It flipped 222 of 1,152 nuisance pairs and solved 77. The last helper selection matched the first and second required rows 14 and zero times on 576 BA originals, versus 633 and 155 on 1,728 familiar originals. The last top attention row matched neither target on any BA original. The other five models still gave one response per stratum. The change in diversity did not yield a complete answer group. Even familiar practice remained near the one-in-twelve constant score. These results cannot isolate failure to compose familiar skills.

The solver passed all 576 BA groups. Identity, constant, first-only, last-only, fixed program, blind and shifted-table controls passed zero. Reversing the program passed four. All strict validation gains, losses and retentions from 288 to 576 were zero. The two-operation packet and sequence runs peaked at 1,091,910,144 and 1,065,515,520 allocated bytes respectively. Each architecture pair shared a P4 within hint setting. Probe overhead dominates. There is no three-seed estimate or time advantage. Other omitted programs remain unmeasured.

Run the six remaining [commands](../COMPOSE.md) at the same revision and use the full reducer without the positives flag. The regression also checks equality of the original control reports.

```sh
python -BS -m tools.residual.reader_compose "$OUT/compose8.jsonl" --source "$ROOT"
python -BS -m tools.residual.reader_compose docs/residual/reader-transfer/paired/compose8.jsonl
python -BS -m unittest sss_tests.test_reader_compose_report sss_tests.test_reader_compose
```

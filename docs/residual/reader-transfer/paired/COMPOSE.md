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

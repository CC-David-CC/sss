# Explicit two-record reading across three seeds

**No cell passed the locked transfer gate.** The strongest observed
retention was 544 of 576 groups for answer-only packet training. Two
seeds retained all 192 groups. Seed 7411 retained 160, below the required
183 in every seed. All six one-record positives passed all familiar
groups, but failed on unseen symbols. There is no qualified reader to
rank or hand to the [frozen routing experiment](../ROUTING.md).

[Copy grounding validation](PORTS.md) · [Protocol](../PROTOCOL.md) · [Aggregate curves](curves.jsonl) ·
[Paired summary](summary.json) · [Audit](../../../../tools/residual/reader_matrix.py) ·
[Tests](../../../../sss_tests/test_reader_matrix.py)

## New pairs of familiar symbols

Each confirmation group includes the original plus six edits. We require
the payload and stop on every view. Both means the same group passed at
576 and 1,152 updates. Lost and gained are relative to 576. Fit is final
practice accuracy out of 576. Times are seconds per run including separate
workflow costs in the total. The [smoke](../README.md) is excluded.

| Learner | Seed | Fit | 576 /192 | 1152 /192 | Both | Lost | Gained | Train s | Total s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|Sequence taught|7411|567|34|116|24|10|92|114.3|206.1|
|Sequence taught|7412|564|0|53|0|0|53|95.7|178.9|
|Sequence taught|7413|572|60|96|42|18|54|99.0|194.3|
|Sequence answer only|7411|299|0|0|0|0|0|94.7|178.1|
|Sequence answer only|7412|532|0|32|0|0|32|99.7|191.5|
|Sequence answer only|7413|290|0|0|0|0|0|95.5|194.1|
|Packet taught|7411|576|128|192|128|0|64|138.7|240.2|
|Packet taught|7412|576|192|192|192|0|0|163.1|264.5|
|Packet taught|7413|576|66|142|66|0|76|136.7|252.0|
|Packet answer only|7411|576|168|160|160|8|0|135.5|231.4|
|Packet answer only|7412|576|192|192|192|0|0|137.3|243.5|
|Packet answer only|7413|576|192|192|192|0|0|139.1|242.0|

The 7411 answer-only packet model changed its answer on every request
switch at the endpoint. It answered both sides correctly on 184/192.
Changing only an irrelevant value still flipped 16/192 answers. Full
practice accuracy hid these errors. The answer-only sequence model on
the same seed flipped just twice on a switch and 168 times on an
irrelevant change. Its low practice fit also limits interpretation.
Forcing the correct read raised this model to 192 strict groups while
a wrong read gave zero. On the perfect 7412 answer-only packet endpoint
the same correct intervention destroyed all strict successes. A forced
read can change how the computation works.

| Paired difference in groups retained /576 | Observed | Central 95% resampled range |
|---|---:|---:|
| Packet minus sequence, taught |320|70 to 576|
| Packet minus sequence, answer only |544|448 to 576|
| Taught minus answer only, packet |−158|−354 to 0|
| Taught minus answer only, sequence |66|0 to 162|

These are descriptive sensitivities across 2,000 paired draws of seeds
and unordered pairs. Each unordered pair has 16 linked views and edits
connect pairs. Small counts of seeds and distinct pairs, failed gates,
unequal update costs and the exploratory search preclude a superiority
claim. Training used equal presentations on one P4 per seed. Total time
includes setup, restart checks, probes, pressure waits within the process
and checkpoint verification. External staging and archival are excluded.

## Unseen symbols and admission

All 12 main readers and six single-record controls missed every original
at the last reading on the 48 unseen-symbol groups. No groups survived
both readings in any main cell. All paired retention differences and
resampled bounds are zero. This failure also occurs when there is no
selection problem. Mask and exchange negatives passed zero strict groups
on both panels at both main readings. Software oracle and negative checks
passed. We ran the admission checks for all four cells. None admitted
all three seeds, so there are no routing, removal or independence scores
from this branch. Separate investigations cover [external recoding](INTERFACE.md)
and [learning to express additional symbols](../PORTS.md).

## Reproduction

Use the [same environment](../README.md#reproduce) and revision
`46937a1` for the generator, parser, models and runner. Keep the
96-update copy and 1,152-update full schedules. Use empty private OUT
with one isolated device per seed. In the order below the final four
entries rotate one place with each seed.

```sh
export CUBLAS_WORKSPACE_CONFIG=:4096:8
for seed in 7411 7412 7413
do
  mkdir "$OUT/$seed"
  case "$seed" in
    7411) cells="sequence_copy packet_copy sequence_on packet_on sequence_off packet_off" ;;
    7412) cells="packet_copy sequence_copy packet_on sequence_off packet_off sequence_on" ;;
    7413) cells="sequence_copy packet_copy sequence_off packet_off sequence_on packet_on" ;;
  esac
  for cell in $cells
  do
    python -Bu -m sss_integration.reader_transfer "$OUT/$seed/$cell" --device cuda --seed "$seed" --cell "$cell"
  done
done
```

Use [admission](../../../../sss_integration/reader_routing.py) at
`7c58575` and aggregation at `bca89cf`. Check the released aggregates
with the final two commands at this report revision.

```sh
for cell in packet_on packet_off sequence_on sequence_off
do
  python -B -m sss_integration.reader_routing "$OUT" "$OUT/$cell.json" --cell "$cell" --device cpu
done
python -BS -m tools.residual.reader_matrix "$OUT/paired" --source "$OUT"
python -BS -m tools.residual.reader_matrix docs/residual/reader-transfer/paired
python -BS -m unittest sss_tests.test_reader_matrix sss_tests.test_reader_evidence sss_tests.test_reader_routing
```

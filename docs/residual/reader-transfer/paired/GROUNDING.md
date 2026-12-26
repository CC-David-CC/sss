# Does copy practice transfer to a choice between two rows?

**None of the first six models kept a complete group on the extra symbols.** At the final reading, two grounded packet readers copied the requested symbol when it was alone in all 48 cases. They selected the correct row by final top attention on every view. Forcing the correct neural read at all layers also solved every group. Yet neither gave both correct answers to even one switched request under free generation. This motivates the separate [second-pass test](../READBACK.md).

[Locked design](../PORTS.md) · [Generator and oracle](../../../../sss/suites/ascii_school/reader_ports.py) · [Runner](../../../../sss_integration/reader_ports.py) · [First rotation](ground1.jsonl) · [Reduction](../../../../tools/residual/reader_grounding.py) · [Checks](../../../../sss_tests/test_reader_grounding.py)

## Matched curricula

Each row is one 30,451,712-parameter model. Pair only within seed and learner here. Both curricula use the same 576 base selection calls and 192 copy calls per epoch. Grounded practice uses the extra alphabet on 96 copy calls. The control replaces those values with base symbols. This changes the response distribution, including its entropy. The [96-step validation study](PORTS.md) is separate.

Confirmation counts require the whole answer and stop. Base gives strict groups at 1,728 and 2,304 and the intersection out of 192. All other columns concern the extra alphabet out of 48. Copy drops the other row and can repeat practice. Free uses both rows. Both report original answers. Direct gives all-view software extraction from the final top row. Forced gives all-view generated answers after supplying the correct row at every block. Neither counts toward free retention.

| Seed and learner | Practice | Base first / last / kept | Extra copy first / last | Free first / last | Direct last | Forced last |
|---|---|---:|---:|---:|---:|---:|
|7511 sequence taught|Grounded|56 / 28 / 20|48 / 32|24 / 22|0|0|
|7511 sequence taught|Control|101 / 113 / 95|0 / 0|0 / 0|0|0|
|7512 packet taught|Grounded|192 / 192 / 192|48 / 48|20 / 8|48|48|
|7512 packet taught|Control|156 / 192 / 156|0 / 0|0 / 0|48|0|
|7513 packet answer only|Grounded|192 / 192 / 192|48 / 48|20 / 16|48|48|
|7513 packet answer only|Control|192 / 192 / 192|0 / 0|0 / 0|48|0|

At both readings every row had zero strict free groups on extra symbols. Both packet controls could also identify the row by the last reading, yet failed even with the correct row forced. Exposure thus changed what the forced reader could emit. It did not establish a transferable choice. On unsupported symbols no model generated a correct original even in isolation. Mask and exchange scored zero strict on all confirmation panels at both readings. The independent solver passed every group and all five software negatives failed every group.

Grounded readers switched 12, 40 and 48 of the 48 answers when the request changed at the last reading. Changing an irrelevant value flipped 32, 24 and zero. Reordering the two records flipped 24, 24 and zero. The last reader showed the expected pattern of flips yet gave zero both-correct switches. Its responses preserve a behavioral distinction while failing the task. The full curves include margins, credit, stage scores, regressions and every edit.

## Costs and limits

| Seed and practice | Updates s | Probes s | Save s | Total s |
|---|---:|---:|---:|---:|
|7511 grounded|177.95|80.71|33.65|298.00|
|7511 control|175.38|83.11|64.83|328.64|
|7512 grounded|310.58|131.54|28.90|476.83|
|7512 control|248.95|137.03|34.47|426.01|
|7513 grounded|294.38|121.17|42.15|462.99|
|7513 control|304.87|111.14|63.94|486.63|

All cells used 24 epochs, batch eight, 2,304 updates, 202,752 input positions, 36,864 answer targets and 820,365,824 peak allocated bytes. Total includes split restart, setup and resource waits inside the process. External launch, verification and archive time are excluded. Strict extra-symbol retention per second and per position was zero. I/O waits affected timings. With 18 of 24 runs pending there is no matched three-seed curriculum or architecture estimate. The crossover intervals and admission decision require complete cells. No frozen substitution stage is licensed here.

## Reproduction

Run generation and full training at `6efb08f` with FP32 PyTorch 2.7.1+cu118 on a single P4 per seed. Check each artifact against its model digest, AdamW step, cursor, RNG records and seven step files. Use this report revision for reduction. The three cases below ran on separate devices. They do not share state.

```sh
export CUBLAS_WORKSPACE_CONFIG=:4096:8 OMP_NUM_THREADS=2 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for seed in 7511 7512 7513
do
  case "$seed" in
    7511) cell=sequence_on; modes="grounded control" ;;
    7512) cell=packet_on; modes="grounded control" ;;
    7513) cell=packet_off; modes="control grounded" ;;
  esac
  mkdir -p "$ROOT/$seed"
  for mode in $modes
  do
    python -Bu -m sss_integration.reader_ports "$ROOT/$seed/$cell-$mode" --seed "$seed" --cell "$cell" --curriculum "$mode" --device cuda
  done
done
python -BS -m tools.residual.reader_grounding "$OUT/ground1.jsonl" --block 1 --source "$ROOT"
python -BS -m tools.residual.reader_grounding docs/residual/reader-transfer/paired/ground1.jsonl --block 1
python -BS -m unittest sss_tests.test_reader_grounding sss_tests.test_reader_ports
python -B -m unittest sss_integration.test_reader_ports
```

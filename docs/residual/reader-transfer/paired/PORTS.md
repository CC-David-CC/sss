# Can a reader reuse symbols learned by copying?

**Validation only, one epoch. No learner passed a complete selection group.** The grounded packet learner generated 32 of 48 additional symbols when shown only the requested row. With both rows present it got zero originals right under free selection. Forcing the correct read restored 32 originals but zero complete groups. Its auxiliary locator selected every correct row across all views. Copying in isolation, locating and using evidence in competition are different tests.

[Fixed design](../PORTS.md) · [Data and solver](../../../../sss/suites/ascii_school/reader_ports.py) · [Training](../../../../sss_integration/reader_ports.py) · [Aggregate curves](ports.jsonl) · [Audit](../../../../tools/residual/reader_ports.py) · [Tests](../../../../sss_tests/test_reader_ports.py)

Seed 7510, full gradients and auxiliary teaching throughout. Each cell began with identical weights. Practice used 576 two-record and 192 single-record prompts. Grounded learners saw the extra symbols only on single-record calls. Controls had the same calls with base symbols substituted. Each table entry gives **base / extra** counts with denominators **192 / 48**. Single and free count exact answers through stop on originals. Helper extracts the selected payload in software with a supplied stop. Forced changes the neural read to the true row. Both of the latter require all seven views.

| Learner | Curriculum | Single | Free | Helper | Forced |
|---|---|---:|---:|---:|---:|
|Sequence|Grounded|16 / 16|36 / 4|0 / 0|0 / 0|
|Packet|Grounded|160 / 32|74 / 0|192 / 48|112 / 0|
|Packet|Control|176 / 0|112 / 0|192 / 48|192 / 0|
|Sequence|Control|144 / 0|66 / 0|192 / 48|84 / 0|

On the base panel, switching the request gave two correct answers in 0, 16, 56 and 0 pairs respectively. Replacing an irrelevant payload flipped 128, 144, 84 and 152 answers. On the additional panel the corresponding counts were all zero and 16, 0, 0 and 40. Invariance alone can reflect a constant response. The oracle solved every group and software negatives solved none. Masking, exchanging or forcing the wrong evidence gave zero strict neural groups throughout. On the base panel the packet control could use an externally selected row while still failing free generation on every complete group. This is a reason to measure selection separately at later budgets.

| Learner and curriculum | Practice selection /576 | Practice copy /192 | Update s | Save s | Total s |
|---|---:|---:|---:|---:|---:|
|Sequence grounded|124|24|6.99|51.63|81.16|
|Packet grounded|322|128|9.44|32.05|69.49|
|Packet control|438|176|40.30|38.01|105.64|
|Sequence control|262|144|7.20|33.44|63.67|

Total includes setup, restart check, training, probes, in-process waits and checkpoint save. External checks, launch and archive time are excluded. Disk pressure interrupted execution. These times do not establish a speed ranking. The 96 updates cover 8,448 input positions per run. No confirmation, retention or three-seed effect was measured here. The 2,304-update design is unchanged.

## Replay

Use revision `6efb08f` for generation and training, FP32, one P4, PyTorch 2.7.1+cu118 and an empty private directory. Check each endpoint against its saved model, optimizer step, CPU and GPU RNG records and step files before reducing. Use this report revision for the reducer and regression tests.

```sh
export CUBLAS_WORKSPACE_CONFIG=:4096:8 OMP_NUM_THREADS=2 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p "$ROOT/7510"
for pair in sequence_on-grounded packet_on-grounded packet_on-control sequence_on-control
do
  python -Bu -m sss_integration.reader_ports "$ROOT/7510/$pair" --device cuda --seed 7510 --cell "${pair%-*}" --curriculum "${pair#*-}"
done
python -BS -m tools.residual.reader_ports "$ROOT/ports.jsonl" --source "$ROOT"
python -BS -m tools.residual.reader_ports docs/residual/reader-transfer/paired/ports.jsonl
python -BS -m unittest sss_tests.test_reader_ports
python -B -m unittest sss_integration.test_reader_ports
```

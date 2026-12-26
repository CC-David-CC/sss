# Long structured training at 30.45M parameters

[Fixed design](PROTOCOL.md) · [Full fine-tuning forks](FORKS.md) · [Generator](../../../../sss/suites/ascii_school/structured_schedule.py) · [Independent oracle](../../../../sss/suites/ascii_school/structured_teaching.py) · [Runner](../../../../sss_integration/structured_horizon.py) · [Restart tests](../../../../sss_integration/test_structured_horizon.py) · [Control data](copy.json) · [Audit](../../../../tools/residual/structured_horizon.py) · [Regression](../../../../sss_tests/test_structured_horizon.py)

**All six learned one-record controls passed 48/48 validation groups at 96 updates.** This verifies that the two learners can generate the displayed payload and stop, change their answer after a payload edit and keep it under a rename. Each group requires all three. The main 24-record runs and full fine-tuning forks are pending. No architecture ranking or held-out claim follows from this control. The [separate fresh-family replication](../replication/PROTOCOL.md) has its own panels and measurements.

## Easy controls

Each row uses one 30,451,712-parameter model from scratch, one shuffled pass over the same 768 practice families, 6,144 positions and full backpropagation on answer and stop. No auxiliary teaching. Within each seed the initial model digest, input order and data matched. Measure the same 48 development families at each step. Each cell includes an independent in-memory split restart at step one checked against uninterrupted execution through step two.

| Seed | Learner | Strict at 0 / 32 / 96 | Train seconds | Instrumented seconds |
|---|---|---|---:|---:|
|7311|Sequence|0 / 0 / 48|7.12|27.01|
|7311|Packet|0 / 32 / 48|10.29|34.54|
|7312|Sequence|0 / 0 / 48|7.40|28.90|
|7312|Packet|0 / 39 / 48|10.43|35.10|
|7313|Sequence|0 / 0 / 48|8.06|29.39|
|7313|Packet|0 / 38 / 48|10.72|35.34|

Instrumented seconds add setup, restart and probes. They exclude the shared practice generator, process launch, output writes and archival. Measurements used one P4 per seed. The blocks have different attention costs and these are fixed steps. The early packet result warrants measuring the time course on harder selection tasks.

At 96 every run passed all 48 meaningful pairs. The independent solver passed all groups. Constant, masked and changing-but-wrong passed zero groups. The dynamic negative flipped all 48 payload edits. Masked input and closing the answer-prompt read each left four correct originals. Permuting displayed evidence between families retained two originals and two complete groups by coincidence. All six runs passed the predeclared learned control thresholds. Single-record data cannot test which row to select, and a closed read is an artificial intervention.

## Local replay

Use training revision `b7d32a2`, Python 3.12, PyTorch 2.7.1+cu118, FP32 and one isolated device for each seed. Use an empty private ROOT. The generated file contains only practice. The generator reserves graph families before extending practice. The first 6,144 examples were checked individually against calibration. Its 98,304-record checksum is pinned in the runner. Only aggregate outputs belong in the report.

```sh
export CUBLAS_WORKSPACE_CONFIG=:4096:8 OMP_NUM_THREADS=2 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python -BS -m sss.suites.ascii_school.structured_schedule "$ROOT/practice.bin"
for seed in 7311 7312 7313; do
  mkdir "$ROOT/$seed"
  cells="sequence_copy packet_copy"
  if test "$seed" = 7312; then cells="packet_copy sequence_copy"; fi
  for cell in $cells; do
    python -Bu -m sss_integration.structured_horizon "$ROOT/$seed/$cell-repeat-main" "$ROOT/practice.bin" --seed "$seed" --cell "$cell" --mode repeat --device cuda
  done
done
python -BS -m tools.residual.structured_horizon --source "$ROOT" --result "$ROOT/copy.json"
python -BS -m tools.residual.structured_horizon
python -BS -m unittest sss_tests.test_structured_horizon sss_tests.test_structured_schedule
python -B -m unittest sss_integration.test_structured_horizon
```

# Long structured training at 30.45M parameters

[Fixed design](PROTOCOL.md) · [Full fine-tuning forks](FORKS.md) · [Generator](../../../../sss/suites/ascii_school/structured_schedule.py) · [Independent oracle](../../../../sss/suites/ascii_school/structured_teaching.py) · [Runner](../../../../sss_integration/structured_horizon.py) · [Restart tests](../../../../sss_integration/test_structured_horizon.py) · [Control data](copy.json) · [Audit](../../../../tools/residual/structured_horizon.py) · [Regression](../../../../sss_tests/test_structured_horizon.py)

**All six learned one-record controls passed 48/48 validation groups at 96 updates.** This verifies that the two learners can generate the displayed payload and stop, change their answer after a payload edit and keep it under a rename. Each group requires all three. The first nine main endpoints are below. The remaining 15 and the fine-tuning forks are pending in this snapshot. No architecture ranking or held-out claim follows from this control. The [separate fresh-family replication](../replication/PROTOCOL.md) has its own panels and measurements.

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

## First three long endpoints

[Why CC-David-CC extended training to 16 times the original budget, with the research and verification notes](UPDATE-7311.md)

**One taught packet reader solved all 96 fresh families.** These are the first scheduled runs, with different seeds and practice streams. They cannot identify a curriculum or architecture effect. All three used the fixed 12,288 updates. The [fresh follow-up](CONFIRMATION.md) was specified after seeing interim development results. We assessed the frozen endpoints on a separate panel after training. Each group requires free generation through stop on the original, three relevant changes and four nuisance changes.

[Aggregate curves](wave.jsonl) · [Endpoint audit](../../../../tools/residual/structured_wave.py) · [Regression checks](../../../../sss_tests/test_structured_wave.py)

| Seed and taught learner | Practice | Strict development /48 at 768, 1536, 3072, 6144, 9216, 12288 | Fresh originals /96 | Strict fresh /96 | Trace location all views /96 |
|---|---|---|---:|---:|---:|
|7311 packet|Repeat|0, 0, 21, 47, 46, 48|96|96|96|
|7312 sequence|New|0, 0, 0, 0, 0, 0|8|0|74|
|7313 packet|New|0, 0, 0, 0, 0, 0|8|0|96|

At 1,536, 3,072 and 6,144, the repeat learner answered 8, 46 and 48 of the first 48 practice prompts and 8, 45 and 48 of the most recent 48. Validation rose during acquisition. There is no demonstrated long wait after practice fit. Of 48 groups wrong at 768, 46 passed both final readings and two passed only the last of those two. On the fresh panel it solved 288/288 relevant pairs and 384/384 nuisance pairs with no nuisance flips. Final native attention selected the correct row on just 50/96 originals. Forcing the oracle or trace row gave 55 strict groups each, forcing native top attention gave one, and wrong, shifted or permuted rows gave zero. Forcing a single row can disrupt a working computation.

Both new-stream runs failed to fit even the recent practice window (4 and 2 correct respectively at the endpoint). On 768 fresh prompts the sequence learner returned one response 766 times and the packet learner returned one response 768 times. Neither solved a relevant pair. The packet trace still located every row, and directly extracting from that row solved 96 groups. Even forcing the correct row in the network solved zero. This is output collapse with a working auxiliary locator. It leaves open where information is lost or how to restore use. Blind and permuted evidence yielded zero strict groups in all three runs. The learned copy checks above passed. Failed behavioral gates preclude ranking.

| Seed | Update s | Development probe s | Save s | Fresh assessment s |
|---|---:|---:|---:|---:|
|7311|1536.90|294.23|126.15|81.4|
|7312|1160.18|245.59|110.43|71.2|
|7313|1669.67|347.81|121.55|93.6|

Interval sums exclude setup, external verification, generation of practice, launch and archive time. The repeat run gained 0.030 sustained groups per update second and 0.023 per second including probes, saves and fresh assessment. Both others gained zero. Hardware was shared across independent jobs, one P4 per seed, with pressure waits. Use the paired design for comparisons.

Use the same practice and environment as above at training revision `b7d32a2`. The recorded runs split after 768 via `run(..., until=768)` and resumed with `--resume PATH SHA256` from the verified parent. The following replays the full schedule without that pause. Run the assessment at `4f19917` after checking the generator fingerprints per its protocol. Use the audit at this report revision.

```sh
for spec in '7311 packet_on repeat' '7312 sequence_on new' '7313 packet_on new'
do
  set -- $spec
  run="$ROOT/$1/$2-$3-main"
  mkdir -p "$CONF/$1"
  python -Bu -m sss_integration.structured_horizon "$run" "$ROOT/practice.bin" --device cuda --seed "$1" --cell "$2" --mode "$3"
  python -Bu -m sss_integration.structured_confirmation "$run" "$CONF/$1/$2-$3-main.json" --device cuda --seed "$1" --cell "$2" --mode "$3"
done
python -BS -m tools.residual.structured_wave "$CONF/wave.jsonl" --sources "$ROOT" "$CONF"
python -BS -m tools.residual.structured_wave docs/residual/structured-teaching/delayed/wave.jsonl
python -BS -m unittest sss_tests.test_structured_wave
```

## Second block at 12,288

[Second block curves and fresh assessment](wave2.jsonl) · [Fixed fresh generator](CONFIRMATION.md) · [Checks](../../../../sss_tests/test_structured_wave.py)

**Two readers located every fresh row and each emitted a single response on all 768 prompts.** The third fit both practice windows, then changed its response on 257 of 384 fresh nuisance pairs. None solved a strict development group at any reading or retained a gain. All had teaching throughout.

| Seed and learner | Stream | First / recent practice windows, each of 48 | Development originals /48 | Fresh originals /96 | Strict fresh /96 | Strict trace extraction /96 | Strict neural output forcing oracle row /96 |
|---|---|---:|---:|---:|---:|---:|---:|
|7311 sequence|New|8 / 2|4|8|0|96|0|
|7312 packet|New|2 / 4|4|8|0|96|0|
|7313 sequence|Repeat|48 / 48|3|14|0|0|0|

On new data neither learner fit even its latest practice window. Each solved 0/288 relevant and 32/384 nuisance pairs, with zero flips of either kind. Reading out the trace row directly solved 288/288 and 384/384. On seed 7312 the sequence model in block one used the same initialization, practice order, validation and fresh panel. It located 74 complete fresh groups to the packet model's 96 and also solved zero strict groups. Improved auxiliary location alone did not produce useful answers in this pair.

For 7313 the repeat windows rose from 14 / 13 at 3,072 to 41 / 40 at 6,144 and 46 / 48 at 9,216. These are samples of practice. On fresh inputs it gave 13 distinct responses. It changed 106 answers on relevant edits, solved one relevant pair and solved 19 nuisance pairs. The trace located 21 original rows but no complete group. Forcing the correct row yielded eight correct originals. The 7311 repeat success and 7313 repeat failure are on different seeds. The remaining matched runs are needed. Solver, blind, permuted and changing-wrong controls scored 96, 0, 0 and 0 strict fresh groups in each run.

| Seed | Update s | Development probe s | Save s | Fresh assessment s |
|---|---:|---:|---:|---:|
|7311|1192.6|272.1|149.3|71.5|
|7312|1536.9|346.3|187.0|100.9|
|7313|1242.7|289.9|205.1|127.0|

Timing conventions and revisions are as in block one. Use the same replay loop with `'7311 sequence_on new' '7312 packet_on new' '7313 sequence_on repeat'`. The saved parent at 768, resumed optimizer and frozen final model were verified separately. Reduce and check using

```sh
python -BS -m tools.residual.structured_wave "$CONF/wave2.jsonl" --block 2 --sources "$ROOT" "$CONF"
python -BS -m tools.residual.structured_wave docs/residual/structured-teaching/delayed/wave2.jsonl --block 2
python -BS -m unittest sss_tests.test_structured_wave
```

## Third block and the first curriculum pairs

[Curves and separate fresh scores](wave3.jsonl) · [Locked contrast](CONFIRMATION.md) · [Audit](../../../../tools/residual/structured_wave.py) · [Tests](../../../../sss_tests/test_structured_wave.py)

**On packet seed 7311, repeated practice yielded 96/96 strict fresh groups and new practice yielded 0/96.** Both models located the right row with the helper on every fresh view. They had identical model digests after the common 96 updates and diverged by 384. In the new stream the model gave a single response to all 768 fresh prompts. All three taught packet seeds on new practice now show that combination of perfect helper location and constant output. The other two matched repeat endpoints are pending. Do not estimate the three-seed effect from this first contrast or rank at a behavioral floor.

The taught sequence pair on 7312 also had identical weights through 96. Both later solved zero strict fresh groups. Repeating practice improved fit and gave more varied responses, including 257 unwanted changes on 384 nuisance pairs. All three runs below scored zero strict groups throughout development. The untaught packet model on 7313 went from 48 / 48 correct in its two practice windows at 9,216 to 47 / 48 at 12,288.

| Seed, learner, teaching | Stream | First / recent out of 48 each | Development originals /48 | Fresh originals /96 | Relevant both / flips out of 288 | Nuisance both / flips out of 384 | Strict helper location /96 |
|---|---|---:|---:|---:|---:|---:|---:|
|7311 packet on|New|4 / 4|4|8|0 / 0|32 / 0|96|
|7312 sequence on|Repeat|47 / 48|3|8|3 / 165|10 / 257|0|
|7313 packet off|Repeat|47 / 48|5|5|0 / 52|13 / 152|0|

Every neural forced-read condition, including the correct row, gave zero strict fresh groups in all three runs. The independent solver gave 96/96 in each. Constant, dynamic wrong, permutation, masked and permuted evidence gave zero. The earlier one-record controls passed. The first and recent practice windows are samples. They cannot establish whole-bank fit.

| Seed | Update s | Development probe s | Save s | Fresh assessment s |
|---|---:|---:|---:|---:|
|7311|1604.2|298.1|200.0|75.2|
|7312|1219.5|356.4|210.7|71.4|
|7313|1656.7|389.0|191.8|80.4|

Each run added zero sustained groups per second. Same timing exclusions, software and locked schedule as block one. Replay the loop with `'7311 packet_on new' '7312 sequence_on repeat' '7313 packet_off repeat'`. The saved 768 boundary was verified and resumed in all three runs. The untaught branch used its restart file. Use this revision for the reducer.

```sh
python -BS -m tools.residual.structured_wave "$CONF/wave3.jsonl" --block 3 --sources "$ROOT" "$CONF"
python -BS -m tools.residual.structured_wave docs/residual/structured-teaching/delayed/wave3.jsonl --block 3
python -BS -m unittest sss_tests.test_structured_wave
```

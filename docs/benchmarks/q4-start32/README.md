# Training from the first update in Q4

[Summary for each seed](summary.csv) · [Stability by skill](stability.csv) · [Precision methods](../../ASCII-PRECISION.md) · [All experiments](../README.md)

Each 30,482,944-parameter model saw the same 10,938,791 tokens across 32 balanced rounds. Each row links to the training curves. The three final scores follow seed order 4201, 4202 and 4203. Means cover rounds 25–32 and all three seeds. Peak memory is the highest PyTorch allocation observed during training or evaluation.

| Method | Final correct of 675 | Mean correct of 675 | Mean fresh of 168 | Peak MiB |
| --- | --- | ---: | ---: | ---: |
| [BF16 compute, FP32 parameters](bf16/curves.svg) | 155 / 164 / 148 | 124.12 | 30.96 | 1,057.2 |
| [Q4 with FP32 master](q4-master/curves.svg) | 116 / 161 / 173 | 132.25 | 33.04 | 1,198.4 |
| [Direct Q4](q4-direct/curves.svg) | 128 / 144 / 124 | 111.62 | 28.62 | 1,077.6 |
| [Streamed Q4](q4-stream/curves.svg) | 128 / 112 / 124 | 96.96 | 24.58 | 421.3 |

The Q4 master method beat the control on fresh questions only in seed 4203. In that seed it averaged 39.0 versus 28.375. The other two lost 1.25 and 3.125 answers per fresh panel. A few seeds can move this average substantially. The streamed method cut peak allocation by about 60% versus the BF16 control and answered fewer fresh questions in each seed at this stage.

Direct Q4 stores matrix codes between updates and uses stochastic rounding. The master method retains FP32 weights and rounds to nearest. The stream also uses BF16 sums and moments and recomputes intermediates. All train the full model. Temporary arithmetic still uses higher precision. These comparisons evaluate complete methods. GPU workloads overlapped, so elapsed times include contention.

Each curve directory contains rounds.csv, skills.csv and decisions.json. Blank familiar scores mean the original run did not record that panel. Stable16 counts frozen answers correct on every one of the last 16 rounds. The highest count in any run was five. These early scores leave the learning ceiling unresolved.

## Reproduce

Use the balanced bank and three matching control seeds from the [learning study](../../ASCII-CEILING.md). Set BANK, UNIFORM, PACKED and a fresh report directory OUT.

```sh
export CUBLAS_WORKSPACE_CONFIG=:4096:8 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
for seed in 4201 4202 4203
do
  for mode in q4-master q4-direct q4-stream
  do
    for end in 2 32
    do
      python3 -m sss_integration.ascii_research "$BANK" "$PACKED/$mode/$seed" \
        --seed "$seed" --balanced --start-q4 "$mode" --until "$end"
    done
  done
done
python3 -m sss.suites.ascii_school.fresh_report "$BANK" "$UNIFORM" "$PACKED" 32 "$OUT" q4-master q4-direct q4-stream
```

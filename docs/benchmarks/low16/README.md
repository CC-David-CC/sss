# Q1, Q2 and Q4 from initialization

[Round measurements](rounds.csv) · [All 21 skills](skills.csv) · [Summary](summary.csv) · [Late training comparison](../matrix/README.md) · [Index](../README.md)

Each run trained all weights in a 30,482,944-parameter dense network for 16 rounds with 5,469,389 tokens. Within each seed, SSS verified the same initialization before projection, lessons, token counts and fresh panels. The peak learning rate was 0.00055 after linear warmup. Each packed run used Q4 gradient sums and BF16 moments. Higher-precision arithmetic is used during updates. These methods differ from the separate [Q4 master, direct and streamed comparison](../q4-start32/README.md).

| Training method | Round 16 correct of 675, seeds 4201 / 4202 / 4203 | Mean final correct | Fresh accuracy across rounds 1–16 | Peak MiB |
| --- | ---: | ---: | ---: | ---: |
| BF16 compute with FP32 parameters | 54 / 76 / 59 | 63.0 | 7.03% | 1,057.2 |
| Q1 with Q4 sums | 51 / 48 / 48 | 49.0 | 4.54% | 838.5 |
| Q2 with Q4 sums | 7 / 5 / 7 | 6.3 | 1.76% | 841.6 |
| Q4 with Q4 sums | 58 / 62 / 65 | 61.7 | 6.57% | 848.9 |

Q2 performed worse than Q1 on all three seeds. In the separate late-training experiment, Q2 with Q4 sums reached 420 / 410 / 361 after a further 16 rounds starting from a round-256 checkpoint. Prior exposure, curriculum history and rate differ across these experiments. The late results show how much prior learning survived that intervention. They cannot predict how quickly a new Q2 model will learn.

Q1 projects onto two signed levels. Q2 has three levels including zero. Q4 uses stochastic rounding after initialization. Studying code changes, zero occupancy and sensitivity to rounding would help isolate the cause. These are early results. There is no ceiling determination. Other work shared the GPU, so speed comparisons require separate timing.

## Reproduce

Use the [balanced bank and baseline](../../ASCII-CEILING.md) and the full [results matrix instructions](../../ASCII-PRECISION.md). Set LOW to a new private experiment directory. Use the same directory across restarts.

```sh
export CUBLAS_WORKSPACE_CONFIG=:4096:8 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
for seed in 4201 4202 4203
do
  for mode in q1-sum4 q2-sum4 q4-sum4
  do
    for end in 2 16
    do
      python3 -m sss_integration.ascii_research "$BANK" "$LOW/$mode/$seed" \
        --seed "$seed" --balanced --start-packed "$mode" --until "$end"
    done
  done
done
python3 -m sss.suites.ascii_school.results_matrix "$UPDATES" "$UNIFORM" "$SIZES" "$LOW" \
  --until 16 --times "$TIMES" --output "$OUT"
```

The files here contain the scratch group of that report. The matrix also includes other groups when using the full study directory.

# Which answers stay correct?

One exact score hides the difference between stable skills and fluctuating answers. For each frozen question, count successes across 16 consecutive checkpoints. Report questions solved at all 16, some, or none. Compare two adjacent windows to track sustained regression separately from a single missed answer. A correct answer at all checkpoints is descriptive evidence only. Checkpoints share both weights and validation inputs. These observations are correlated.

## First dense seed on the original lesson schedule

| Ending round | Last score | Correct all 16 | Intermittent | Never correct in these 16 |
| ---: | ---: | ---: | ---: | ---: |
| 64 | 211 | 35 | 424 | 216 |
| 128 | 369 | 156 | 363 | 156 |
| 144 | 379 | 197 | 321 | 157 |
| 160 | 373 | 195 | 360 | 120 |
| 192 | 404 | 222 | 363 | 90 |
| 224 | 425 | 228 | 355 | 92 |
| 256 | 429 | 259 | 335 | 81 |

Seed 4201 had 209 answers correct throughout rounds 225–256. Fifty additional answers became stable in the second window. Thirty answers that had been stable became intermittent. None went from consistently correct to consistently wrong over those two windows. List indexing and closing brackets were perfect throughout the final 16 rounds. Lookup had 15 intermittent and 17 consistently missed cases. Training still has room to improve.

## Compare update settings

Start two research branches at the same original round-256 checkpoint. Both switch to balanced lessons. One keeps the learning rate at 0.00055. The other uses 0.0001375. The causal comparison is between these two branches. Comparing either with round 256 also includes a change in lesson mix and extra training. Assess the next 16 checkpoints, match lesson identities, token counts and diagnostic panels and report results for all three seeds before drawing cross-seed conclusions.

```sh
export CUBLAS_WORKSPACE_CONFIG=:4096:8
python3 -m sss.suites.ascii_school.stability "$BANK" "$SOURCE" 64 128 144 160 192 224 256
for MODE in constant quarter; do
  RUN="$OUT/$MODE/$SEED"
  python3 -m sss_integration.ascii_fork "$SOURCE" "$CHECKPOINT" "$RUN" "$MODE"
  python3 -m sss_integration.ascii_research "$BANK" "$RUN" --seed "$SEED" --until 272 --update-study "$MODE"
done
python3 -m sss.suites.ascii_school.update_report "$OUT" "$BANK" "$SEED" 272 constant quarter
```

Use the original seed's source directory, the archived round-256 checkpoint with matching sidecar, and a separate private output directory. These continuations retain AdamW moments, selection cursors and prior assessments. They cannot qualify for promotion. Exclude overlapping trials from throughput comparisons. Optional one-factor comparisons are cosine decay to a quarter over 32 rounds, doubling the batch to 64 while holding lesson order fixed, and disabling AdamW weight decay. The larger batch halves optimizer updates per round.

## Seed 4201 results at round 272

[Per-skill stability through 256](benchmarks/stability4201.csv) and [paired update results](benchmarks/updates4201.json). Both branches consumed 96,190,793 cumulative transcript tokens. The comparison checked the entire parent trajectory and matched every continuation lesson selection and probe panel.

| Learning rate | Last / 675 | Always correct | Intermittent | Never correct | Mean fresh / 168 | Mean familiar / 168 | Mean lost per round |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.00055 | 431 | 255 | 341 | 79 | 107.06 | 121.81 | 52.63 |
| 0.0001375 | 456 | 348 | 206 | 121 | 113.00 | 135.06 | 29.13 |

The lower rate kept 93 more questions correct at every checkpoint. It also left 42 more questions unsolved throughout this window. A model that changes less can retain more correct answers while making fewer occasional correct guesses. The next question is whether the additional stable answers persist across seeds and whether hard skills continue to improve. This single seed cannot establish a preferred schedule.

## Seed 4202 results at round 272

[Second matched comparison](benchmarks/updates4202.json). Both arms began at 419/675. At the original rate, 256 questions were correct throughout rounds 257–272, 313 were intermittent and 106 never succeeded. At one quarter of that rate, the counts were 353, 190 and 132 respectively. The last scores were 434 versus 443. Average fresh answers improved from 108.19 to 113.38 of 168. Mean losses per round fell from 47.31 to 24.38.

In both seeds, the number of consistently missed equality and arithmetic questions rose at the lower rate. For seed 4201 the largest change was needle retrieval, with 13 additional consistently missed cases. For 4202 the largest change was equality, with eight. A future skill gate should distinguish consistency from coverage and inspect both on fresh examples. These exploratory counts alone do not identify the mechanism.

## Seed 4203 results at round 272

[Third matched comparison](benchmarks/update4203.json). At the original rate, 197 questions were correct throughout the 16 rounds, 331 intermittent and 147 always wrong. At a quarter rate the counts were 310, 198 and 167. Final exact scores were 379 versus 406. Mean fresh hits improved from 94.875 to 100.875. All three seeds show more stable answers and higher mean fresh scores at the smaller rate. All three also left more questions consistently unsolved. Longer observation is needed before adopting a permanent rate change.

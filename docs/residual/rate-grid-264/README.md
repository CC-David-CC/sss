# Short learning-rate screen across Q1–Q8

All 264 scratch runs completed. Each of the 88 settings has three seeds, eight rounds, Q4 gradient sums and 7,901,440 dense parameters. No setting exceeded the [skill-aware constant](../rate-grid-225/shortcut.csv) of 12 fresh answers per 168, averaged over rounds 5–8 and seeds. That shortcut gets the true skill label and ignores the question. These early scores offer little basis for predicting later skill mastery.

![Fresh panel means over 88 settings](screen.svg)

[Seed scores](grid.csv) · [Acquisition per training minute](speed.csv) · [2,112 rounds](rounds.csv) · [44,352 skill counts](skills.csv) · [Earlier partial snapshot](../rate-grid-225/README.md)

## Highest observed late mean within each precision

| Weights | Peak rate | Rounds 1–4 | Rounds 5–8 | Training seconds | Gain per training minute | Previously correct frozen answers lost |
|---|---:|---:|---:|---:|---:|---:|
| Q1 | 0.0044 | 6.17 | 8.92 | 44.61 | 8.40 | 67.8% |
| Q2 | 0.00055 | 0.50 | 1.75 | 48.05 | 3.94 | 28.7% |
| Q3 | 0.00055 | 5.58 | 9.83 | 50.74 | 10.96 | 51.8% |
| Q4 | 0.00055 | 5.58 | 10.17 | 47.45 | 12.88 | 62.6% |
| Q5 | 0.0022 | 6.67 | 9.58 | 46.68 | 8.30 | 61.2% |
| Q6 | 0.00055 | 5.75 | 10.83 | 51.45 | 12.61 | 52.6% |
| Q7 | 0.0022 | 6.17 | 9.67 | 49.95 | 8.97 | 62.1% |
| Q8 | 0.0011 | 6.08 | 10.50 | 46.17 | 13.45 | 55.1% |

Selection used the same observations displayed. These are exploratory maxima. The low Q2 loss fraction comes with few correct answers to lose. Report the exposure denominator from speed.csv alongside any retention comparison. No blind tasks were used.

Reproduce with `python -BS -m tools.residual.grid_screen SEALED_GRID NEW_FOLDER` then `python -BS -m tools.residual.grid_speed NEW_FOLDER`. Time in speed.csv averages eight-round training seconds across seeds. The original grid.csv reports the median. Gain averages the per-seed changes between fresh window means divided by the elapsed training minutes between window centers. Loss counts transitions ending at rounds 5–8, divided by the sum of retained and lost across those transitions. These are dependent observations. Keep these results separate from the longer 30.48M continuations.

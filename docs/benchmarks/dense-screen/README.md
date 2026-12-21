# Small dense architecture and rate experiments

## Shapes

[Round measurements](shapes/rounds.csv) · [Per-skill measurements](shapes/skills.csv)

The first round is a startup check on one seed. Each network processed 2,048 practice examples in the same order, with 341,822 tokens and 64 AdamW updates. The flat control reproduced the round-one candidate fingerprint from the original Q4 streaming study. Every shape uses Q4 matrix storage with BF16 gradient sums and moments, a linear learning-rate warmup to 0.00055 and a tied embedding. The output is measured on the original 675 validation questions and a fresh 168-question panel.

| Layout | Layers | Residual width | Feed-forward widths, input to output | Parameters | Validation loss | Fresh loss |
| --- | ---: | ---: | --- | ---: | ---: | ---: |
| Flat | 8 | 512 | 2048 throughout | 30,482,944 | 1.513 | 1.505 |
| Widening | 8 | 512 | 1152 to 2944 in steps of 256 | 30,482,944 | 1.559 | 1.564 |
| Narrowing | 8 | 512 | 2944 to 1152 in steps of 256 | 30,482,944 | 1.455 | 1.470 |
| Wave | 8 | 512 | 1536 and 2560 alternating | 30,482,944 | 1.552 | 1.577 |
| Middle wide | 8 | 512 | 1280, 1792, 2304, 2816, then reverse | 30,482,944 | 1.568 | 1.583 |
| Middle thin | 8 | 512 | 2816, 2304, 1792, 1280, then reverse | 30,482,944 | 1.529 | 1.552 |
| Stepped | 8 | 512 | First four 1536, last four 2560 | 30,482,944 | 1.526 | 1.549 |
| Deep | 12 | 384 | 1856 throughout | 30,434,688 | 1.864 | 1.857 |
| Wide and shallow | 6 | 768 | 1600 throughout | 30,484,224 | 1.350 | 1.388 |

The wide and shallow profile had the lowest first-round loss but just 18 whole answers correct. The deep profile had higher loss and 23 correct. Neither has shown sustained mastery. Shape changes also change how random initialization maps onto individual layers. Test repeated seeds and trajectories before selecting a shape. Shared GPU load affects these timing samples.

## Q1 through Q8 starting-rate screen

[First round at the original peak rate](first8/rounds.csv) · [First-round skill scores](first8/skills.csv)

[First three completed rates](grid24/rounds.csv) · [All 21 skills](grid24/skills.csv)

Each cell shows **whole answers correct out of 675** followed by validation loss. Columns are the peak learning rates. Within each row only the rate changes. These are the first three complete groups in run order, all from seed 4201. Each model saw 341,822 tokens in the same order.

| Matrix format | 0.00006875 | 0.00055 | 0.0024 |
| --- | ---: | ---: | ---: |
| Q1 | **0** / 4.366 | **0** / 3.231 | **1** / 2.361 |
| Q2 | **0** / 4.678 | **0** / 3.518 | **0** / 2.294 |
| Q3 | **2** / 2.752 | **21** / 2.059 | **21** / 1.680 |
| Q4 | **1** / 2.779 | **21** / 2.080 | **22** / 1.592 |
| Q5 | **1** / 2.771 | **20** / 2.073 | **14** / 1.641 |
| Q6 | **1** / 2.768 | **7** / 2.086 | **21** / 1.573 |
| Q7 | **1** / 2.768 | **22** / 2.107 | **20** / 1.601 |
| Q8 | **1** / 2.772 | **22** / 2.054 | **21** / 1.558 |

Raising the peak rate from 0.00055 to 0.0024 lowered validation loss at all eight bit widths. Exact answers increased at three widths, tied at two and decreased at three. Q5 went from 20 to 14 correct while Q6 went from 7 to 21. A lower average loss can coexist with more errors on entire responses. The fresh panels yielded at most five correct out of 168. These are early checks of learning during warmup. They do not determine the best long-run rate.

This separate experiment uses a dense model with 7,901,440 parameters. Each width starts from the same random weights within a seed. The first projection uses deterministic rounding. Subsequent Q3 through Q8 projections use stochastic rounding. Q1 and Q2 use deterministic projections. Q4 sums and BF16 AdamW moment storage are common to all eight. For Q5–Q7 the low nibbles are packed together and the remaining bits stored in bit planes. Q8 uses one code byte per weight. Every 32 matrix entries share an FP32 scale.

The planned peak rates are 0.00000859375, 0.0000171875, 0.000034375, 0.00006875, 0.0001375, 0.000275, 0.00055, 0.0011, 0.0022, 0.0024 and 0.0044. Warmup takes the first 64 updates. Evaluation at the first round therefore describes behavior during warmup. The rate is bound to the checkpoint contract.

## Reproduction

Run from the repository root using a verified private practice bank. The following commands select one shape and one width. Repeat with the shape names in `sss/suites/ascii_school/shapes.py`, and with each rate, seed and code width. Increase LOOK to continue a run from the same directory. A partial report only includes complete intervals.

```sh
export CUBLAS_WORKSPACE_CONFIG=:4096:8 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
shape=flat
seed=4201
rate=0.00055
bits=5
LOOK=1
python3 -m sss_integration.ascii_research "$BANK" "$SHAPES/$shape/$seed" \
  --seed "$seed" --balanced --until "$LOOK" --dense-shape "$shape" --start-packed q4-stream
python3 -m sss_integration.ascii_research "$BANK" "$GRID/$seed/$rate/q$bits-sum4" \
  --seed "$seed" --balanced --until "$LOOK" --dense-shape dense8 \
  --start-packed "q$bits-sum4" --start-rate "$rate"
python3 -m sss.suites.ascii_school.screen "$SHAPES" "$OUT/shapes" shapes "$LOOK" "$seed" --partial
python3 -m sss.suites.ascii_school.screen "$GRID" "$OUT/grid" rates "$LOOK" "$seed" --partial
```

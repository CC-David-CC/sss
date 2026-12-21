# Signed scores from round 128 to 512

**The 30.48M model improved on both frozen and fresh questions.** With adaptive practice the frozen score climbed from **+1.43 to +42.81**, and fresh questions went from **+7.94 to +43.65**. Averaging over 32 rounds gives the same direction. Three seeds still leave substantial uncertainty.

![Separate curves for frozen and fresh whole answers across training](learning.svg)

[All scores and missing cells](matrix.csv) · [Learning curves](learning.csv) · [Training methods](methods.csv) · [Skills](skills.csv) · [Source hashes](manifest.json)

Each correct whole answer earns one point. Each wrong answer costs one. **Net** is correct minus wrong. **Score** is 100 times net divided by the number scored, from −100 to +100. Here **zero means 50% accuracy**. These 21 skills have different answer spaces, so zero says nothing about chance. These runs required answers. Missing records are excluded.

## Training methods

![Training methods at matched checkpoints, frozen on the left and fresh on the right](methods.svg)

Each cell in the table reads **frozen / fresh**. Charts round to whole points except close to zero and the two extremes. The number beside a dash gives the count of verified seeds in this snapshot. All 36 runs across the 12 methods above have verified histories to round 128. At round 256 the coverage is 36/36. The four additional Q5–Q8 rows identify gaps in long training. Inference conversions for these widths appear separately below.

| Training | 128 | 192 | 256 | 320 | 384 | 448 | 512 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Adaptive practice | +1.43 / +7.94 | +16.15 / +18.25 | +21.09 / +21.43 | +26.52 / +25.00 | +29.48 / +33.33 | +38.07 / +40.87 | +42.81 / +43.65 |
| Uniform BF16 | +8.35 / +11.90 | +19.41 / +25.79 | +26.02 / +23.02 | — (0/3) | — (0/3) | — (0/3) | — (0/3) |
| Q4 + FP32 master | +8.44 / +17.06 | +16.05 / +22.62 | +24.94 / +25.00 | — (0/3) | — (0/3) | — (0/3) | — (0/3) |
| Direct Q4 | -16.35 / -14.68 | -4.79 / -2.78 | +4.10 / +5.95 | — (0/3) | — (0/3) | — (0/3) | — (0/3) |
| Streamed Q4 | -7.85 / -1.19 | +3.11 / +9.13 | +9.83 / +11.90 | — (0/3) | — (0/3) | — (0/3) | — (0/3) |
| Q1 / Q4 sums | -13.68 / -7.94 | -7.95 / -1.98 | -4.99 / -3.17 | — (0/3) | — (0/3) | — (0/3) | — (0/3) |
| Q2 / Q4 sums | -98.22 / -99.60 | -99.11 / -98.41 | -99.11 / -99.21 | — (0/3) | — (0/3) | — (0/3) | — (0/3) |
| Q3 / Q4 sums | -83.80 / -84.92 | -82.81 / -80.56 | -78.67 / -79.37 | — (0/3) | — (0/3) | — (0/3) | — (0/3) |
| Q3 / Q8 sums | -85.19 / -85.32 | -84.40 / -84.13 | -78.57 / -82.94 | — (0/3) | — (0/3) | — (0/3) | — (0/3) |
| Q3 / BF16 sums | -85.09 / -87.30 | -84.30 / -82.14 | -79.26 / -76.98 | — (0/3) | — (0/3) | — (0/3) | — (0/3) |
| Q3 / FP32 sums | -84.00 / -81.35 | -82.32 / -83.33 | -80.84 / -84.52 | — (0/3) | — (0/3) | — (0/3) | — (0/3) |
| Q4 / Q4 sums | -14.57 / -18.65 | -5.28 / -3.57 | -0.74 / +0.79 | — (0/3) | — (0/3) | — (0/3) | — (0/3) |
| q5-sum4 | — (0/3) | — (0/3) | — (0/3) | — (0/3) | — (0/3) | — (0/3) | — (0/3) |
| q6-sum4 | — (0/3) | — (0/3) | — (0/3) | — (0/3) | — (0/3) | — (0/3) | — (0/3) |
| q7-sum4 | — (0/3) | — (0/3) | — (0/3) | — (0/3) | — (0/3) | — (0/3) | — (0/3) |
| q8-sum4 | — (0/3) | — (0/3) | — (0/3) | — (0/3) | — (0/3) | — (0/3) | — (0/3) |

<details>
<summary>Coverage totals including every gap</summary>

This grid counts 16 methods × 3 seeds at each of the seven displayed rounds. A missing cell may fall outside the original study horizon. It carries no score. The CSV includes the number of unavailable questions for each row. Coverage counts refer to assessments, so the same question can occur many times.

| Round | Seed runs | Gaps | Frozen scored | Frozen missing | Fresh scored | Fresh missing |
|---|---:|---:|---:|---:|---:|---:|
| 128 | 36 | 12 | 24,300 | 8,100 | 6,048 | 2,016 |
| 192 | 36 | 12 | 24,300 | 8,100 | 6,048 | 2,016 |
| 256 | 36 | 12 | 24,300 | 8,100 | 6,048 | 2,016 |
| 320 | 3 | 45 | 2,025 | 30,375 | 504 | 7,560 |
| 384 | 3 | 45 | 2,025 | 30,375 | 504 | 7,560 |
| 448 | 3 | 45 | 2,025 | 30,375 | 504 | 7,560 |
| 512 | 3 | 45 | 2,025 | 30,375 | 504 | 7,560 |
| Total | 120 | 216 | 81,000 | 145,800 | 20,160 | 36,288 |

</details>

Training methods differ in practice selection, arithmetic, rounding and state storage. The first row uses adaptive practice. The remaining measured methods use the uniform schedule. BF16 describes compute with FP32 weights. For example, Q1 / Q4 sums uses one-bit weights and four-bit gradient sums. [Training protocol](../../ASCII-CEILING.md) · [Direct, master and streamed Q4](../../benchmarks/q4-start256/README.md)

## The long adaptive runs

The three seed columns count complete correct answers at that round. The last column pools the 32 assessments ending at that round, with the same number of questions per seed. The 675 frozen questions recur. The 168 fresh questions change between rounds and may recur. Totals count assessments across seeds, including repeats.

| Round | Panel | 4201 | 4202 | 4203 | Right / total | Wrong | Net | Accuracy | Score | 32 rounds |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 128 | Frozen | 369 | 363 | 295 | 1,027/2,025 | 998 | +29 | 50.72% | +1.43 | -8.13 |
| 128 | Fresh | 102 | 93 | 77 | 272/504 | 232 | +40 | 53.97% | +7.94 | -7.04 |
| 192 | Frozen | 404 | 391 | 381 | 1,176/2,025 | 849 | +327 | 58.07% | +16.15 | +11.35 |
| 192 | Fresh | 94 | 106 | 98 | 298/504 | 206 | +92 | 59.13% | +18.25 | +12.64 |
| 256 | Frozen | 429 | 419 | 378 | 1,226/2,025 | 799 | +427 | 60.54% | +21.09 | +17.69 |
| 256 | Fresh | 101 | 107 | 98 | 306/504 | 198 | +108 | 60.71% | +21.43 | +20.78 |
| 320 | Frozen | 453 | 438 | 390 | 1,281/2,025 | 744 | +537 | 63.26% | +26.52 | +24.43 |
| 320 | Fresh | 112 | 111 | 92 | 315/504 | 189 | +126 | 62.50% | +25.00 | +25.46 |
| 384 | Frozen | 478 | 437 | 396 | 1,311/2,025 | 714 | +597 | 64.74% | +29.48 | +30.86 |
| 384 | Fresh | 124 | 116 | 96 | 336/504 | 168 | +168 | 66.67% | +33.33 | +31.20 |
| 448 | Frozen | 491 | 497 | 410 | 1,398/2,025 | 627 | +771 | 69.04% | +38.07 | +38.09 |
| 448 | Fresh | 124 | 125 | 106 | 355/504 | 149 | +206 | 70.44% | +40.87 | +38.58 |
| 512 | Frozen | 521 | 508 | 417 | 1,446/2,025 | 579 | +867 | 71.41% | +42.81 | +41.27 |
| 512 | Fresh | 128 | 133 | 101 | 362/504 | 142 | +220 | 71.83% | +43.65 | +43.22 |

At 512 the seeds got 521, 508 and 417 frozen questions right. The average hides a 104-answer spread. On the last 32 rounds, fresh performance was positive in all three seeds. The [original statistical checks](../DENSE512.md) have yet to establish a plateau.

### How often did answers change?

Each [row](transitions.csv) sums 32 consecutive round-to-round comparisons on the same frozen item IDs. A change from wrong to right counts once as acquired, and a reversal counts once as lost. **Net learning** is acquired minus lost. A single correction increases the answer net by two points and net learning by one. Repeated flips can cancel.

| Rounds | Stayed right | Acquired | Lost | Stayed wrong | Net learning |
|---|---:|---:|---:|---:|---:|
| 97–128 | 22,710 | 7,056 | 6,821 | 28,213 | +235 |
| 161–192 | 30,390 | 5,687 | 5,596 | 23,127 | +91 |
| 225–256 | 32,583 | 5,549 | 5,523 | 21,145 | +26 |
| 289–320 | 35,104 | 5,212 | 5,175 | 19,309 | +37 |
| 353–384 | 37,470 | 4,930 | 4,878 | 17,522 | +52 |
| 417–448 | 40,632 | 4,110 | 4,092 | 15,966 | +18 |
| 481–512 | 41,967 | 3,803 | 3,770 | 15,260 | +33 |

## What changed by skill?

![Signed score heatmap across all 21 skills and seven matched time windows](skills.svg)

Each cell pools **32 rounds** ending at the listed checkpoint. Each skill has 768 fresh observations per window. Frozen counts use 3,072 observations per skill, except needle retrieval with 3,360. The total weights each answer equally. Positive and negative signs indicate which side of 50% the score falls on.

<details>
<summary>All 21 skills with exact signed scores, frozen / fresh</summary>

| Skill | 128 | 192 | 256 | 320 | 384 | 448 | 512 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Numbered word | -92.71 / -86.72 | -81.71 / -71.09 | -41.54 / -35.68 | -9.83 / -8.85 | +3.52 / +6.51 | +10.81 / +15.89 | +20.31 / +24.22 |
| Exact copy | +47.72 / +44.53 | +94.01 / +90.10 | +94.92 / +91.67 | +93.23 / +91.41 | +92.58 / +85.16 | +94.21 / +90.89 | +95.51 / +95.05 |
| String equality | -0.13 / -3.65 | -4.10 / +0.78 | -7.29 / +1.04 | -2.99 / +1.82 | -4.95 / +0.52 | +1.82 / -2.86 | +9.31 / +9.64 |
| Counting | -72.66 / -70.57 | -67.64 / -68.49 | -65.10 / -57.81 | -57.94 / -63.28 | -50.65 / -50.52 | -51.17 / -46.35 | -48.05 / -45.05 |
| Alphabetical order | -16.21 / -21.61 | +38.74 / +31.51 | +59.51 / +57.81 | +75.46 / +72.14 | +82.49 / +74.48 | +82.75 / +82.03 | +82.49 / +77.60 |
| Arithmetic | -97.66 / -96.09 | -96.16 / -92.97 | -91.67 / -89.32 | -75.33 / -66.15 | -40.49 / -33.85 | -16.54 / -7.29 | -1.63 / +8.07 |
| Story arithmetic | -84.44 / -80.73 | -71.03 / -74.74 | -46.88 / -51.56 | -5.60 / -21.35 | +30.08 / +22.40 | +48.11 / +33.59 | +56.77 / +53.39 |
| Reading | -7.75 / -10.16 | +2.08 / 0 | +2.93 / +4.17 | +4.30 / +5.99 | +3.65 / -4.43 | +21.68 / +15.89 | +29.04 / +29.95 |
| Pattern repetition | +99.61 / +99.74 | +99.87 / +99.74 | +99.74 / +99.48 | +99.87 / +99.74 | +99.80 / +100.00 | +99.87 / +100.00 | +99.48 / +99.22 |
| Wildcard | +20.90 / +13.54 | +61.46 / +56.77 | +62.76 / +68.49 | +65.23 / +65.36 | +65.56 / +63.28 | +69.01 / +69.53 | +71.48 / +74.48 |
| Prefix or suffix | +38.02 / +35.94 | +88.41 / +86.72 | +92.84 / +89.84 | +92.12 / +88.54 | +96.29 / +94.53 | +93.03 / +94.01 | +95.31 / +92.71 |
| Variables | -31.90 / -34.11 | -4.43 / +3.65 | +12.04 / +26.82 | +20.38 / +22.40 | +37.63 / +42.45 | +48.76 / +55.99 | +50.72 / +60.16 |
| List position | +21.09 / +29.95 | +68.55 / +81.25 | +70.51 / +85.68 | +81.71 / +89.06 | +86.91 / +90.36 | +88.15 / +95.57 | +92.06 / +92.97 |
| Brackets | +97.40 / +96.88 | +98.37 / +99.22 | +95.31 / +95.31 | +98.24 / +98.44 | +98.63 / +98.18 | +98.37 / +98.18 | +95.18 / +94.79 |
| Path checking | -58.79 / -57.55 | -55.66 / -61.20 | -53.65 / -57.03 | -54.62 / -55.99 | -54.49 / -57.03 | -52.93 / -55.99 | -54.56 / -55.47 |
| Chat revision | -10.29 / -11.46 | -1.69 / +1.30 | -4.10 / -0.78 | -8.40 / -5.99 | -4.75 / +3.39 | +40.62 / +39.84 | +58.27 / +54.95 |
| Table lookup | -100.00 / -100.00 | -92.77 / -92.19 | -88.15 / -90.89 | -92.06 / -89.06 | -90.23 / -90.36 | -85.87 / -89.58 | -87.43 / -85.68 |
| Needle retrieval | -91.61 / -92.19 | -90.06 / -90.10 | -83.39 / -78.65 | -82.20 / -78.12 | -78.04 / -75.00 | -71.43 / -71.35 | -69.29 / -57.55 |
| Tool selection | +98.44 / +99.22 | +97.72 / +97.92 | +98.70 / +98.18 | +97.98 / +99.48 | +98.24 / +98.70 | +98.70 / +97.14 | +98.11 / +98.44 |
| Paired tool calls | +60.09 / +68.49 | +93.36 / +93.75 | +93.42 / +94.27 | +96.42 / +97.14 | +97.20 / +96.09 | +97.72 / +97.92 | +97.72 / +97.92 |
| Weather choice | +17.97 / +28.65 | +70.51 / +73.44 | +80.08 / +85.42 | +87.11 / +91.93 | +89.39 / +90.36 | +94.53 / +97.14 | +86.13 / +87.76 |
| All answers | -8.13 / -7.04 | +11.35 / +12.64 | +17.69 / +20.78 | +24.43 / +25.46 | +30.86 / +31.20 | +38.09 / +38.58 | +41.27 / +43.22 |

</details>

The fresh panel at 512 alone had 24/24 correct on repeating patterns and 3/24 on table lookup. The longer windows show how consistently this gap appeared. Exact answers alone cannot tell us which operations the model used.

## Round 256 from scratch

The three seed columns below show the numbers correct on **frozen / fresh**. Totals and net include every measured seed. The normalized score requires all three. For instance, a score of zero and a missing seed have different meanings. One missing seed prevents a three-seed comparison.

| Method | 4201 | 4202 | 4203 | Seeds | Frozen | Net | Score | Fresh | Net | Score |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Adaptive practice | 429 / 101 | 419 / 107 | 378 / 98 | 3/3 | 1,226/2,025 | +427 | +21.09 | 306/504 | +108 | +21.43 |
| Uniform BF16 | 434 / 110 | 431 / 105 | 411 / 95 | 3/3 | 1,276/2,025 | +527 | +26.02 | 310/504 | +116 | +23.02 |
| Q4 + FP32 master | 421 / 101 | 416 / 103 | 428 / 111 | 3/3 | 1,265/2,025 | +505 | +24.94 | 315/504 | +126 | +25.00 |
| Direct Q4 | 347 / 86 | 331 / 89 | 376 / 92 | 3/3 | 1,054/2,025 | +83 | +4.10 | 267/504 | +30 | +5.95 |
| Streamed Q4 | 355 / 95 | 375 / 98 | 382 / 89 | 3/3 | 1,112/2,025 | +199 | +9.83 | 282/504 | +60 | +11.90 |
| Q1 / Q4 sums | 336 / 86 | 295 / 79 | 331 / 79 | 3/3 | 962/2,025 | -101 | -4.99 | 244/504 | -16 | -3.17 |
| Q2 / Q4 sums | 4 / 1 | 4 / 1 | 1 / 0 | 3/3 | 9/2,025 | -2007 | -99.11 | 2/504 | -500 | -99.21 |
| Q3 / Q4 sums | 91 / 21 | 61 / 11 | 64 / 20 | 3/3 | 216/2,025 | -1593 | -78.67 | 52/504 | -400 | -79.37 |
| Q3 / Q8 sums | 72 / 14 | 55 / 9 | 90 / 20 | 3/3 | 217/2,025 | -1591 | -78.57 | 43/504 | -418 | -82.94 |
| Q3 / BF16 sums | 61 / 14 | 59 / 16 | 90 / 28 | 3/3 | 210/2,025 | -1605 | -79.26 | 58/504 | -388 | -76.98 |
| Q3 / FP32 sums | 65 / 13 | 53 / 13 | 76 / 13 | 3/3 | 194/2,025 | -1637 | -80.84 | 39/504 | -426 | -84.52 |
| Q4 / Q4 sums | 321 / 82 | 342 / 84 | 342 / 88 | 3/3 | 1,005/2,025 | -15 | -0.74 | 254/504 | +4 | +0.79 |
| q5-sum4 | — | — | — | 0/3 | — | — | — | — | — | — |
| q6-sum4 | — | — | — | 0/3 | — | — | — | — | — | — |
| q7-sum4 | — | — | — | 0/3 | — | — | — | — | — | — |
| q8-sum4 | — | — | — | 0/3 | — | — | — | — | — | — |

### Did a longer run reverse the early result?

| Method | Round 16 | Round 128 | Round 256 | Score at 256 |
|---|---:|---:|---:|---:|
| Uniform BF16 | 189/2,025 | 1,097/2,025 | 1,276/2,025 | +26.02 |
| Q1 / Q4 sums | 147/2,025 | 874/2,025 | 962/2,025 | -4.99 |
| Q2 / Q4 sums | 19/2,025 | 18/2,025 | 9/2,025 | -99.11 |
| Q4 / Q4 sums | 185/2,025 | 865/2,025 | 1,005/2,025 | -0.74 |

With Q4 gradient sums, Q1 reached 962 correct and Q2 reached 9 out of 2,025 frozen assessments. Q2 stayed near the bottom across all three seeds. These measurements alone cannot distinguish an optimization issue from a limitation of the representation. [Original 16-round results](../../benchmarks/low16/README.md)

## Round 272 after a round-256 fork

These models inherited 256 rounds of learning, then trained for 16 more. Totals refer to the final assessment only. The paired learning-rate and batch variants have uneven seed coverage. The CSV shows all rounds 257–272. The three small-first variants have no published endpoint in this snapshot. [Continuation experiments](../../benchmarks/matrix/README.md) · [Batch order](../../benchmarks/cycles/README.md)

<details>
<summary>All 34 continuations with measured totals and coverage gaps</summary>

| Method | 4201 | 4202 | 4203 | Seeds | Frozen | Net | Score | Fresh | Net | Score |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| constant | 431 / 110 | 434 / 106 | 379 / 94 | 3/3 | 1,244/2,025 | +463 | +22.86 | 310/504 | +116 | +23.02 |
| double | 401 / 96 | 387 / 102 | 368 / 88 | 3/3 | 1,156/2,025 | +287 | +14.17 | 286/504 | +68 | +13.49 |
| half | 446 / 111 | 437 / 108 | 402 / 97 | 3/3 | 1,285/2,025 | +545 | +26.91 | 316/504 | +128 | +25.40 |
| quarter | 456 / 110 | 443 / 114 | 406 / 98 | 3/3 | 1,305/2,025 | +585 | +28.89 | 322/504 | +140 | +27.78 |
| eighth | 463 / 114 | 447 / 112 | 409 / 97 | 3/3 | 1,319/2,025 | +613 | +30.27 | 323/504 | +142 | +28.17 |
| sixteenth | 460 / 116 | 445 / 110 | 394 / 95 | 3/3 | 1,299/2,025 | +573 | +28.30 | 321/504 | +138 | +27.38 |
| fp16-fp32 | 455 / 110 | 445 / 113 | 406 / 98 | 3/3 | 1,306/2,025 | +587 | +28.99 | 321/504 | +138 | +27.38 |
| fp32-fp32 | 454 / 110 | 443 / 113 | 407 / 98 | 3/3 | 1,304/2,025 | +583 | +28.79 | 321/504 | +138 | +27.38 |
| fp32-fp64 | 454 / 110 | 444 / 113 | 408 / 98 | 3/3 | 1,306/2,025 | +587 | +28.99 | 321/504 | +138 | +27.38 |
| q1-bf16 | 418 / 104 | 424 / 100 | 380 / 95 | 3/3 | 1,222/2,025 | +419 | +20.69 | 299/504 | +94 | +18.65 |
| Q1 / Q4 sums | 422 / 102 | 424 / 101 | 381 / 94 | 3/3 | 1,227/2,025 | +429 | +21.19 | 297/504 | +90 | +17.86 |
| q2-bf16 | 417 / 104 | 411 / 100 | 362 / 91 | 3/3 | 1,190/2,025 | +355 | +17.53 | 295/504 | +86 | +17.06 |
| Q2 / Q4 sums | 420 / 103 | 410 / 99 | 361 / 92 | 3/3 | 1,191/2,025 | +357 | +17.63 | 294/504 | +84 | +16.67 |
| q2-sum8 | 418 / 104 | 411 / 99 | 362 / 89 | 3/3 | 1,191/2,025 | +357 | +17.63 | 292/504 | +80 | +15.87 |
| Q4 + FP32 master | 454 / 113 | 445 / 113 | 408 / 98 | 3/3 | 1,307/2,025 | +589 | +29.09 | 324/504 | +144 | +28.57 |
| Direct Q4 | 451 / 110 | 450 / 115 | 403 / 97 | 3/3 | 1,304/2,025 | +583 | +28.79 | 322/504 | +140 | +27.78 |
| q4-grad | 456 / 110 | 449 / 110 | 411 / 92 | 3/3 | 1,316/2,025 | +607 | +29.98 | 312/504 | +120 | +23.81 |
| q4-moments | 458 / 109 | 447 / 115 | 403 / 95 | 3/3 | 1,308/2,025 | +591 | +29.19 | 319/504 | +134 | +26.59 |
| q4-both | 457 / 112 | 448 / 115 | 403 / 97 | 3/3 | 1,308/2,025 | +591 | +29.19 | 324/504 | +144 | +28.57 |
| q4-recompute | 457 / 112 | 448 / 115 | 403 / 97 | 3/3 | 1,308/2,025 | +591 | +29.19 | 324/504 | +144 | +28.57 |
| q4-serial | 451 / 110 | 450 / 115 | 403 / 97 | 3/3 | 1,304/2,025 | +583 | +28.79 | 322/504 | +140 | +27.78 |
| Streamed Q4 | 457 / 112 | 448 / 115 | 403 / 97 | 3/3 | 1,308/2,025 | +591 | +29.19 | 324/504 | +144 | +28.57 |
| Q4 / Q4 sums | 455 / 113 | 447 / 113 | 400 / 98 | 3/3 | 1,302/2,025 | +579 | +28.59 | 324/504 | +144 | +28.57 |
| q4-sum8 | 454 / 111 | 450 / 114 | 401 / 95 | 3/3 | 1,305/2,025 | +585 | +28.89 | 320/504 | +136 | +26.98 |
| step-high-first | 462 / 114 | 446 / 112 | — | 2/3 | 908/1,350 | +466 | — | 226/336 | +116 | — |
| step-low-first | 463 / 114 | 446 / 112 | — | 2/3 | 909/1,350 | +468 | — | 226/336 | +116 | — |
| round-high-first | 457 / 114 | 445 / 109 | — | 2/3 | 902/1,350 | +454 | — | 223/336 | +110 | — |
| round-low-first | 456 / 113 | 445 / 112 | — | 2/3 | 901/1,350 | +452 | — | 225/336 | +114 | — |
| big-fixed | 456 / 116 | 443 / 110 | — | 2/3 | 899/1,350 | +448 | — | 226/336 | +116 | — |
| big-high | 455 / 116 | 442 / 110 | 403 / 97 | 3/3 | 1,300/2,025 | +575 | +28.40 | 323/504 | +142 | +28.17 |
| big-low | 454 / 116 | 442 / 110 | — | 2/3 | 896/1,350 | +442 | — | 226/336 | +116 | — |
| small-fixed | — | — | — | 0/3 | — | — | — | — | — | — |
| small-high | — | — | — | 0/3 | — | — | — | — | — | — |
| small-low | — | — | — | 0/3 | — | — | — | — | — | — |

</details>

## Q1 through Q8 by training history

[Next test, Q1 → Q2 → Q3 → Q4](../PRECISION-LADDER.md). On all three Q1 parents the first conversion preserved every decoded matrix weight. [First-stage rate comparisons](../TRANSFER-RATES.md) cover the initial switch. Later stages remain separate.

![Signed frozen scores from scratch, conversion only and late switching](precision.svg)

[Precision totals and coverage](precision.csv). At Q2, the models trained from scratch scored 9/2,025. Converting trained weights yielded 657/2,025. Switching the trained models to Q2 and continuing for 16 rounds yielded 1,191/2,025. Each answers a different question. Prior training, learning rate, practice selection and rounding all matter when interpreting these columns.

### Changing precision during evaluation

Here the original adaptive models already trained through round 256. The same three checkpoints are read at different precisions. The table covers frozen questions only.

| Weights | 4201 | 4202 | 4203 | Right / total | Wrong | Net | Score |
|---|---:|---:|---:|---:|---:|---:|---:|
| FP32 | 429 | 419 | 378 | 1,226/2,025 | 799 | +427 | +21.09 |
| Q1 | 26 | 4 | 18 | 48/2,025 | 1977 | -1929 | -95.26 |
| Q2 | 252 | 220 | 185 | 657/2,025 | 1368 | -711 | -35.11 |
| Q3 | 429 | 421 | 371 | 1,221/2,025 | 804 | +417 | +20.59 |
| Q4 | 426 | 424 | 376 | 1,226/2,025 | 799 | +427 | +21.09 |
| Q5 | 432 | 416 | 377 | 1,225/2,025 | 800 | +425 | +20.99 |
| Q6 | 429 | 420 | 378 | 1,227/2,025 | 798 | +429 | +21.19 |
| Q7 | 430 | 422 | 380 | 1,232/2,025 | 793 | +439 | +21.68 |
| Q8 | 429 | 419 | 379 | 1,227/2,025 | 798 | +429 | +21.19 |

[Q1–Q8 measurements](../../benchmarks/q4-study/widths256.csv) · [Storage and changed answers](../formats256/README.md)

The last two columns below apply each conversion to the end of separate constant-rate and quarter-rate continuations. FP32 and BF16 serve as references. These positions share the same checkpoints within each column.

| Format | 128 | 192 | 256 | Right at 256 | Net at 256 | 272 constant | 272 quarter |
|---|---:|---:|---:|---:|---:|---:|---:|
| fp32 | +1.43 | +16.15 | +21.09 | 1,226/2,025 | +427 | +22.86 | +28.89 |
| bf16 | +1.43 | +16.15 | +21.09 | 1,226/2,025 | +427 | +22.86 | +28.89 |
| sym8 | +1.63 | +16.54 | +21.19 | 1,227/2,025 | +429 | +22.86 | +29.09 |
| sym4 | +1.14 | +17.14 | +21.09 | 1,226/2,025 | +427 | +22.07 | +29.38 |
| q4_k | +1.83 | +16.35 | +21.19 | 1,227/2,025 | +429 | +22.37 | +28.69 |
| mixed_k | +1.53 | +17.04 | +21.09 | 1,226/2,025 | +427 | +22.77 | +28.79 |

## Does adding passes help at 512?

These are **separate FP32 replays** of the single-pass checkpoints. Their one-pass totals differ slightly from the training evaluator. Compare like with like within this table. The number in each row gives the number of traversals. The inner variants repeat blocks 3–6 only.

| Method | 4201 | 4202 | 4203 | Seeds | Frozen | Net | Score | Fresh | Net | Score |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| full1 | 519 / 131 | 507 / 127 | 417 / 106 | 3/3 | 1,443/2,025 | +861 | +42.52 | 364/504 | +224 | +44.44 |
| inner1 | 519 / 131 | 507 / 127 | 417 / 106 | 3/3 | 1,443/2,025 | +861 | +42.52 | 364/504 | +224 | +44.44 |
| full2 | 480 / 119 | 463 / 117 | 406 / 103 | 3/3 | 1,349/2,025 | +673 | +33.23 | 339/504 | +174 | +34.52 |
| inner2 | 418 / 108 | 457 / 114 | 397 / 98 | 3/3 | 1,272/2,025 | +519 | +25.63 | 320/504 | +136 | +26.98 |
| inner3 | 291 / 75 | 359 / 85 | 286 / 76 | 3/3 | 936/2,025 | -153 | -7.56 | 236/504 | -32 | -6.35 |
| full3 | 436 / 112 | 439 / 107 | 391 / 97 | 3/3 | 1,266/2,025 | +507 | +25.04 | 316/504 | +128 | +25.40 |
| inner5 | 168 / 43 | 178 / 47 | 159 / 36 | 3/3 | 505/2,025 | -1015 | -50.12 | 126/504 | -252 | -50.00 |
| full4 | 419 / 107 | 405 / 94 | 347 / 84 | 3/3 | 1,171/2,025 | +317 | +15.65 | 285/504 | +66 | +13.10 |
| inner4 | 226 / 54 | 241 / 62 | 219 / 59 | 3/3 | 686/2,025 | -653 | -32.25 | 175/504 | -154 | -30.56 |
| inner7 | 104 / 35 | 133 / 34 | 113 / 27 | 3/3 | 350/2,025 | -1325 | -65.43 | 96/504 | -312 | -61.90 |

The models trained to choose when to stop have results through **24 rounds**. They have no 128-round measurement in this snapshot. [Controlled loop replay](../LOOP-SCOPE.md) · [Trained stopping results](../SIGNED-SCORES.md)

## Reproduce the report

The [scoring code](../../../sss/signed.py) reads aggregate outcomes. No optimizer updates, blind examples or changes to qualification criteria are involved. Inputs are [three-seed adaptive histories](../dense512/rounds.csv), [uniform histories](../../benchmarks/uniform256/rounds.csv), [Q4 histories](../../benchmarks/q4-start256/README.md), [low-bit counts and proofs](../long-inputs), [continuations](../../benchmarks/matrix/rounds.csv), [post-training formats](../formats256/formats.csv), [continuation formats](../../benchmarks/q4-study/codecs272.csv), width conversions and the separate loop replay. Each study keeps its own denominator. Pooling all studies would count some checkpoints many times.

From the repository root, choose a new directory. The public build uses Python only.

```sh
python3 -m unittest sss_tests.test_long_scores
python3 -m tools.residual.long_chart new-signed-report
```

The optional [private verifier](../../../tools/residual/long_receipt.py) checks one finalized independent copy at round 128 or 256, including its sidecar, decoded model identity, optimizer, lesson sequence, fresh panels, per-skill totals and prior answer transitions. The published inputs contain counts and fingerprints. No private checkpoint or question text is required to rebuild the charts.

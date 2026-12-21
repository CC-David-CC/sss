# ASCII School results matrix

The 30.48M dense runs use the same 21 skills. Every score is a whole-answer match. The frozen panel has 675 questions and each fresh panel has 168. Blind tests remain closed. All runs here are research candidates.

Read horizontally within each section. Peak MiB is the maximum PyTorch allocation across training and evaluation. The separate training column excludes evaluation. GPU jobs overlap, so use the paired timing table for precision speed comparisons.

[Round metrics](rounds.csv) · [Skill results](skills.csv) · [Summary](summary.csv) · [Paired timings](timings.csv) · [Training protocol](../../ASCII-CEILING.md) · [Precision methods](../../ASCII-PRECISION.md)

## Random initialization

Each row starts from scratch. A first round measures startup and memory. It gives little information about eventual accuracy. The Q3 matrices store three-bit codes and one FP32 scale per 32 weights. Q3 sums vary independently. Every packed sum is expanded for arithmetic.

Final scores are listed in seed order. Fresh accuracy and prior wins lost are averaged over the displayed rounds and seeds.

| Mode | Seeds | Rounds | Final / 675 | Exact % | Fresh % | Lost / round | Train MiB | Peak MiB |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| bf16 | 4201/4202/4203 | 1–2 | 23 / 25 / 21 | 3.41 | 3.08 | 5.2 | 1056.8 | 1056.8 |
| q1-sum4 | 4201/4202/4203 | 1–2 | 24 / 25 / 30 | 3.90 | 1.98 | 0.8 | 838.5 | 838.5 |
| q2-sum4 | 4201/4202/4203 | 1–2 | 18 / 12 / 22 | 2.57 | 1.29 | 0.0 | 838.6 | 838.6 |
| q3-bf16 | 4201/4202/4203 | 1–2 | 22 / 31 / 27 | 3.95 | 2.88 | 8.7 | 886.5 | 886.5 |
| q3-fp32 | 4201/4202/4203 | 1–2 | 22 / 23 / 25 | 3.46 | 3.08 | 6.2 | 948.1 | 948.1 |
| q3-sum4 | 4201/4202/4203 | 1–2 | 23 / 25 / 24 | 3.56 | 3.17 | 10.2 | 845.2 | 845.2 |
| q3-sum8 | 4201/4202/4203 | 1–2 | 23 / 31 / 24 | 3.85 | 2.98 | 6.8 | 860.8 | 860.8 |
| q4-direct | 4201/4202/4203 | 1–2 | 23 / 27 / 21 | 3.51 | 2.98 | 8.8 | 1071.8 | 1071.8 |
| q4-master | 4201/4202/4203 | 1–2 | 23 / 22 / 22 | 3.31 | 3.47 | 4.3 | 1192.4 | 1192.4 |
| q4-stream | 4201/4202/4203 | 1–2 | 32 / 25 / 22 | 3.90 | 2.88 | 4.8 | 381.4 | 417.0 |
| q4-sum4 | 4201/4202/4203 | 1–2 | 28 / 25 / 23 | 3.75 | 2.88 | 3.8 | 845.9 | 845.9 |

## Full-weight continuation

Every branch inherits its seed’s round 256 adaptive model. The next 16 rounds have matched practice selections. Precision trials use a quarter of the original learning rate. The constant control uses 0.00055. The sixteenth through double settings are multiples of that control.

Final scores are listed in seed order. Fresh accuracy and prior wins lost are averaged over the displayed rounds and seeds.

| Mode | Seeds | Rounds | Final / 675 | Exact % | Fresh % | Lost / round | Train MiB | Peak MiB |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| big-high | 4201/4202/4203 | 257–272 | 455 / 442 / 403 | 64.20 | 64.79 | 17.3 | 1061.2 | 1061.2 |
| constant | 4201/4202/4203 | 257–272 | 431 / 434 / 379 | 61.43 | 61.53 | 49.9 | 1057.7 | 1057.7 |
| double | 4201/4202/4203 | 257–272 | 401 / 387 / 368 | 57.09 | 55.56 | 70.7 | 1057.7 | 1057.7 |
| eighth | 4201/4202/4203 | 257–272 | 463 / 447 / 409 | 65.14 | 64.94 | 17.1 | 1057.7 | 1057.7 |
| fp16-fp32 | 4201/4202/4203 | 257–272 | 455 / 445 / 406 | 64.49 | 64.89 | 26.9 | 1058.5 | 1058.5 |
| fp32-fp32 | 4201/4202/4203 | 257–272 | 454 / 443 / 407 | 64.40 | 64.83 | 26.9 | 1345.6 | 1345.6 |
| fp32-fp64 | 4201/4202/4203 | 257–272 | 454 / 444 / 408 | 64.49 | 64.79 | 26.9 | 1469.3 | 1469.3 |
| half | 4201/4202/4203 | 257–272 | 446 / 437 / 402 | 63.46 | 64.09 | 37.6 | 1057.7 | 1057.7 |
| q1-bf16 | 4201/4202/4203 | 257–272 | 418 / 424 / 380 | 60.35 | 50.09 | 29.2 | 883.1 | 883.1 |
| q1-sum4 | 4201/4202/4203 | 257–272 | 422 / 424 / 381 | 60.59 | 49.81 | 29.4 | 838.5 | 838.5 |
| q2-bf16 | 4201/4202/4203 | 257–272 | 417 / 411 / 362 | 58.77 | 57.94 | 13.1 | 888.9 | 888.9 |
| q2-sum4 | 4201/4202/4203 | 257–272 | 420 / 410 / 361 | 58.81 | 57.97 | 12.9 | 841.6 | 841.6 |
| q2-sum8 | 4201/4202/4203 | 257–272 | 418 / 411 / 362 | 58.81 | 57.96 | 13.0 | 860.3 | 860.3 |
| q4-both | 4201/4202/4203 | 257–272 | 457 / 448 / 403 | 64.59 | 64.81 | 27.1 | 896.2 | 896.2 |
| q4-direct | 4201/4202/4203 | 257–272 | 451 / 450 / 403 | 64.40 | 64.66 | 27.4 | 1078.6 | 1078.6 |
| q4-grad | 4201/4202/4203 | 257–272 | 456 / 449 / 411 | 64.99 | 64.62 | 27.5 | 1019.4 | 1019.4 |
| q4-master | 4201/4202/4203 | 257–272 | 454 / 445 / 408 | 64.54 | 64.79 | 27.1 | 1197.5 | 1197.5 |
| q4-moments | 4201/4202/4203 | 257–272 | 458 / 447 / 403 | 64.59 | 64.62 | 27.1 | 953.9 | 953.9 |
| q4-recompute | 4201/4202/4203 | 257–272 | 457 / 448 / 403 | 64.59 | 64.81 | 27.1 | 481.9 | 481.9 |
| q4-serial | 4201/4202/4203 | 257–272 | 451 / 450 / 403 | 64.40 | 64.66 | 27.4 | 1078.4 | 1078.4 |
| q4-stream | 4201/4202/4203 | 257–272 | 457 / 448 / 403 | 64.59 | 64.81 | 27.1 | 383.1 | 421.3 |
| q4-sum4 | 4201/4202/4203 | 257–272 | 455 / 447 / 400 | 64.30 | 64.84 | 27.2 | 848.9 | 848.9 |
| q4-sum8 | 4201/4202/4203 | 257–272 | 454 / 450 / 401 | 64.44 | 64.77 | 26.9 | 867.5 | 867.5 |
| quarter | 4201/4202/4203 | 257–272 | 456 / 443 / 406 | 64.44 | 64.93 | 26.7 | 1057.7 | 1057.7 |
| sixteenth | 4201/4202/4203 | 257–272 | 460 / 445 / 394 | 64.15 | 64.31 | 9.9 | 1057.7 | 1057.7 |

Final scores are listed in seed order. Fresh accuracy and prior wins lost are averaged over the displayed rounds and seeds.

| Mode | Seeds | Rounds | Final / 675 | Exact % | Fresh % | Lost / round | Train MiB | Peak MiB |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| big-fixed | 4201/4202 | 257–272 | 456 / 443 | 66.59 | 67.00 | 17.8 | 1061.2 | 1061.2 |
| big-low | 4201/4202 | 257–272 | 454 / 442 | 66.37 | 67.04 | 18.2 | 1061.2 | 1061.2 |
| round-high-first | 4201/4202 | 257–272 | 457 / 445 | 66.81 | 66.98 | 17.7 | 1058.5 | 1058.5 |
| round-low-first | 4201/4202 | 257–272 | 456 / 445 | 66.74 | 67.08 | 18.1 | 1058.5 | 1058.5 |
| step-high-first | 4201/4202 | 257–272 | 462 / 446 | 67.26 | 67.15 | 17.3 | 1058.5 | 1058.5 |
| step-low-first | 4201/4202 | 257–272 | 463 / 446 | 67.33 | 67.09 | 17.4 | 1058.5 | 1058.5 |

## First-round size screen

These are independent starts with seed 4201 and the same 341,822 training tokens. The 8M, 125M and 400M names are approximate. See the separate MoE pilot below.

Final scores are listed in seed order. Fresh accuracy and prior wins lost are averaged over the displayed rounds and seeds.

| Mode | Seeds | Rounds | Final / 675 | Exact % | Fresh % | Lost / round | Train MiB | Peak MiB |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| dense125 q1-sum4 | 4201 | 1 | 21 | 3.11 | 2.98 | 0.0 | 2557.5 | 2557.5 |
| dense125 q4-stream | 4201 | 1 | 25 | 3.70 | 2.98 | 0.0 | 1127.5 | 1419.8 |
| dense125 q4-sum8 | 4201 | 1 | 16 | 2.37 | 3.57 | 0.0 | 2658.4 | 2658.4 |
| dense400 q1-sum4 | 4201 | 1 | 29 | 4.30 | 4.17 | 0.0 | 7136.5 | 7136.5 |
| dense400 q4-stream | 4201 | 1 | 20 | 2.96 | 2.98 | 0.0 | 3435.8 | 4267.3 |
| dense400 q4-sum8 | 4201 | 1 | 22 | 3.26 | 2.98 | 0.0 | 7457.1 | 7457.1 |
| dense8 q1-sum4 | 4201 | 1 | 0 | 0.00 | 0.00 | 0.0 | 381.7 | 381.7 |
| dense8 q4-stream | 4201 | 1 | 19 | 2.81 | 2.98 | 0.0 | 178.2 | 178.2 |
| dense8 q4-sum8 | 4201 | 1 | 24 | 3.56 | 3.57 | 0.0 | 385.0 | 385.0 |

## Paired training throughput

Both arms train all weights with FP32 parameters, gradients and AdamW. Each pair uses the same 256 examples in the same order. The first four pairs warm up the GPU and the next 20 balance execution order. Values are total training tokens divided by timed seconds. Other jobs shared the GPU. Test differences on an idle device before extrapolating.

| Seed | BF16 tokens/s | FP16 tokens/s |
| --- | ---: | ---: |
| 4201 | 52,207 | 52,062 |
| 4202 | 46,571 | 45,388 |
| 4203 | 41,218 | 40,403 |

## Related experiments

[Balanced curriculum at 256 rounds](../uniform256/curves.svg) · [Post-training conversion from Q1 to Q8](../q4-study/widths256.csv) · [Six MoE profiles and dense pilots](../geometry/training.csv) · [Model geometry explorer](../explorer/README.md)

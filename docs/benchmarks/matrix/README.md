# ASCII School results matrix

The 30.48M dense runs use the same 21 skills. Every score is a whole-answer match. The frozen panel has 675 questions and each fresh panel has 168. Blind tests remain closed. All runs here are research candidates.

Read horizontally within each section. Peak MiB is the maximum PyTorch allocation across training and evaluation. The separate training column excludes evaluation. GPU jobs overlap, so use the paired timing table for precision speed comparisons.

[Round metrics](rounds.csv) · [Skill results](skills.csv) · [Summary](summary.csv) · [Paired timings](timings.csv) · [Training protocol](../../ASCII-CEILING.md) · [Precision methods](../../ASCII-PRECISION.md)

## Random initialization

Each row starts from scratch. A first round measures startup and memory. It gives little information about eventual accuracy. The Q3 matrices store three-bit codes and one FP32 scale per 32 weights. Q3 sums vary independently. Every packed sum is expanded for arithmetic.

Final scores are listed in seed order. Fresh accuracy and prior wins lost are averaged over the displayed rounds and seeds.

| Mode | Seeds | Rounds | Final / 675 | Exact % | Fresh % | Lost / round | Train MiB | Peak MiB |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| bf16 | 4201/4202/4203 | 1 | 20 / 22 / 20 | 3.06 | 3.17 | 0.0 | 1056.8 | 1056.8 |
| q1-sum4 | 4201/4202/4203 | 1 | 6 / 1 / 1 | 0.40 | 0.20 | 0.0 | 837.0 | 837.0 |
| q2-sum4 | 4201/4202/4203 | 1 | 0 / 0 / 0 | 0.00 | 0.20 | 0.0 | 838.6 | 838.6 |
| q3-bf16 | 4201/4202/4203 | 1 | 21 / 23 / 24 | 3.36 | 2.78 | 0.0 | 886.5 | 886.5 |
| q3-fp32 | 4201/4202/4203 | 1 | 20 / 21 / 17 | 2.86 | 2.38 | 0.0 | 948.1 | 948.1 |
| q3-sum4 | 4201/4202/4203 | 1 | 21 / 24 / 24 | 3.41 | 3.37 | 0.0 | 843.7 | 843.7 |
| q3-sum8 | 4201/4202/4203 | 1 | 23 / 18 / 19 | 2.96 | 2.78 | 0.0 | 860.2 | 860.2 |
| q4-direct | 4201/4202/4203 | 1 | 23 / 23 / 20 | 3.26 | 2.58 | 0.0 | 1070.4 | 1070.4 |
| q4-master | 4201/4202/4203 | 1 | 20 / 22 / 17 | 2.91 | 3.37 | 0.0 | 1190.8 | 1190.8 |
| q4-stream | 4201/4202/4203 | 1 | 20 / 20 / 18 | 2.86 | 2.78 | 0.0 | 381.4 | 417.0 |
| q4-sum4 | 4201/4202/4203 | 1 | 21 / 20 / 19 | 2.96 | 2.78 | 0.0 | 845.9 | 845.9 |

## Full-weight continuation

Every branch inherits its seed’s round 256 adaptive model. The next 16 rounds have matched practice selections. Precision trials use a quarter of the original learning rate. The constant control uses 0.00055. The sixteenth through double settings are multiples of that control.

Final scores are listed in seed order. Fresh accuracy and prior wins lost are averaged over the displayed rounds and seeds.

| Mode | Seeds | Rounds | Final / 675 | Exact % | Fresh % | Lost / round | Train MiB | Peak MiB |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| constant | 4201/4202/4203 | 257–272 | 431 / 434 / 379 | 61.43 | 61.53 | 49.9 | 1057.7 | 1057.7 |
| double | 4201/4202/4203 | 257–272 | 401 / 387 / 368 | 57.09 | 55.56 | 70.7 | 1057.7 | 1057.7 |
| eighth | 4201/4202/4203 | 257–272 | 463 / 447 / 409 | 65.14 | 64.94 | 17.1 | 1057.7 | 1057.7 |
| half | 4201/4202/4203 | 257–272 | 446 / 437 / 402 | 63.46 | 64.09 | 37.6 | 1057.7 | 1057.7 |
| q1-bf16 | 4201/4202/4203 | 257–272 | 418 / 424 / 380 | 60.35 | 50.09 | 29.2 | 883.1 | 883.1 |
| q1-sum4 | 4201/4202/4203 | 257–272 | 422 / 424 / 381 | 60.59 | 49.81 | 29.4 | 838.5 | 838.5 |
| q4-both | 4201/4202/4203 | 257–272 | 457 / 448 / 403 | 64.59 | 64.81 | 27.1 | 896.2 | 896.2 |
| q4-direct | 4201/4202/4203 | 257–272 | 451 / 450 / 403 | 64.40 | 64.66 | 27.4 | 1078.6 | 1078.6 |
| q4-grad | 4201/4202/4203 | 257–272 | 456 / 449 / 411 | 64.99 | 64.62 | 27.5 | 1019.4 | 1019.4 |
| q4-master | 4201/4202/4203 | 257–272 | 454 / 445 / 408 | 64.54 | 64.79 | 27.1 | 1197.5 | 1197.5 |
| q4-moments | 4201/4202/4203 | 257–272 | 458 / 447 / 403 | 64.59 | 64.62 | 27.1 | 953.9 | 953.9 |
| q4-recompute | 4201/4202/4203 | 257–272 | 457 / 448 / 403 | 64.59 | 64.81 | 27.1 | 481.9 | 481.9 |
| q4-serial | 4201/4202/4203 | 257–272 | 451 / 450 / 403 | 64.40 | 64.66 | 27.4 | 1078.4 | 1078.4 |
| q4-stream | 4201/4202/4203 | 257–272 | 457 / 448 / 403 | 64.59 | 64.81 | 27.1 | 383.1 | 421.3 |
| q4-sum8 | 4201/4202/4203 | 257–272 | 454 / 450 / 401 | 64.44 | 64.77 | 26.9 | 867.5 | 867.5 |
| quarter | 4201/4202/4203 | 257–272 | 456 / 443 / 406 | 64.44 | 64.93 | 26.7 | 1057.7 | 1057.7 |
| sixteenth | 4201/4202/4203 | 257–272 | 460 / 445 / 394 | 64.15 | 64.31 | 9.9 | 1057.7 | 1057.7 |

Final scores are listed in seed order. Fresh accuracy and prior wins lost are averaged over the displayed rounds and seeds.

| Mode | Seeds | Rounds | Final / 675 | Exact % | Fresh % | Lost / round | Train MiB | Peak MiB |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| fp16-fp32 | 4201/4202 | 257–272 | 455 / 445 | 66.67 | 67.30 | 26.9 | 1058.5 | 1058.5 |
| q2-bf16 | 4201/4202 | 257–272 | 417 / 411 | 61.33 | 60.97 | 12.2 | 888.9 | 888.9 |
| q2-sum4 | 4201/4202 | 257–272 | 420 / 410 | 61.48 | 61.03 | 12.0 | 841.6 | 841.6 |
| q2-sum8 | 4201/4202 | 257–272 | 418 / 411 | 61.41 | 61.03 | 12.2 | 860.3 | 860.3 |
| q4-sum4 | 4201/4202 | 257–272 | 455 / 447 | 66.81 | 67.28 | 27.2 | 848.9 | 848.9 |

Final scores are listed in seed order. Fresh accuracy and prior wins lost are averaged over the displayed rounds and seeds.

| Mode | Seeds | Rounds | Final / 675 | Exact % | Fresh % | Lost / round | Train MiB | Peak MiB |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| fp32-fp32 | 4201 | 257–272 | 454 | 67.26 | 67.00 | 29.4 | 1345.4 | 1345.4 |
| fp32-fp64 | 4201 | 257–272 | 454 | 67.26 | 66.93 | 29.4 | 1469.3 | 1469.3 |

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

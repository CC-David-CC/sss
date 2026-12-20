# Which updates survive four-bit rounding?

The 30M reference trainer uses FP32 weights with BF16 mixed computation. The larger ASCII MoE host uses the same optimizer precision. These measurements concern the dense model only.

## A small update can accumulate

Replay the first round after checkpoint 256. Record weight-code changes after the first AdamW step, verify the full round's candidate digest, then compare with the saved round-272 endpoint. Count changes relative to the same starting matrix values across 30,474,240 matrix entries. Norms and buffers are excluded.

| Seed | Rate | 4-bit after one step | After 64 steps | After 1,024 steps |
| --- | --- | ---: | ---: | ---: |
| 4201 | Original | 0.655% | 23.506% | 59.798% |
| 4201 | Quarter | 0.164% | 6.559% | 24.469% |
| 4202 | Original | 0.656% | 22.671% | 59.058% |
| 4202 | Quarter | 0.163% | 6.530% | 23.673% |

These are symmetric groups of 32 with fixed starting scales, rounded to the nearest integer from -7 to 7. [Seed 4201](benchmarks/precision4201.json) and [seed 4202](benchmarks/precision4202.json) also include recalibrated codes, scale changes and higher precisions. Code changes alone say nothing about answer quality.

## Same checkpoint, different weight representations

[Detailed counts by skill, loss, gains, losses and weight bytes](benchmarks/roundquant.json). Every row covers 675 validation questions. We dequantize the matrices and use the same BF16 autocast scorer. The FP32 column describes storage, not full FP32 arithmetic. Norm parameters stay FP32. GGML Q4_K and Q6_K use the reference functions in the recorded GGML library. Mixed K uses Q6_K for attention and the tied embedding, Q4_K for feed-forward weights. It is our explicit mixed policy, not Unsloth UD-Q4_K_XL. The latter uses [architecture-specific choices](https://unsloth.ai/docs/models/qwen3.5/gguf-benchmarks). These are weight-format experiments, not deployment speed tests.

| Seed | Rate | Round | FP32 | BF16 | Sym8 | Sym4 | Q4_K | Mixed K |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 4201 | constant | 271 | 442 | 442 | 442 | 442 | 445 | 441 |
| 4201 | constant | 272 | 431 | 431 | 431 | 430 | 432 | 430 |
| 4202 | constant | 271 | 419 | 419 | 420 | 421 | 422 | 420 |
| 4202 | constant | 272 | 434 | 434 | 434 | 432 | 432 | 435 |
| 4201 | quarter | 271 | 448 | 448 | 449 | 453 | 451 | 448 |
| 4201 | quarter | 272 | 456 | 456 | 456 | 458 | 452 | 455 |
| 4202 | quarter | 271 | 443 | 443 | 443 | 447 | 447 | 443 |
| 4202 | quarter | 272 | 443 | 443 | 444 | 442 | 447 | 445 |

Q4_K uses 17,176,576 bytes and mixed K uses 18,545,152 bytes for parameter payloads, compared with 121,931,776 in FP32. These figures exclude model metadata, runtime buffers and optimizer state. Small differences in totals can conceal changed answers. Compare individual gains and losses before selecting a format.

## Training branches

Both branches start from the same original round-256 checkpoint. Both use a quarter learning rate, identical balanced batches and symmetric groups of 32 with FP32 scales. The master branch keeps FP32 matrices, computes gradients using reconstructed Q4 values, applies them to the master weights and rounds again. The direct branch stores packed 4-bit codes and scales between updates with stochastic rounding. It retains no FP32 master matrices. It still uses temporary expanded matrices for computation, FP32 AdamW moments and unquantized norm parameters. These are full-weight continuations, not from-scratch Q4 runs.

Use the [continuation recipe](ASCII-RELIABILITY.md) with modes `q4-master` and `q4-direct`. For the original and quarter controls, evaluate saved checkpoints or replay the recorded lesson order. Set the deterministic workspace before launching CUDA.

```sh
export CUBLAS_WORKSPACE_CONFIG=:4096:8
python3 -m sss_integration.ascii_precision "$BANK" "$PARENT" "$OUT" changes.json --seed "$SEED"
python3 -m sss_integration.ascii_round_quant "$BANK" "$GGML_LIBRARY" "$CHECKPOINT"
python3 -m sss_integration.ascii_quant_replay "$BANK" "$GGML_LIBRARY" "$OUT/quarter/$SEED" results --seed "$SEED" --end 272 --mode quarter --parent "$PARENT"
```

Here PARENT is the original round-256 checkpoint and OUT contains the paired control branches. Replay requires a matching candidate digest and identical original frozen decisions before writing any round's aggregate scores. Blind questions remain unscored.

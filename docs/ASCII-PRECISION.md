# Which updates survive four-bit rounding?

[Overall results matrix](benchmarks/matrix/README.md) · [Round metrics](benchmarks/matrix/rounds.csv) · [All 21 skills](benchmarks/matrix/skills.csv) · [Small-model screens](benchmarks/dense-screen/README.md) · [Alternating rates and batch sizes](benchmarks/cycles/README.md)

The 30M reference trainer uses FP32 weights with BF16 mixed computation. The larger ASCII MoE host uses the same optimizer precision. These measurements concern the dense model only.

## Q1 through Q8 on the same frozen questions

![Weight storage and exact answers at each width](benchmarks/q4-study/widths256.svg)

[Per-skill results for all three seeds](benchmarks/q4-study/widths256.csv) cover 567 combinations of skill, format and checkpoint. Each converted model started from its original 30.48M dense round 256 checkpoint. The FP32-weight baseline reproduced every recorded answer classification. All formats ran through the same BF16-autocast evaluator. Each of the 675 questions requires an exact answer.

Q4 matched the mean control score of 408.67 but changed 12 correctness decisions per seed on average. Q3 averaged 407 with 29 changed decisions. Q7 scored highest at 410.67. A two-answer difference on three checkpoints does not demonstrate that quantizing improves accuracy. Q1 and Q2 suffered large drops with this conversion recipe. Training at low precision is a separate experiment.

Q1 stores one sign per weight and a mean absolute value per 32 entries. Q2 through Q8 use signed symmetric rounding with an absolute maximum scale per 32 entries, keeping zero explicit. Q2 thus has three representable values. All scales and normalization weights remain FP32. Each scale adds one bit per matrix entry on average. Payload size counts the packed codes, scales and unquantized parameters. No timing claim follows from this reference conversion. The loss column repeats the checkpoint-wide validation loss on each skill row.

Generate the three private width reports next to dense256.json produced by the plateau command. The trusted original checkpoints require matching SHA-256 sidecars. Use NumPy with the PyTorch host.

```sh
export CUBLAS_WORKSPACE_CONFIG=:4096:8
for seed in 4201 4202 4203
do
  python3 -m sss_integration.ascii_widths "$BANK" "$CHECKPOINTS/dense${seed}r256/checkpoint.pt" > "$OUT/widths$seed.json"
done
python3 -m sss.suites.ascii_school.width_report "$OUT" docs/benchmarks/q4-study/widths256.csv
```

## Packed accumulation experiments

Use the same matched update protocol with q4-both, q4-sum8, q4-sum4, q1-bf16 and q1-sum4. All use BF16 moment storage and full-model expansion. The sums are stored between microbatches. For packed sums the previous sum is unpacked, added to the new contribution in FP32, then rounded and repacked after each microbatch. Global norm clipping and AdamW use expanded values. Q1 uses deterministic sign projection with mean magnitude per 32 weights. Q4 uses the existing direct stochastic projection. Differences across weight formats also include this rounding difference.

## What changed across three seeds

![Exact answers and memory for four matched continuations](benchmarks/q4-study/comparison.svg)

Each seed branched from its own round 256 checkpoint. Every branch used the same balanced practice within a seed for 16 rounds. The original rate was 0.00055. All other branches used 0.0001375. Frozen scores below count exact answers at round 272. Stable counts require a correct answer in every one of the 16 rounds. Fresh scores average independently generated probes over those rounds.

| Training method | Exact by seed 4201, 4202, 4203 | Mean stable of 675 | Mean fresh of 168 | Mean lost per round |
| --- | --- | ---: | ---: | ---: |
| Original rate | 431, 434, 379 | 236.0 | 103.4 | 49.9 |
| Quarter rate | 456, 443, 406 | 337.0 | 109.1 | 26.7 |
| Q4 with FP32 master | 454, 445, 408 | 337.0 | 108.9 | 27.1 |
| Direct Q4 | 451, 450, 403 | 333.0 | 108.6 | 27.4 |

Reducing the learning rate improved stability in all three seeds. Direct Q4 ended within seven answers of the quarter-rate control in every seed. This short continuation cannot establish equivalence, performance from scratch, a plateau or qualification.

Direct Q4 saved 84.4% of stored weight and buffer bytes and 28.1% of checkpoint bytes. Peak allocation rose about 2.1%. The reference trainer expands all matrices into FP32 for each update, uses BF16 autocast and retains FP32 gradients and AdamW moments. The optimizer alone used 243,863,752 bytes. The packed format uses 32 weights per FP32 scale and stochastic rounding for direct updates. The master variant keeps an additional FP32 matrix copy. Peak means the highest PyTorch allocation recorded across the 16 rounds for each seed, averaged across seeds. Concurrent GPU jobs can affect throughput.

Download [rounds](benchmarks/q4-study/rounds.csv), [skills](benchmarks/q4-study/skills.csv), [retention](benchmarks/q4-study/summary.csv) and [memory in bytes](benchmarks/q4-study/memory.csv).

From the repository root, with ROOT containing the four mode directories and their seed histories through round 272, BANK pointing to the original curriculum and OUT an empty report directory, regenerate the comparison with the training environment.

```sh
set -eu
for seed in 4201 4202 4203
do
  python3 -m sss.suites.ascii_school.update_report "$ROOT" "$BANK" "$seed" 272 constant quarter q4-master q4-direct > "$OUT/q4-$seed.json"
  python3 -m sss_integration.ascii_memory "$ROOT" "$OUT/q4-$seed.json" > "$OUT/mem$seed.json"
done
python3 -m sss.suites.ascii_school.precision_report "$OUT" docs/benchmarks/q4-study
python3 -m sss.suites.ascii_school.precision_chart
```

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

## Isolating the cost of expanding weights

[Matched allocation receipts](benchmarks/q4-study/phases258.csv) cover seed 4201 and two updates of 64 optimizer steps each following round 256. All seven branches target direct Q4 at the quarter rate. The last two branches ran in a new process for round 258. Each row uses decimal MB of allocated CUDA tensors, rounded to the nearest MB. Driver memory, allocator reserves, other processes, checkpoint loading and startup are outside this measurement.

| Method | Round 257 training | Round 258 training | Round 257 including scoring |
| --- | ---: | ---: | ---: |
| Ordinary direct Q4 | 1128 | 1128 | 1128 |
| Serial AdamW, FP32 state | 1127 | 1128 | 1127 |
| BF16 gradient sums | 1063 | 1063 | 1063 |
| BF16 moments | 995 | 999 | 995 |
| Both BF16 changes | 932 | 931 | 932 |
| Both plus activation recomputation | 501 | 500 | 501 |
| Both plus recomputation and one block expanded | 399 | 399 | 440 |

Serial AdamW updates one parameter tensor at a time after global clipping. The gradient experiment rounds each contribution and accumulated sum to BF16. The moments experiment stores the first and second moments in BF16 between steps. Each tensor update still uses FP32 arithmetic. The recomputation branch repeats each transformer block during backpropagation. The streaming branch also unpacks just the current block's matrices while retaining the tied embedding and small normalization parameters. Evaluation and the final weight digest still use expanded weights. The training receipt includes the final expansion for that digest. Earlier receipts recorded the maximum for the entire round and training alone. Blank evaluation-only peaks indicate unavailable measurements.

The last three branches produced identical SHA-256 candidate digests within each round. Expanding just one block saved 20.3% versus recomputation with all blocks expanded on the first round. Exact scores across the last three were 436 then 445. This short check establishes agreement on this trajectory. Shared GPU timings do not establish a speed advantage.

Use the continuation commands in [the reliability protocol](ASCII-RELIABILITY.md) for each of the seven mode names in the CSV. Stop at 257 and resume to 258 for q4-recompute and q4-stream. Generate the matched report with the commands below. The report requires identical candidate hashes for the three BF16 branches, equal parent histories and matched selections and evaluation panels.

```sh
python3 -m unittest sss_tests.test_phase_report sss_integration.test_ascii_low_state
python3 -m sss.suites.ascii_school.phase_report "$ROOT" 4201 258 > phase258.json
```

## Learning rate follow-up

The dense control warms up for 64 steps to 0.00055. All rate probes branch at round 256 with identical AdamW history and balanced practice. The constant, half, quarter, eighth, sixteenth and double modes use 0.00055, 0.000275, 0.0001375, 0.00006875, 0.000034375 and 0.0011 respectively. These continuation tests cannot tell us which rate is best from initialization. Compare fresh and familiar answers, loss and stable counts alongside endpoint accuracy. A low forgetting rate alone can also indicate a model that rarely changes.

## What changes when deploying a trained checkpoint?

[All 576 evaluations with 21 skill columns](benchmarks/q4-study/codecs272.csv) cover six formats on every round from 257 to 272 for three seeds and two rates. Each checkpoint was rebuilt from the original round 256 parent. Each candidate hash, the exact set of correctly answered questions before conversion and the original skill counts had to match. The evaluator uses BF16 autocast for every format. The labels describe the stored weights, with FP32 normalization retained. No blind examples were used.

| Storage | Parameter MB | Mean exact, original rate | Mean exact, quarter rate | Quarter rate gained | Quarter rate lost |
| --- | ---: | ---: | ---: | ---: | ---: |
| FP32 | 121.93 | 412.17 | 429.92 | 0 | 0 |
| BF16 | 60.98 | 412.17 | 429.92 | 0 | 0 |
| Symmetric 8 | 34.32 | 412.10 | 429.67 | 0.79 | 1.04 |
| Symmetric 4 | 19.08 | 412.04 | 430.15 | 5.46 | 5.23 |
| Q4_K | 17.18 | 412.75 | 430.06 | 4.42 | 4.27 |
| Mixed K | 18.55 | 412.25 | 429.98 | 2.27 | 2.21 |

Here gained and lost count differences from FP32 **at the same checkpoint**. Each mean covers 48 evaluations with substantial dependence between adjacent rounds. Mixed K spent 1.37 MB more than Q4_K to keep more individual answers unchanged. The average net change was small for both. Mixed K uses Q6_K for embeddings and attention projections, Q4_K elsewhere on matrices. It is a custom comparison, with no claim of reproducing any publisher's XL recipe.

Run the replay command above for every seed and both schedules. Store each set of receipts under RESULTS/ARM/SEED. Set LIB_SHA to the SHA-256 digest of the GGML library used by the replay. Run the command for each arm and combine the CSV files with one header.

```sh
python3 -m sss.suites.ascii_school.codec_report "$ROOT/$ARM" "$RESULTS" "$ARM" 272 "$LIB_SHA"
```

## Longer block memory check

[All seven methods on seed 4201 through round 272](benchmarks/q4-study/phases272.csv) show identical candidate hashes among the three BF16-state methods at every one of 16 checkpoints. Peak training allocations were 935.7 MB for ordinary BF16 accumulation and moments, 504.9 MB with recomputation, and 399.3 MB with streamed blocks. Scoring raised the streamed peak to 441.8 MB. The three methods finished at 457/675. This agreement concerns the memory optimizations within one precision setting. It does not establish equivalence between BF16 and FP32 training. Regenerate with the phase report above using end round 272. For streaming and recomputation, record separate evaluation peaks from 259 onward.

## Q4 from random initialization

The optional dense trainer can pack the shared random initialization before the first training example. Each mode has an independent continuation contract. The original FP32 initialization digest identifies the common source and the packed initialization digest identifies the actual starting candidate. Both are private checkpoint metadata. Each run uses balanced practice and the original 64-step warmup. Keep the original unquantized balanced run for the same seed as the reference. No promotion criteria change.

```sh
export CUBLAS_WORKSPACE_CONFIG=:4096:8 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
for mode in q4-direct q4-master q4-stream
do
  python3 -m sss_integration.ascii_research "$BANK" "$ROOT/$mode/$SEED" \
    --balanced --start-q4 "$mode" --seed "$SEED" --until "$LOOK"
done
```

Use seeds 4201, 4202 and 4203 and increase LOOK to resume each independent directory. Generate the same plateau reports as for dense training. Direct and master use FP32 AdamW. Streaming uses BF16 sums and moment storage, which changes the arithmetic as well as the memory footprint. Direct versus master isolates the two matrix update designs including their different rounding methods. The block replay above isolates memory at fixed arithmetic.

For the restart check on llm-60, seed 4201 ran q4-stream to round 2 continuously and separately to round 1 then round 2 in a fresh process. Both rounds matched on weight hashes, training loss, validation loss, fresh loss, exact scores, fresh scores and familiar scores. Both matched the unquantized balanced baseline on seed initialization, selected practice hashes, cumulative tokens and fresh panels. The first two streaming scores were 20 and 32 of 675. These are restart checks only.

## Three-seed results and further comparisons

[Experiment atlas](benchmarks/explorer/README.md) · [Rate chart](benchmarks/rates/comparison.svg) · [Six rate summaries](benchmarks/rates/summary.csv) · [Rate comparisons per round](benchmarks/rates/rounds.csv) · [Per-skill changes](benchmarks/rates/skills.csv) · [Three-seed memory receipts](benchmarks/q4-study/three-seed-phases.csv)

The six-rate comparison gave the highest round 272 score to 0.00006875 in each seed, with 463, 447 and 409 correct. The average was 439.67 of 675. The smallest rate, 0.000034375, kept 374 answers consistently correct through all 16 rounds versus 359 with the eighth rate and 236 with the original rate. Quarter and eighth rates averaged 109.08 and 109.10 fresh answers of 168. The close fresh scores warrant further comparison at longer exposure. These are matched continuations, with no test of the optimal rate from initialization.

All 48 checkpoint hashes agreed across whole-model BF16-state direct Q4, activation recomputation and streamed Q4. Maximum training allocations were 939.7, 505.3 and 401.7 MB respectively. Streaming still used up to 441.8 MB when including validation. The final three-seed scores were 457, 448 and 403 for each method.

Use update_report with the six modes constant, half, quarter, eighth, sixteenth and double for each seed. Save results as rates4201.json through rates4203.json in OUT, then run the following.

```sh
python3 -m sss.suites.ascii_school.rate_report "$OUT" docs/benchmarks/rates
python3 -m sss.suites.ascii_school.rate_chart
python3 -m sss_integration.ascii_atlas
```

## Separating sign changes from scale changes

[Seed 4201 training results](benchmarks/q4-study/packed4201.csv) · [Q4 sums](benchmarks/q4-study/q1-sum4-4201.json) · [BF16 sums](benchmarks/q4-study/q1-bf16-4201.json)

Converting the 429-answer checkpoint directly to Q1 yielded 26 correct. After 16 rounds using Q4 gradient sums, only 70 out of 30,474,240 signs differed, while all 952,320 group magnitudes and 8,704 normalization weights differed. Swapping only the updated signs into the original conversion yielded 27 correct. Swapping only the updated magnitudes yielded 347. Updated magnitudes and normalization weights restored 422 with either set of signs. With BF16 sums the corresponding result was 418. Equal totals can mask different answers. This test uses a single seed and the known evaluation panel. It does not establish that a binary model learns well from scratch.

For each terminal Q1 checkpoint use `python3 -m sss_integration.ascii_binary_split BANK PARENT TRIAL`. Each input checkpoint requires its SHA-256 sidecar. For Q2 runs, use the update modes q2-sum4, q2-sum8 and q2-bf16. Each uses the symmetric three-level projection and retains the same BF16 optimizer storage. Additional balanced research shapes are selected with `--dense-shape dense8`, `dense125` or `dense400`. The option `--start-packed` accepts the supported packed weight and gradient combinations.

## Direct Q3 and matched arithmetic

[Overall results matrix](benchmarks/matrix/README.md) with downloadable per-round and per-skill measurements. Each row names the seeds that finished its observation interval. Compare the same seeds and training history. The scratch and continuation scores answer different questions.

The direct Q3 experiment starts with the same random 30.48M weights for each accumulator within a seed. The initial projection rounds to the nearest of seven signed levels, including zero. After each update, stochastic rounding chooses between adjacent levels and the new packed matrix replaces the previous one. The checkpoint saves the rounding generator and codes. There is no FP32 master for these matrices. Each group of 32 entries uses 12 code bytes and four scale bytes. The effective storage for these matrices is four bits per entry. The implementation expands weights during training, keeps the normalization weights in FP32 and stores both AdamW moments in BF16 between steps. Arithmetic uses BF16 mixed compute and temporary FP32 buffers.

| Mode | Persistent gradient sum | Bits per entry including scales |
| --- | --- | ---: |
| q3-sum4 | Q4 with FP32 scale per 32 entries | 5 |
| q3-sum8 | Q8 with FP32 scale per 32 entries | 9 |
| q3-bf16 | BF16 | 16 |
| q3-fp32 | FP32 | 32 |

The packed accumulators expand and round after each microbatch. BF16 rounds the incoming gradient before adding it. These settings affect cumulative gradient storage. They do not specify the tensor core multiply precision. Measured peak allocation also includes expanded weights, activations and optimizer work buffers.

Run from the repository root with the sealed ASCII School bank. Give each mode and seed an independent directory. The first two calls verify restoration. Increase the observation boundary as the study continues. Keep promotion disabled for these research runs.

```sh
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 CUBLAS_WORKSPACE_CONFIG=:4096:8
mkdir -p "$TIMES"
for seed in 4201 4202 4203
do
  python3 -m sss_integration.ascii_pair_time "$BANK" "$TIMES/time$seed.json" --seed "$seed"
  for mode in q3-sum4 q3-sum8 q3-bf16 q3-fp32
  do
    for target in 1 2 16
    do
      python3 -m sss_integration.ascii_research "$BANK" "$Q3/$mode/$seed" \
        --seed "$seed" --balanced --start-packed "$mode" --until "$target"
    done
  done
done
python3 -m sss.suites.ascii_school.results_matrix "$UPDATES" "$UNIFORM" "$SIZES" \
  "$LOW" "$Q3" "$Q4" --until 2 --times "$TIMES" --output "$OUT/matrix"
```

UPDATES holds round-256 forks grouped by update mode and seed, with the constant control complete through 272. UNIFORM holds balanced seeds directly. LOW, Q3 and Q4 hold fresh packed runs grouped by mode then seed. SIZES holds dense8, dense125 and dense400 grouped by shape, mode and seed. The matrix omits unfinished observations, checks common initialization within a shape, and verifies the sequence of lessons, fresh panels and token counts. SSS records the completed intervals separately from the timing experiment.

For the higher-precision continuation study, fork each seed using the same update procedure as the learning-rate trials. The quarter control uses BF16 mixed compute. The fp16-fp32 arm uses FP16 mixed compute and fixed loss scaling by 128 with unscaling before clipping. The fp32-fp32 and fp32-fp64 arms use FP32 computation with full matmul precision. Only fp32-fp64 sums microbatch gradients in FP64, then converts once to FP32 before clipping. All four keep FP32 parameters and optimizer states and use the standard BF16 evaluation path.

## How broad was the learning-rate sweep?

For the 30.48M reference the 64-step linear warmup starts at 0.00000859375 and reaches 0.00055. Converting the round-256 checkpoints to Q1 through Q8 does not involve further training. The direct Q3 starts use the same warmup. The packed continuation trials use 0.0001375 after the fork. The reference 2.90B MoE peak is 0.00015.

The [six-rate experiment](benchmarks/rates/summary.csv) covers a 32-fold range in three matched continuations per rate. The 0.00006875 branches led on frozen endpoint accuracy. Their fresh advantage over 0.0001375 was only about 0.01 percentage point. These experiments concern later training.

Selected published pretraining rates give useful comparison points. They do not establish universal bounds.

| Study | Configuration | Reported rate |
| --- | --- | ---: |
| [GPT-3, Table 2.1](https://arxiv.org/pdf/2005.14165#page=8) | 175B and 125M | 0.00006 and 0.0006 |
| [Pythia, Table 1](https://arxiv.org/pdf/2304.01373#page=2) | 12B and 70M | 0.00012 and 0.001 |
| [BitNet, Table 5](https://arxiv.org/pdf/2310.11453#page=13) | 30B and 125M | 0.0004 and 0.0024 |
| [Spectra, TriLM configuration](https://arxiv.org/pdf/2407.12327#page=23) | 99M and 190M, early then later peak | 0.0024 then 0.0015 |

BitNet discusses updates to latent weights. Direct packed SSS training instead rounds the updated matrices back into codes. Differences in optimizer, batch, schedule and representation make 0.0024 a useful experimental comparison point with no assurance of stability or improvement.

## Early training and late continuation

[The 256-round follow-up](benchmarks/q4-start256/README.md) compares frozen, stable and fresh answers with peak allocation across all twelve runs.

[Q4 from initialization](benchmarks/q4-start32/README.md) follows three seeds and four training methods through 32 rounds. The [schedule experiment](benchmarks/cycles/README.md) isolates learning rate order and batch grouping after round 256. See the [controls](benchmarks/controls.md) for comparisons that still mix several effects.

In the [continuation matrix](benchmarks/matrix/README.md), BF16 and FP16 mixed compute finished with 456 / 443 / 406 and 455 / 445 / 406 correct. At the matching FP32 compute setting, changing gradient sums from FP32 to FP64 gave 454 / 443 / 407 and 454 / 444 / 408. The FP64 arm gained one answer in each of the latter two seeds and lost none on the final frozen panel relative to FP32 sums. This measures only the 16-round continuation. It provides little evidence for a practical benefit from FP64 accumulation.

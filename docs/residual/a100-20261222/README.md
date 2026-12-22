# ASCII School on A100 · 22 December 2026

**All nine 30.48M runs finished three rounds from scratch.** One pass and two fully trained passes tied on the frozen questions. Training both passes took 45% longer and retained more previously correct answers. Training only the last of two passes ended with zero exact answers in all three seeds.

[Round records](depth.csv) · [Per-skill results](skills.csv) · [Optimizer comparison](optimizers.csv) · [All 115 categories](coverage.csv) · [Attempt ledger](attempts.csv)

![The one-pass and two-pass models tied at 86 frozen answers. The one-pass model took 96.8 seconds on average versus 140.5 seconds for both passes.](learning.svg)

These are early learning measurements. The [historical pause](../PAUSE-20261221.md) recorded rounds 2,944, 2,880 and 2,880; the resumed [longer study](../dense3072/README.md) has since reached round 3,072 on all three seeds. The A100 work used a separate practice bank and separate starting weights. No model qualified for promotion in this screen, and three rounds cannot establish a learning ceiling.

## Where the tie came from

Each seed used the same starting weights across conditions. All nine runs received identical ordered lessons and matching evaluation panels at each round. Each pass executes all eight shared blocks. The model adds the input again for the second pass. In the last-pass-only condition, the first pass contributes state while its gradient path is cut.

| Passes trained | Seed | Frozen /675 | Fresh /168 | Familiar /168 | Retained | Gained | Lost | Training seconds |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| One of one | 4201 | 25 | 6 | 10 | 8 | 17 | 17 | 88.4 |
| One of one | 4202 | 31 | 9 | 9 | 11 | 20 | 13 | 111.8 |
| One of one | 4203 | 30 | 6 | 5 | 9 | 21 | 17 | 90.1 |
| Both of two | 4201 | 28 | 4 | 7 | 9 | 19 | 15 | 163.5 |
| Both of two | 4202 | 25 | 8 | 4 | 15 | 10 | 11 | 126.2 |
| Both of two | 4203 | 33 | 7 | 8 | 15 | 18 | 16 | 131.7 |
| Last of two | 4201 | 0 | 0 | 0 | 0 | 0 | 0 | 120.5 |
| Last of two | 4202 | 0 | 0 | 0 | 0 | 0 | 0 | 90.6 |
| Last of two | 4203 | 0 | 0 | 0 | 0 | 0 | 0 | 119.6 |

All counts above are for round three. Retention compares the same frozen item IDs with round two. The one-pass model kept 28 of 75 and gained 58. Two fully trained passes kept 39 of 81 and gained 47. The tie hides different behavior. Both got over half their correct answers from the equality skill alone.

| Passes trained | Frozen correct /2,025 | Signed score | Fresh correct /504 | Frozen loss | Train tokens/s | Decode tokens/s | Peak training GiB |
|---|---:|---:|---:|---:|---:|---:|---:|
| One of one | 86 | −91.51 | 21 | 1.057 | 10,593 | 92.5 | 1.61 |
| Both of two | 86 | −91.51 | 19 | 1.072 | 7,299 | 47.4 | 2.68 |
| Last of two | 0 | −100.00 | 0 | 2.695 | 9,301 | 46.1 | 1.61 |

- Each exact answer requires every supervised token to match under teacher forcing. The totals count repeated evaluations across seeds. Frozen questions stay fixed. Fresh questions change each round. Familiar questions come from the first training round. The [signed convention](../signed-long/README.md) awards +1 or −1 and scales the mean by 100. Zero means 50% correct.
- Loss is mean token negative log likelihood in nats, averaged equally across seeds at round three. Training throughput divides all tokens by training seconds across rounds. Decode is the mean of nine short, uncached greedy measurements per condition. Peak is the maximum recorded training allocation. Concurrent jobs make timings descriptive.
- The last-pass-only model got one frozen answer right in round one across the three seeds. Its round-three zero is an observed score. Missing or failed jobs contribute no scores.
- **Next test.** Keep one pass as the speed control. Compare it to full two-pass training at matched elapsed time, with a separate equal-update comparison. Check whether the retention difference survives more rounds before increasing depth.

## One more round with four optimizers

All 12 runs used the round-three one-pass parent for their seed. Each started with a new optimizer, the same 2,048 distinct lessons within seed, 30,482,944 trainable weights and learning rate 0.00055. The mean starting loss was 1.06666. The four methods used different update counts and compute.

| Method | Steps or closures | Examples processed | Mean seconds | End loss | Exact before /63 | Exact after /63 |
|---|---:|---:|---:|---:|---:|---:|
| Mini-batch AdamW | 64 | 2,048 | 29.17 | 0.96771 | 3 | 1 |
| Full-batch AdamW | 1 | 2,048 | 18.16 | 1.63379 | 3 | 2 |
| Full-batch Muon-style step | 1 | 2,048 | 20.15 | 1.03100 | 3 | 2 |
| L-BFGS | 2 closures | 4,096 | 44.03 | 1.06666 | 3 | 3 |

**The 21-question optimizer probe contains earlier practice.** Reconstructing the split from the practice bank confirmed zero overlap with that round's 2,048 lessons. The parents had already seen 6, 12 and 5 probe items for seeds 4201, 4202 and 4203. The [per-seed records](optimizers.csv) include those counts. Keep this probe separate from fresh generalization.

Mini-batch AdamW lowered probe loss in all three seeds while exact hits fell in aggregate. The Muon-style arm uses five Newton–Schulz iterations on hidden matrices and AdamW for the other parameters. The shared rate and different workloads limit conclusions about optimizer choice.

## Other results from the backup

- **Initialization.** The [GPU study](geometry.csv) and a [separate CPU replication](geometry-cpu.csv) each recorded 120 observations across three seeds, five initializations and eight steps. Sampled initialization had the lowest mean GPU transfer loss at step eight, 3.753 versus 3.786 for random. All five scored 0/63 exact transfer answers.
- **Programmed features.** [Synthesized circuits](circuits.csv) matched the internal feature on 75/75 inputs in each seed. The bypass matched 0/75. Both produced the same total of 6/75 correct longer compositions. Preserving an internal feature did not establish useful routing.
- **Learning paths.** [Branch selection](trajectories.csv) and [leave-one-parent-out calibration](calibration.csv) report three parents. These are small diagnostics. [Additional scores](probes.csv) cover 537 aggregate panels across 87 jobs with a verified parent. Join by job to the ledger. Entry 0 denotes a top-level measure and positive entries follow the recorded arm order. Keep panels, seeds, backends and budgets separate.
- **Systems.** The [packed integer check](packed.csv) detected gate and layout errors on CPU and GPU. The [co-residency trial](sharing.csv) met its decode bound and missed its prompt-processing bound. Its 2B model is separate from the 30M study.

## What finished

The [first queue](queue.csv) recorded 14 successful jobs, six failures and one blocked review. Five retries passed. The serial initialization retry was still marked running at export. Its original review remained blocked. The completed parallel replication above has its own records.

The [catalog ledger](attempts.csv) records **209 completed attempts** (144 GPU and 65 CPU) and **74 failed attempts**. Each completed result matched its recorded SHA-256. Of these, 121 referenced a 30M parent whose checkpoint, metadata and candidate digests matched the depth study. The other jobs include small fixtures and systems tests.

The [115-row matrix](coverage.csv) preserves the [original register](../RESEARCH.md). All 59 entries previously marked planned have at least one verified execution in this catalog. The other 56 retain their previous evidence labels. A blank count indicates a category outside this catalog. One job can cover multiple categories. Execution does not establish that an acceptance criterion was met.

## Verification and reproduction

The [depth runner](../../../sss_integration/ascii_depth_screen.py) at [c5ce0105](https://github.com/CC-David-CC/sss/commit/c5ce0105d1043942800046c12364c62c8b502740) used FP32, balanced practice, AdamW with a 64-update warmup to 0.00055, and batches of 32. Each of 27 rounds used 64 updates and 2,048 examples. Together these runs processed 9,227,448 tokens across 1,728 updates.

The backup passed gzip integrity checks. All 18 saved checkpoint files matched their SHA-256 sidecars for rounds two and three. The [checkpoint index](checkpoints.csv) separates file and metadata digests. This check read bytes only. It did not test a model restart. The export and backup agreed on all depth assessments, training receipts and catalog results. The blind evaluation stayed sealed.

| Input | SHA-256 |
|---|---|
| Backup | `16800e2ba15b0e51ffa423dd3da7cd4736aa486bbb93dd00f5f83dfffc8922e2` |
| Results ZIP | `6d8632f3b636fb5de82f4ca33d2fb5035d54747b3c0e16f0dcf600ef770fe589` |
| Bank manifest | `2e26f5026ae5a7f951b8a2e1fd9468b62dcb29e60a1a64094fe3309f96256a11` |

Rebuild the chart and test the public tables from the repository root with Python 3.11 or later.

```sh
python3 -m tools.residual.a100_chart docs/residual/a100-20261222/depth.csv > replay.svg
cmp replay.svg docs/residual/a100-20261222/learning.svg
python3 -m unittest tools.residual.test_a100_results
```

The [table importer](../../../tools/residual/a100_results.py) also supports a private replay using the original results ZIP and compressed practice bank. Give it a new output directory. It checks the pinned inputs and reconstructs the optimizer split without loading model files.

```sh
python3 -m tools.residual.a100_results "$RESULTS_ZIP" "$PRACTICE_GZ" replay-tables
```

Private exercise content, raw logs, weights and host configuration stay outside Git.

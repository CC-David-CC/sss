# ASCII School experiment explorer

[Can a memory survive a reset and still accept a correction?](coherence-lattice/README.md)
· [Six CPU diagnostics and controls](coherence-lattice/METHOD.md)

[A100 results, 22 December 2026](a100-20261222/README.md) · [30M learning curves](a100-20261222/learning.svg) · [115-category evidence matrix](a100-20261222/coverage.csv)

[First switches from Q1, signed scores and retention](PRECISION-LADDER.md)

[Q2 scale and rounding results](TERNARY-SCREEN.md) · [Learning rate at a switch](TRANSFER-RATES.md)

[Signed training scores, all 21 skills and coverage gaps through round 512](signed-long/README.md)

[Does another pass help? Three-seed signed scoring replay](SIGNED-SCORES.md)

[Q4 from scratch through round 256](../benchmarks/q4-start256/README.md)

[Attention supervision](ATTENTION.md) · [30M Q4 correction pilot](CORRECTION.md) · [Which row was copied?](ROW-SWAPS.md)

[Learning when to continue](LEARNED-LOOPS.md) · [Which blocks should repeat?](LOOP-SCOPE.md) · [Research map through ID 115](RESEARCH.md) · [Speed-first triage](TRIAGE.md) · [30M protection study](PROTECTION.md) · [Three-seed training on Tesla P4](P4.md) · [Rule controls](RULES.md) · [Bit sensitivity](BIT-SCREEN.md) · [Recurrent sensitivity](SENSITIVITY.md) · [Rate and depth on RTX 3070](RATE-DEPTH.md) · [512-round dense study](DENSE512.md) · [Lookup key replay](LOOKUP.md) · [Six weight formats](formats256/README.md)

[Source and isolation](ISOLATION.md) · [Numerical contract](CODEC.md) · [Fixture outcomes](fixture-v1/cpu.csv) · [Observer timing](fixture-v1/cpu-timing.csv) · [Unsubmitted 30M plan](fixture-v1/r4-plan.json)

## What the CPU fixture shows

A 13,408-parameter network trained on synthetic string equality and counting. Three separate initializations, 96 parent steps and four continuation rounds of four updates per arm. All arms start from the same parent within a seed. Every continuation was restarted after round one. AdamW is the control optimizer. The fixed rate is 0.0001375. Fresh evaluation uses 16 new examples each round. The frozen panel has 24 items, and the familiar panel has 16 previously taught examples. Training uses FP32 computation, scoring uses BF16. These are regression fixtures and do not estimate 30M accuracy or accelerator performance.

| Correction | Added bytes | Fresh delta in percentage points, seeds 4201 / 4202 / 4203 | Mean | Mean always correct of 24 |
| --- | ---: | --- | ---: | ---: |
| None | 0 | 0 / 0 / 0 | 0 | 4.00 |
| FP32 | 53,248 | +3.125 / −1.5625 / +1.5625 | +1.04 | 4.33 |
| FP16 | 26,624 | +3.125 / −1.5625 / +1.5625 | +1.04 | 4.33 |
| Q8 | 14,976 | +3.125 / −1.5625 / −1.5625 | 0 | 4.33 |
| Q4 | 8,320 | −3.125 / 0 / −3.125 | −2.08 | 5.33 |
| Q2 | 4,992 | −1.5625 / 0 / −1.5625 | −1.04 | 5.33 |

The original and converted parents averaged 7.67 and 7.33 correct on the same 24 frozen questions. FP32 feedback removed discarded error at this boundary. Its fresh gain totals two answers over 192 checks. Different seeds favored different treatments. The observations within a seed are dependent. No equivalence or optimizer superiority follows.

The CPU cost check repeated direct, FP32 and Q4 feedback with paired observer order. Per-round median training time with observation off and on was 75 / 94 ms, 88 / 101 ms and 97 / 121 ms. Median end-to-end fixture round time was 244 / 266 ms, 263 / 270 ms and 270 / 291 ms respectively. Candidate identities matched across instrumentation settings. CPU process RSS includes the interpreter. No device peak, activation peak or energy measurement is available. Data and model records stay outside the release.

## Reproduce privately

Use an independent checkout and fresh paths outside it. The reference CPU environment used Python 3.12, torch 2.10.0+cpu, NumPy, Matplotlib and Playwright Chromium. SSS core still needs only Python. Select an isolated CPU process and keep the original reports read-only. Set WORK to an empty private directory. The browser test accepts SSS_BROWSER for a local Chromium executable.

```sh
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python -m unittest discover -s sss_tests
python -m unittest sss_integration.test_ascii_residual
python -m sss_integration.ascii_residual_fixture "$WORK/smoke" --smoke
python -m sss_integration.ascii_residual_fixture "$WORK/measure"
python -m sss_integration.ascii_observer_cost "$WORK/measure" "$WORK/timing"
python -m tools.residual.aggregate "$WORK/measure" "$WORK/timing" "$WORK/aggregate"
python -m sss_integration.ascii_explorer "$WORK/measure" "$WORK/preview-v1"
python tools/residual/browser.py "$WORK/preview-v1" "$WORK/browser-v1"
python -m tools.residual.negative "$WORK/measure"
```

Open preview-v1/index.html directly. The offline companion uses the original HTML and PDF as immutable inputs. Keep the records directory with the page to preserve individual measurement links. New builds require a new destination. Run identities include the source revision. Actual time, RSS and serialized content digests can vary. Read the status table before making comparisons. The completed marker binds the final round to all previous measurement commits. Unfinished attempts do not enter the matched table. Inconsistent attempts are quarantined. A conflicting duplicate excludes that seed and treatment.

## Independent capacity gate

The 30.48M proposal covers 18 continuations and 288 arm-rounds. Each has 64 steps over 2,048 presentations, giving 18,432 updates and 589,824 presentations in total. The two checkpoint slots across all 18 runs would require at least 10,951,630,848 bytes before metadata, logs, parents and staging. This excludes RAM and workspace. The separate [RTX 3070 calibration](CORRECTION.md) measures one round per arm. Its cross-device parent replay differed on two answers. R4 has no queue submission or allocated capacity. No raw history or live pointer is an acceptable input. Select sealed independent parent copies and validate the manifests first.

## Research map and historical evidence

Open Research map in the generated preview and search by category number, phrase, section or evidence status. A numeric search selects exactly one ID. Follow Related to inspect a neighboring study. Export the filtered rows or save their manifest. The register in RESEARCH.md is the source for the view. The category tests reject missing or duplicate numbers, broken links, missing checks and unsupported status labels. The browser exercise checks reload, filtering, export and phone layout.

History uses five pinned CSV files. The importer checks each digest and reconciles 30,807 skill records against 1,467 rounds and all 51 published summaries. For the matched six-condition batch and rate analysis, seeds 4201 and 4202 cover rounds 257–272. Seed 4203 lacks four conditions at this snapshot. The fixed-rate batch effect on mean fresh exact counts was −0.5000 and −0.1875 answers per 168 respectively. The phase interaction was +0.1250 and −0.1875. This describes the archived means. Per-step execution logs and equality of all underlying training histories remain unverified.

The archived lookup diagnostic reports 255 constant initial predictions across 288 tables under reuse and 260 under independent generation. Both have zero all-six successes. Recomputing aggregate totals does not establish per-table sensitivity, response probabilities or a cause. Those analyses require the original records or a separate controlled replay.

## Quick screens

[Speed-first triage](TRIAGE.md) · [Three training-only direction grids](fixture-v1/directions-v1.json) · [Recurrent computation](RECURRENCE.md) · [Bit protection](PROTECTION.md)

For the scratch CPU diagnostics use a CPU-only Linux PyTorch environment, one assigned core, private temporary storage, 6 GiB or more available RAM and unique output directories. These commands invoke no scheduler or GPU.

```sh
taskset -c "$CORE" python -m sss_integration.ascii_protection "$WORK/prefix"
taskset -c "$CORE" python -m sss_integration.ascii_recurrent "$WORK/depth"
for seed in 4201 4202 4203
do
  taskset -c "$CORE" python -m sss_integration.ascii_fast_screen "$WORK/screen-$seed" --seed "$seed"
done
```

The 25-point grid compares two signed steps computed from the same original 30M initialization. One is the first clipped AdamW step. The second follows the negative gradient. Its size was normalized using the FP32 vector norm. The subsequent double-precision check found the second vector about 0.87% longer on seed 4201. Keep these exploratory and do not treat them as exactly matched lengths. The grid tests coefficients −0.25, 0, 0.25, 0.5 and 1 on each axis. The best measured point used only AdamW with coefficients 0.25, 1 and 0.25 respectively. This is a two-example, five-label practice batch, repeated across three initializations. At 6, 0 and 9 grid points respectively, the linear prediction indicated improvement for both examples but the combined measured loss increased. Training-side acceptance must measure the actual proposed step.

The Q8 gradient pair took 68,586,624 bytes including scales, compared with 243,863,552 bytes at FP32. The three pair cosines at FP32 were 0.24206, 0.18306 and 0.10626. At Q8 they were 0.24205, 0.18305 and 0.10626. Q2 gave 0.17792, 0.13572 and 0.07662. A two-gradient comparison cannot establish full-batch geometry preservation. All storage values are payloads, with other training memory excluded. These are separate from low-bit gradient accumulation and feedback.

The [second direction screen](fixture-v1/directions.json) recomputes both norms with FP64 accumulation and rejects differences in squared norm above one part per million. The same three starting identities, masks and packed gradient statistics matched within that host across the two versions. The winning coefficient remained unchanged for all three seeds. The original and replication hosts produced different initial model digests despite the same seed. Never pair their measurements. The research register uses CPU to mean partial fixture evidence, including restricted or reduced comparisons.

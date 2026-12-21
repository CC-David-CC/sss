# Residual precision, source and boundaries

Baseline `94cff2d1627d32c3d024682adfe67ed45f74f505` on CC-David-CC/sss, branch webos/ascii-ceiling. The separate clone excludes two unpublished Q2 diagnostic files. Neither is a dependency. The repository instructions in AGENTS.md require standalone SSS, optional runtime adapters, private raw data, preserved scores, unchanged promotion and authorized hosts. This work uses research records only.

## Source map at the pin

| File and symbol | Verified behavior |
| --- | --- |
| sss_integration/ascii_fork.py, fork | Checks the original assessment history, initial identity, checkpoint step, token count and candidate. Changes the intervention contract in the new run. The original helper alone does not seal a changing source. |
| sss/suites/ascii_school/interventions.py, boundary and multiplier | Late forks start after 256. Direct Q4 uses one quarter of the 0.00055 peak. The eighth-rate schedule belongs to another study. |
| sss_integration/ascii_research.py, run | Original policy, pool selection, ordered lesson hashes, prior validation, deterministic initial projection, protected IDs and alternating slots. The baseline fork does not record a separate post-conversion score. |
| sss_integration/ascii_school_cuda.py, Host.train, batches, materialize, make_opt | Microbatches share one supervised-token denominator per update. Default gradients are FP32. AdamW is fused, with betas 0.9 and 0.95, decay 0.1 and norm clip 1.0. The optimizer updates the decoded parameter in place. |
| sss_integration/ascii_q4.py, Q4.expand, before_step, encode, save and restore | Matrices expand from packed codes. Only q4-master replaces parameters before AdamW. Direct Q4 starts from the decoded matrix. A group contains 32 consecutive elements, a float32 maximum divided by seven and 16 packed bytes. First encoding rounds to nearest. Later direct encodings use the private rounding generator. Vectors stay dense. |
| sss_integration/ascii_packed.py, PackedSums.add and gradient_pack, ternary | Packed gradient accumulation uses the current step only. Gradient and ternary codecs are reusable for the correction state. |
| sss_integration/ascii_low_state.py, LowState.step and WideSums.finish | Gradient sums are consumed. The persistent first and second moments estimate gradient statistics. None of these paths stores the post-update weight error. |
| sss_integration/ascii_school_cuda.py, save_checkpoint, load_checkpoint and identity | A temporary file replaces a slot. A sidecar authenticates file integrity against the expected hash. The research runner switches head.json after writing the slot. A sidecar alone does not establish provenance. |
| sss/suites/ascii_school/school.py, School and sss_integration/ascii_research.py, score, familiar_panel and probe | Frozen validation, previously consumed practice examples and fresh panels are separate. assessment.json contains passed IDs, skill scores, ordered selection, fresh and familiar flags. Never export blind data. |
| sss/suites/ascii_school/plateau.py, read_run and stability.py, report | Reconcile transitions, coverage and always-correct counts. A directory with a training receipt is insufficient to establish a committed round. |
| sss/suites/ascii_school/results_matrix.py, collect and cycle.py, cycles | Legacy matrix and schedule reports come from separate runs and matched windows. Preserve their default invocation. |
| sss_integration/ascii_atlas.py, build, pca and main | Default destination docs/benchmarks/explorer. Inputs include geometry, dense256, rates and q4-study. PCA uses four design variables on 11 retained configurations, with 34.3% and 27.5% in the first two components. Fifteen chapters, Previous, Next, chapter menu, arrow keys and separate PDF. |

## Isolation and reference

Run legacy.py by piping it into the pinned interpreter from the checkout root, passing a fresh private directory as argument. Run it again in the candidate environment. Compare baseline.json exactly on the same deterministic CPU backend. The fixture measures four updates with a step-two save, RNG, predictions, parameter and moment hashes. The initial CPU run used Python 3.12.15 and PyTorch 2.10.0+cpu. Final weight digest was `93caed79955d15becd44385cc724e6eeb5f7b47aec347c73c46a7d3257608ae1`.

The release HTML SHA-256 is `1f568cf3b4b1d6905d0492c3215c101db7f05a9de9fd6ee68f47b5698cfb849b`. The PDF is `53421f3817cf474178fae5e5eb05639d92ce0a47708781547b8710fabdd00a1b`. The full old explorer tree is `b6b0e21d7ab482f4677f5b0b01faf4ddbe7d2aa0`. Keep it as the rollback choice. Preview builds go to a new external directory. Select the prior bundle to roll back.

The reference host uses a network-disabled mount namespace with the filesystem read-only except the new experiment root, private temporary storage and device files. The immutable input snapshot, old benchmark tree and a sentinel were mounted read-only inside that root. Attempts to open them for writing returned EROFS. A separate environment, cache, checkout and output tree keep old collectors out of the loop. Private paths and environment details stay in local evidence.

The training GPU already had active research jobs, including the cycle producer and a queued continuation. The shared volumes had about 14 and 13 GiB free. No separate accelerator, CPU, RAM, bandwidth and storage reservation was available. R4 is unsubmitted. Existing tasks retain ownership. A valid independent allocation and sealed per-seed inputs are prerequisites to any new GPU work.

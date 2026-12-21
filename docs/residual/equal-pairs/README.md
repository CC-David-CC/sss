# Does the dense model compare both lines?

At round 2112 the answer scores responded to a match in 41 of 48 groups, yet the model solved just two groups completely. Even choosing the best possible single threshold independently for each seed could solve only six. Test training with balanced pairs before spending more runs tuning thresholds.

For each of 16 one-character mismatches A,B in SSS validation, present AA, AB, BA, BB. Both strings appear equally often in either position for either label. Expected initials are y,n,n,y. Run all three sealed 30M seeds on CPU FP32. Report greedy first characters across the vocabulary. Whole answers remain a separate metric. These correlated development probes reuse the same 16 groups at each checkpoint. No blind items or training changes.

| Round | Correct initials /192 | All four /48 | Positive contrast /48 | Separable /48 | Best shared threshold groups /48 | Best shared threshold initials /192 |
|---|---:|---:|---:|---:|---:|---:|
| [1024](1024.csv) | 107 | 0 | 34 | 10 | 3 | 115 |
| [1600](1600.csv) | 105 | 1 | 39 | 11 | 4 | 115 |
| [2112](2112.csv) | 106 | 2 | 41 | 11 | 6 | 116 |

Each margin is the y logit minus the n logit. Contrast is the mean margin on matches minus the mean on mismatches. This cancels additive effects of the two strings. A positive contrast can coexist with overlapping scores. Separation requires the smaller matching margin to exceed the larger mismatching margin. Shared threshold bounds choose y above a cutoff and n otherwise. The two maxima use separate exhaustive in-sample searches per seed, with labels visible. They are diagnostic upper bounds for that decision rule only.

Reproduce with `python -B -m tools.residual.equal_pairs BANK ARCHIVE ROUND` for each linked round. The runner verifies the bank and corresponding dense report checkpoint and candidate digests. Group CSV rows by seed and call `oracle` on the four margin columns in aa, ab, ba, bb order. Repeated inference matched all original group counts and contrasts exactly.

The later [384-round trend](../dense2304/skill-trends.csv) has negative fresh slopes for all seeds but mixed frozen slopes. The probes do not establish the cause of that change. A follow-up should generate separate training quartets, match exposure and update count, and measure unseen complete groups per elapsed second alongside all other skills.

## Matched training screen

Question. Does teaching four related examples together improve transfer to new comparisons? P presents one quartet per update. S spreads each quartet across four updates by cyclically shifting the source group by column. Both arms receive identical questions every four updates, identical label order and mask lengths each step, and the same 20 lookup examples per batch. The other four examples are equality problems with one shared internal space. Ordinary SSS equality strings exclude spaces, keeping practice separate even from unseen bank examples. The diagnostic uses ordinary strings of lengths 4–11 and a single substituted character. It tests transfer across that format difference.

Fork the three [sealed parents](../dense512/sources.json) separately with inherited AdamW, rate 0.0001375, full weights and 48 updates per arm. Each arm consumes 1,152 examples including 192 equality examples, 130,208 input tokens per seed. Use the same allocation for each pair. Run P then S for 4201, reverse for 4202 and repeat P then S for 4203. Stop the first P at trial 1 and resume to test restart. Six continuations total 288 updates and 12 trial checkpoints, about 4.4 GB in tensor payload before overhead. Run only on a separately available GPU with storage reserves intact.

Primary outcome is complete new groups out of 48 at update 48, paired within seed. Also compare change from the on-device baseline per 1,000 measured trial seconds, whole answers, NLL, fresh and frozen equality and remaining 20 skills. Trial time covers training and assessment through the equality score, excluding checkpoint serialization. Keep full elapsed time separate. Advance only if P improves complete groups in all three pairs and average remaining-skill fresh accuracy does not decrease versus S. This is exploratory. Never promote from this probe.

Use `python -B -m sss_integration.ascii_head_screen --bank BANK --parents ARCHIVE --out NEW --seed 4201 --arms P --until 1 --revision SHA --reserved-until UNIX_SECONDS`, then the same command with --until 2 and --arms PS. Use the corresponding order and seed for the remaining pairs. Use one isolated CUDA device and a fresh private output directory for the study. Training completed in the isolated study below.

### CPU preflight

SSS whole-answer scoring on read-only copies with FP32 evaluation. Each parent passed manifest, checkpoint and sidecar checks. Diagnostic ID digest is `9b2044c4da5584f04354b6e3f495d7828911abf1cf3433411cd0771a28f0eab4`. These numbers are separate from the earlier first-character screen.

| Seed | Exact /192 | All four /48 | NLL |
|---|---:|---:|---:|
| 4201 | 102 | 0 | 0.32659 |
| 4202 | 104 | 1 | 0.38652 |
| 4203 | 91 | 0 | 0.23528 |
| Total | 297/576 | 1/144 | |

## GPU results at 48 updates

**Neither grouping strategy demonstrated reliable equality.** P failed the prespecified rule. Keep the main curriculum unchanged. [Per-seed measurements](trials.csv) include baseline, 24 and 48 updates. The RTX 3070 baseline differs by one answer from CPU FP32. All comparisons use the paired GPU baselines.

| Seed | Arm | Whole answers /192 | All four /48 | Other fresh /160 | Frozen /675 | Frozen lost | Trial seconds |
|---|---|---:|---:|---:|---:|---:|---:|
| 4201 | P | 108 | 0 | 115 | 497 | 29 | 11.36 |
| 4201 | S | 104 | 0 | 116 | 498 | 28 | 11.22 |
| 4202 | P | 108 | 0 | 116 | 490 | 28 | 11.24 |
| 4202 | S | 107 | 1 | 116 | 490 | 29 | 11.35 |
| 4203 | P | 96 | 0 | 85 | 348 | 96 | 11.22 |
| 4203 | S | 96 | 0 | 85 | 348 | 95 | 11.22 |
| Total | GPU parent | 298/576 | 1/144 | 353/480 | 1443/2025 | 0 | |
| Total | P | 312/576 | 0/144 | 316/480 | 1335/2025 | 153 | 33.82 |
| Total | S | 307/576 | 1/144 | 317/480 | 1336/2025 | 152 | 33.80 |

Across the three runs per arm, P gained 0.414 individual diagnostic answers per trial second and S gained 0.266. Complete groups changed by −0.030 and 0 per second respectively. Diagnostic NLL fell in all six runs. Fresh questions change between checkpoints and are matched across arms at each checkpoint. Frozen losses count previously correct items missed at the endpoint. The concentrated lookup curriculum is shared by both arms. A matched ordinary-replay control is needed to attribute the common regression.

Training used revision `513821dedd3dbe6d6ba97ed7233f22b52364419e`, PyTorch 2.7.1+cu118 and --ram-trials with private tmpfs staging. The first P trial resumed after its saved frozen predictions replayed exactly. Two service executions together took 137.629 seconds including initialization and saving. Desktop graphics shared the device and archive transfer overlapped later runs. Small timing differences are descriptive.

Reassemble the six arm directories under ROOT and run `python -B -m tools.residual.equal_report ROOT BANK`. The reporter validates all 12 state sidecars, final weights, committed histories, paired baselines and lesson exposures. Host.train records the final target in each sequence, giving 131,360 transcript tokens for 130,208 model inputs per run. The first audit incorrectly compared transcript length with input length. Correcting that accounting reconciled every trial without retraining.

Private archive manifest SHA-256 by seed, verified at source and destination before releasing RAM
- 4201 `b2ab2afcd95cf7ec85a7df8ea6036deb93e41e30ba5abf8792f6aca3a001a535`
- 4202 `1c80bfdb914b63054384a488c3315a2079db9c1f79fd8c8c9adc7d18bc80fc61`
- 4203 `16d9518e380a097c6d64113a9bb0b7fc1f29a3cdba7916ca9a6a4ef6e34f950a`

## Replay follow-up plan

Keep the 192 equality examples, their order within each arm, parents, rate, assessment and 48 updates fixed. Replace the 20 lookup slots per update with one practice item from each of the other 20 skills without replacement. Use --equal-replay on both the training command and reporter. The pairing test remains P versus S. Compare retention separately against the corresponding prior concentrated run in each seed. Require fewer lost frozen answers in all six comparisons and no decrease in aggregate complete groups to justify further replay work. Require improved fresh accuracy and new complete groups before calling this a capability gain.

The lesson count is matched across curricula. Token counts and loss weighting vary with the curriculum. Replay gives 175,518, 176,133 and 175,933 model inputs per seed respectively. A change in retention here would support the whole training recipe. Isolating the contribution of token count would require another control.

## Balanced replay results

All six paired comparisons lost fewer previously correct answers. The largest benefit was on seed 4203, where the two concentrated runs each ended at 348/675 and replay ended at 427 and 428. This passes the replay retention screen. A within-replay pairing advantage on complete groups failed the all-seed rule because seed 4203 solved zero groups in both arms.

| Curriculum and order | Frozen lost | Frozen gained | Frozen net per trial second | Fresh /504 | Complete groups /144 | Equality exact /576 | Seconds |
|---|---:|---:|---:|---:|---:|---:|---:|
| Focused P | 153 | 45 | −3.19 | 326 | 0 | 312 | 33.82 |
| Replay P | 36 | 54 | +0.35 | 362 | 4 | 307 | 51.75 |
| Focused S | 152 | 45 | −3.17 | 327 | 1 | 307 | 33.80 |
| Replay S | 34 | 54 | +0.39 | 358 | 1 | 301 | 51.90 |

Net speed divides total gains minus losses by summed trial time across three seeds. Each arm starts from the same 1,443 frozen hits. P and S share parents and questions, so combined counts describe repeated measurements. For example 305 losses fell to 70 across the six trials, a 77% reduction. Both replay arms improved fresh results against concentrated practice on average, but neither exceeded the parent count of 364 on its separate fresh panel. Individual equality answers decreased relative to focused practice. Whole-group success remains sparse. Prioritize mixed practice for retention, and compare with ordinary training at matched token or elapsed budgets before drawing a general efficiency conclusion.

[Replay trials](replay.csv) and [paired effects](paired.csv) use training revision `5afbb107f1f64fc92b8c038be4db2bfd6b77503c` and the same RTX 3070. Run `python -BS -m tools.residual.replay_comparison docs/residual/equal-pairs` to regenerate the effects. Timings exclude startup, checkpoint saving and interruptions. A graphics guard halted an uncommitted attempt. The retry reproduced its first candidate digest. After an I/O pressure stop, 4201 S resumed from its verified midpoint. All 12 checkpoints were copied and verified before releasing temporary storage.

Replay archive manifests by seed
- 4201 `c71d2dc307484af1ac6438f4365e098732d7063e857a03be75b55abc0b3f0659`
- 4202 `2867cc6b9c966cbce412a1a912fd34cc0e00c887cadc308c488d6fd24e641a7c`
- 4203 `6a262bb947bf5cda8d243b2d2114dcb0fecaaccd13f73c1f6482ce2e867e142a`

## Equal-token scheduling plan

Use --equal-replay --block-replay in the trainer and reporter. Compare against the verified other20-v1 replay trials, matching seed and P or S order. In each four-update block regroup the same 80 background examples from 20 skills every update to five skills with four items each per update. Shuffle skill assignment to steps independently per block using the seed. Keep all 16 equality items in their previous positions. Verify the identical lesson multiset every 96 presentations. Both schedules have identical input and target counts over every four updates. Per-step loss weighting and padding can change. Elapsed time is measured, not fixed.

Primary signal is the paired endpoint fresh difference across the same 168 cases after 48 updates. Require a positive difference averaged over P and S in every seed, no increase in total frozen losses and no decrease in total complete groups to advance blocking. Inspect per-seed time and frozen net per trial second. Repeated orders share parents. Report pooled totals descriptively. No promotion or blind access.

## Equal-token results

Keep mixed replay as the retention control. Blocking improved net frozen gains per second but missed all three schedule gates. Fresh differences summed over P and S were +5, −4 and +4 in seed order. Previously correct answers lost increased by 12 and complete groups decreased by two. The largest net improvement came from seed 4203, which contributed 15 of the 16 additional frozen hits.

| Schedule | Fresh /1008 | Frozen /4050 | Acquired | Lost | Net frozen per second | Complete groups /288 | Trial seconds |
|---|---:|---:|---:|---:|---:|---:|---:|
| Twenty skills per update | 720 | 2924 | 108 | 70 | +0.367 | 5 | 103.66 |
| Five skills per update | 725 | 2940 | 136 | 82 | +0.540 | 3 | 100.02 |

Totals count six runs per schedule with shared parents, including repeated questions. Time measures training and assessment, excluding checkpoint serialization. The same graphics-sharing RTX 3070 ran the two schedules at different times. The timing difference is descriptive. Stronger evidence would require paired replications with counterbalanced timing. The earlier focused versus replay comparison used different question sets for training. This experiment isolates regrouping within replay and cannot assign the earlier retention difference to any single cause.

[Blocked trials](blocked.csv) and [blocked minus mixed differences](schedule.csv) use the same questions within seed. Run the replay comparison command with --blocked. Training and reporting used revision `4c385623f71158cb6e2ce0e0ecdc29d068406a45`. The first baseline attempt stopped on disk pressure before training. A separate run used a read-only system disk, private RAM output and temporary memory. All 12 saved states were archived and verified before releasing temporary storage.

Blocked archive manifests by seed
- 4201 `961e2750e1c1826fba424d12711955e54213e0eab0ca80357ed8bed6979ccf60`
- 4202 `7e78b6cbf11d4bec9bbb8c91a474d8f1985d2b3883919879460e68dbdc5a7b39`
- 4203 `e65707b051a07ea5c5b801010a0d48d7fa64ae2a7b67692e8796b02ba5fc7c5a`

## Sensitivity to the starting model

The 47% relative difference measures net changes on repeated frozen questions per trial second. It should not be used as a general estimate of transfer speed. Excluding 4203 reduces the difference to about 10%, one additional net frozen answer and one additional fresh answer. This schedule also loses eleven extra frozen answers without 4203. Retain mixed practice for the next screen.

| Seed omitted | Mixed net /s | Blocked net /s | Extra losses | Extra fresh hits |
|---|---:|---:|---:|---:|
| None | 0.367 | 0.540 | 12 | 5 |
| 4201 | 0.580 | 0.750 | 9 | 0 |
| 4202 | 0.275 | 0.601 | 4 | 9 |
| 4203 | 0.246 | 0.269 | 11 | 1 |

[Full precision and denominators](sensitivity.csv) via `python -BS -m tools.residual.schedule_sensitivity docs/residual/equal-pairs`. Omit both P and S for a seed together, then divide pooled net changes by pooled seconds. These overlapping subsets are sensitivity checks only.

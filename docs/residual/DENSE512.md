# ASCII School through round 512

[Accuracy and loss curves](dense512/curves.svg) · [Rounds](dense512/rounds.csv) · [Skills](dense512/skills.csv) · [Plateau checks](dense512/decisions.json) · [Checkpoint provenance](dense512/sources.json) · [Offline explorer](README.md)

**The 30.48M dense model was still learning at 512 rounds.** Every seed improved on fresh questions between rounds 257–384 and 385–512. Over the final 32 rounds, the models answered about 120 of 168 fresh questions correctly. The hardest gap was table lookup. They answered 85.68% of familiar lookups but only 7.16% of fresh ones.

![Frozen and fresh performance, training loss, speed and forgetting](dense512/curves.svg)

## Is progress flattening out?

| Seed | Final frozen / 675 | Final fresh / 168 | Frozen gain, points | Fresh gain, points | Tokens, millions | Update minutes |
|---|---:|---:|---:|---:|---:|---:|
| 4201 | 521 | 128 | +7.27 | +7.33 | 179.33 | 34.22 |
| 4202 | 508 | 133 | +7.39 | +7.44 | 174.32 | 32.81 |
| 4203 | 417 | 101 | +3.22 | +3.82 | 181.21 | 32.63 |

Final scores are single observations. Gains compare the two 128-round windows above in percentage points. The [prespecified rule](../ASCII-CEILING.md) gave mean improvements of 5.96 points frozen and 6.20 fresh. The one-sided upper bounds were 39.45 and 35.25 points. These are wide with three seeds, variable outcomes and the repeated-look correction. Both would have to fall below one point at two consecutive checks to trigger a plateau investigation. No such trigger occurred.

## What changed in the last 32 rounds?

| Average across three seeds | Rounds 225–256 | Rounds 481–512 |
|---|---:|---:|
| Frozen answers / 675 | 397.21 | 476.77 |
| Fresh answers / 168 | 101.46 | 120.30 |
| Frozen answers retained per round | 339.41 | 437.16 |
| Frozen answers lost per round | 57.53 | 39.27 |
| Frozen answers gained per round | 57.80 | 39.61 |
| Training loss | 0.0366 | 0.0164 |
| Validation loss | 0.1593 | 0.1481 |
| Training tokens per second | 173,554 | 60,926 |
| Uncached greedy tokens per second | 486 | 418 |

Timing reflects changing concurrent work on one Blackwell GPU. No controlled throughput comparison is possible. Maximum recorded peak allocation was 1.04 GiB for the training process. That excludes memory owned by other jobs. Update minutes exclude scoring, checkpoints and queueing.

The final window hides a seed effect. The first two averaged 509.75 and 504.22 frozen answers. Seed 4203 averaged 416.34. Variable tracking and revision accounted for about 30 of its 91 missing answers relative to the other two. The three training losses were close at 0.0151, 0.0157 and 0.0184. Their validation losses were 0.0539, 0.0841 and 0.3063. Initialization and practice selection both vary across seeds, so this comparison cannot isolate their effects.

| Skill | Familiar at 256 | Fresh at 256 | Familiar at 512 | Fresh at 512 |
|---|---:|---:|---:|---:|
| Story | 24.74% | 24.22% | 90.36% | 76.69% |
| Arithmetic | 7.16% | 5.34% | 78.52% | 54.04% |
| Revision | 69.01% | 49.61% | 96.35% | 77.47% |
| Counting | 44.40% | 21.09% | 79.30% | 27.47% |
| Lookup | 50.78% | 4.56% | 85.68% | 7.16% |
| Needle retrieval | 25.00% | 10.68% | 73.57% | 21.22% |
| Path checking | 20.31% | 21.48% | 29.04% | 22.27% |
| Paired tool calls | 98.44% | 97.14% | 98.57% | 98.96% |

Each cell pools 768 observations, including repeated questions. Familiar means the same previously practiced items. Fresh uses examples outside the lesson bank. Story and arithmetic show transfer within the task generator. Lookup performance is consistent with substantial memorization. A familiar–fresh gap alone cannot establish the mechanism. The tool exercises score synthetic transcripts without dispatching applications.

## What to test next

Keep a matched longer control. The next scheduled statistical look is at 1,024 rounds. Separately vary only the requested key in a fixed table with unique answer initials. Test whether the correct value gains probability and whether the whole answer changes correctly. Hold task order fixed across initializations in another control to isolate the third seed’s slower progress. Compare the dense and MoE designs only after matching their exposure, evaluation panels and update policy.

## What was held fixed

These are the same three 30,482,944-parameter models that began the adaptive study from random weights. Each used full-weight updates, 2,048 practice examples per round, 64 AdamW steps of 32 examples and the original schedule. Every model had 32,768 optimizer updates by round 512. Each one received 1,048,576 example presentations, including repeated practice. The fixed panel contains 675 questions across 21 skills. The fresh panel contains 168 questions per round, generated separately from the bank. Fresh examples can recur over time. No blind tasks were used. None of the research checkpoints qualified for promotion.

Use the [original training instructions and decision rule](../ASCII-CEILING.md). Continue the same adaptive run through 320, 384, 448 and 512. Never point a new experiment at a running directory. Matching raw data and the original private bank are required to reconstruct these exact trajectories. The experiment explorer rebuilds from public aggregates alone.

## Verification

The archives contain one explicitly selected final checkpoint, its sidecar, the committed metadata digest, baseline and both receipts for every round. Hash all 1,028 source files before and after transfer. Independently verify the copy, recompute the model identity, check optimizer steps and reconcile frozen transitions, ordered lesson IDs, fresh-panel digests and per-skill totals. Seal each directory after verification. The checker reads the fixed file name slot0.pt and checks the commit points to that slot. It refuses paths outside the archive, unexpected file names, writable files and unmatched sources.

For the export, use a private directory containing `dense-SEED-512-v1` for each seed. Supply the SHA-256 digests of their verified `source.sha256` files in seed order. Choose a fresh destination. The report compares all 768 original round rows and 16,128 skill rows through 256, as well as the four prior decisions, before releasing the longer series.

```sh
python -m tools.residual.dense_history "$ARCHIVE_ROOT" "$REPORT" \
  "$MANIFEST_4201" "$MANIFEST_4202" "$MANIFEST_4203"
```

In **Fast screens → Dense learning**, a point summarizes 32 successive rounds. Click it to inspect the 21 skills. The plateau test has a different window. At round 512 it compares rounds 257–384 with 385–512 within each seed. The last checkpoint is a single observation and can be affected by the lesson mix.

### Next observation at round 1,024

Start each continuation in its own independent writable copy of its verified round-512 archive. Keep the published parents sealed and preserve their manifest separately. Use the same private bank, seed and adaptive command above with observation boundaries every 64 rounds through 1,024. The three seeds together require another 1,536 rounds, 98,304 updates and 3,145,728 presentations. Training and hardware timing remain pending.

At the next look, compare rounds 513–768 with 769–1,024 within each seed. Keep the original uncertainty and consecutive-look rule. Preserve all five earlier decisions. For each completed seed, seal a new independent archive named `dense-SEED-1024-v1` with its own manifest covering 2,052 input files. Supply the independently recorded manifest hashes in seed order.

```sh
python3 -m tools.residual.dense_history "$ARCHIVES" "$NEW_REPORT" \
  "$PIN_4201" "$PIN_4202" "$PIN_4203" --end 1024
```

The verifier checks every optimizer counter at 65,536, the final model identity and the complete published history through 512. Omitting the flag retains the original 512-round verification.

## Continuing between scheduled checks

Use `python -B -m tools.residual.dense_history ARCHIVES NEW_REPORT PIN4201 PIN4202 PIN4203 --end 576 --interim` for a sealed three-seed progress report. The input pins are SHA-256 digests of the complete source manifests verified on the training host before transfer. Supported interim endpoints run from 576 through 960 every 64 rounds. All 512 earlier rows per seed, all skill scores and all five prior decisions must reproduce. No interim endpoint adds a plateau decision. At 1024 omit the interim flag. The ordinary scheduled check remains mandatory there.

## Continued assessment

Keep the scheduled looks at 1024 and 2048. At 1024 compare rounds 513–768 against 769–1024. At 2048 compare 1025–1536 against 1537–2048. The decision requires the one-sided upper bounds on both frozen and fresh gains to fall below one percentage point at two consecutive scheduled checks. The 512 result failed this condition, so 1024 alone cannot trigger it. With three seeds the bounds depend strongly on distributional assumptions and between-seed variation. The trigger calls for further investigation and does not establish a theoretical limit.

Reports between scheduled checks use the latest published doubling as the immutable prefix. A new scheduled check uses the previous doubling. The collector rejects a skipped or changed prefix and any extra interim decision. The reporting range is separate from training allocation.

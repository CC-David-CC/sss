# Useful learning per second

[Collector](../../tools/residual/learning_speed.py) · [Previous window](transfer-272/README.md)

For a 16-round continuation, subtract the preceding 16-round mean fresh score from the current mean and divide by the change in the runner's cumulative seconds between endpoints. Units are additional exact answers per panel of 168 per recorded second. Panels rotate. This is an observed slope, sensitive to prior damage, panel variation and timing. Keep absolute fresh score and frozen endpoint change beside it. Lost and gained count transitions and can include the same item many times. No cross-device ranking.

Run `python -BS -m tools.residual.learning_speed 288 transfer-272 transfer-288 new.csv` from a checkout with both receipt directories supplied as paths. The collector checks matched inputs across arms, source configuration, round continuity, tokens, counts and timing. Missing stages remain pending.

## Interim seed 4201, rounds 273–288

| Path | Prior fresh | Fresh | Seconds | Gain per second | Frozen net /675 | Lost | Gained |
|---|---:|---:|---:|---:|---:|---:|---:|
| Stay Q1 | 92.50 | 93.56 | 183.00 | +0.0058 | −7 | 381 | 374 |
| Direct to Q4 at 257 | 61.19 | 83.81 | 189.07 | +0.1197 | +46 | 1148 | 1194 |
| Q2 at 257 then Q3 at 273 | 93.13 | 57.38 | 190.98 | −0.1872 | −85 | 1429 | 1344 |

The fastest recovery still trails staying at Q1. All three arms began at the same Q1 parent. Compare the common starting point and total time through round 304 before choosing a path. Two seeds remain pending in this snapshot.

## Does the recovery pay for the switch?

[All nine measurements through 272](transfer-272/from-parent.csv) · [Cumulative collector](../../tools/residual/from_parent.py)

Subtract the fresh average over 241–256 from the latest 16-round average and divide by all recorded continuation seconds since 256. This includes poor early rounds in the time budget. It excludes downtime and external archiving. The secondary replay column uses a single fresh panel evaluated with the restored parent on the continuation machine. The two baselines have different sampling noise and may differ across hardware.

| Through 272, fresh answers gained per minute | 4201 | 4202 | 4203 |
|---|---:|---:|---:|
| Stay Q1 | +2.68 | +1.22 | +1.46 |
| Direct Q4 | −7.47 | −6.64 | −6.09 |
| Refit Q2 | +2.83 | +1.15 | +1.24 |

Both baselines agree on the sign in all nine cells. The small Q1 versus Q2 differences change direction across seeds. Frozen counts compare with the restored model because its initial scores were 333, 295 and 332, versus 336, 295 and 331 historically. The worst round after switching directly to Q4 fell 218, 141 and 218 answers below replay respectively.

For 4201 through 288, staying at Q1 gained 1.51 fresh answers per minute since 256. Direct Q4 recovered to −0.10 per minute over the whole interval, despite gaining 7.18 per minute in its second half. Using the single replay panel instead gives +2.73 and +1.09 respectively. The Q3 path lost 4.32 per minute against the historical window. This seed alone cannot settle the choice.

Run `python -BS -m tools.residual.from_parent new.csv docs/residual/transfer-272` and append subsequent stage directories in order for longer horizons. Parent clocks are cumulative seconds from round 256 after verifying each archive with root_proof. Missing stage numbers prevent a rate calculation.

## A repeatable failure on sorting four words

[Matched skill records for rounds 257–272](transfer-272/skills-paired.csv) · [Collector](../../tools/residual/stage_skills.py) · [Exercise generator](../../sss/suites/ascii_school/exercises.py)

The alphabet task requires returning four nouns in sorted order with spaces. Each seed has 128 fresh attempts over 16 panels. The table counts paired outcomes for the same question in each panel.

| Seed | Q1 alone correct | Direct Q4 alone correct | Both correct | Both wrong | Refit Q2 correct |
|---|---:|---:|---:|---:|---:|
| 4201 | 86 | 0 | 31 | 11 | 118 |
| 4202 | 87 | 1 | 33 | 7 | 120 |
| 4203 | 89 | 1 | 29 | 9 | 119 |

This is a diagnostic selected after viewing the outcomes. The totals count repeated exposures across seeds. They do not establish independent statistical trials. The paired counts locate the failure but cannot tell us whether the model chose a wrong word, sorted incorrectly or missed the formatting. A targeted replay should separate these before changing the curriculum.

Run `python -B -m tools.residual.stage_skills ARCHIVES RECEIPT_DIRECTORY new.csv 272` against the sealed stage archives. The export validates archive hashes, panel IDs, per-item skill labels, support and hit totals. Each contrast uses Q1 as the reference. Only present pairs are exported. The columns stay_only, arm_only, both and neither partition eight fresh questions per row. Frozen counts have a separate denominator. No prompts, answers or identifiers are exported.

### Where does sorting first go wrong?

The [CPU replay](../../tools/residual/alphabet_error.py) reconstructs the checkpoint, checks the decoded weight identity and replays the endpoint's eight fresh sorting prompts using the correct preceding bytes. It locates the first wrong predicted byte. An incorrect initial can reflect a word choice or spelling error. This test cannot establish the internal cause.

| Round 272 | Seed | Exact | First letter of words 1 / 2 / 3 / 4 | Inside word | Space or protocol |
|---|---|---:|---|---:|---:|
| Q1 | 4201 | 8 | 0 / 0 / 0 / 0 | 0 | 0 |
| Q1 | 4202 | 8 | 0 / 0 / 0 / 0 | 0 | 0 |
| Q1 | 4203 | 7 | 0 / 0 / 1 / 0 | 0 | 0 |
| Direct Q4 | 4201 | 0 | 1 / 4 / 2 / 0 | 1 | 0 |
| Direct Q4 | 4202 | 2 | 0 / 1 / 1 / 1 | 3 | 0 |
| Direct Q4 | 4203 | 5 | 1 / 1 / 0 / 1 | 0 | 0 |

Thirteen of 17 direct Q4 failures began on word initials. These are eight shared prompts across seeds. CPU FP32 is a diagnostic replay. Keep the GPU results authoritative. Run `python -B -m tools.residual.alphabet_error BANK ARCHIVES docs/residual/transfer-272/stage-*-stay-272.json docs/residual/transfer-272/stage-*-jump-272.json` with the verified stage receipts.

## What does a minute on the machine buy?

[Wall times and training times](transfer-272/wall.csv) · [Log reconciliation](../../tools/residual/wall_speed.py)

The runner's cumulative seconds measure training. To include evaluation, startup, checkpointing and shutdown, sum each path's START to DONE intervals from the launcher. The measurements have whole-second timestamps. They exclude gaps between jobs, off-host analysis and subsequent archiving. The difference includes multiple operations and is not an estimate of any one operation.

| Through 272 | Seconds for seeds 4201 / 4202 / 4203 | Fresh gain per wall minute in seed order |
|---|---|---|
| Stay Q1 | 226 / 229 / 232 | +2.14 / +0.98 / +1.16 |
| Direct Q4 | 233 / 233 / 233 | −5.99 / −5.36 / −4.89 |
| Refit Q2 | 229 / 235 / 233 | +2.28 / +0.93 / +1.00 |

Run `python -BS -m tools.residual.wall_speed new.csv LOG_DIRECTORY docs/residual/transfer-272` with private launch logs, appending later stage directories in order. Each included round must match the verified trajectory on its number, cumulative tokens and seconds, fresh and frozen counts, transitions and losses. Interrupted intervals are excluded. The public CSV contains aggregates only.

## Interrupted final stage

Use `python -BS -m tools.residual.wall_speed --resume-last new.csv LOG_DIRECTORY STAGE272 STAGE288 STAGE304` for the split final run. The stage-304 invocation for seed 4203 direct Q4 ended after committing 296 when the resource guard fired. Invocation 9 resumed at 297. Reconcile metrics against the full verified trajectory, rejecting duplicate or missing rounds. Leave elapsed seconds and derived rates empty for this arm because invocation 8 lacks its completion timestamp. Report its outcome separately and restrict wall-rate contrasts involving that arm to the other two seeds.

# From ASCII School to larger SSS systems

[Frozen Level 0, separate research branches and replay checks](ASCII-LEVELS.md)

**At 99% success per step, about one in ten ten-step tasks fails** if every step is required, steps succeed independently and there are no retries. For a WordCraft workflow, opening the correct file, editing it, saving and checking the result all matter. Measure whether the user gets the intended document at the end.

![Projected practice volume for 21 to 1,000 skills and whole-workflow success for 95%, 99% and 99.9% reliable steps](benchmarks/scaling.svg)

| Success per step | 5 steps | 10 steps | 20 steps | 50 steps |
| ---: | ---: | ---: | ---: | ---: |
| 95% | 77.4% | 59.9% | 35.8% | 7.7% |
| 99% | 95.1% | 90.4% | 81.8% | 60.5% |
| 99.9% | 99.5% | 99.0% | 98.0% | 95.1% |

Compute each row as `per_step_success ** required_steps`. Estimate practice volume as `ceil(skills * 2048 / 21)`. Both are projections. The study has measured 21 skills so far. Regenerate the [figure](benchmarks/scaling.svg) from the repository root with `python3 -m sss.suites.ascii_school.scaling_chart`.

This is a living interpretation of [the learning study](ASCII-CEILING.md). Each entry separates measured behavior, implications for a larger system and a test that could change the recommendation. No parameter count or token budget guarantees mastery.

## Round 64 and the first round 128 continuation

**Protect lesson coverage.** Balanced practice beat the original policy in all three dense seeds even with slightly fewer transcript tokens. A replay allocation of half a round could go to a single qualifying skill. With 100 skills that would let one skill consume about 50 times its equal share. Test a guaranteed minimum per family plus capped extra practice for weak and recently lost skills. Compare at fixed tokens and fixed elapsed time with both original arms. Large differences in prompt length may reverse a ranking by example count.

**Separate success on familiar tasks from transfer.** At round 128 the first original seed scored 369/675, 101/168 familiar and 102/168 fresh. The two 168-item samples have different difficulties. Similar scores provide no proof of generalization. All three balanced round-64 checkpoints scored zero on unseen WordCraft calls, even as performance on weather and paired tools improved. For a new app, separately test selection of the function, typed arguments, the intended window, exact action, and verified final state. Hold out entire templates and document arrangements. Report every step and whole-task success. A correct call on the wrong document fails.

**Use interventions to locate failures.** Changing only the requested table key usually left the first prediction unchanged. For WordCraft, hold the two documents and command fixed, switch only the requested document, and require both actions to target the right window. Then switch the active window while keeping the requested document fixed. The correct action should stay unchanged. Include interruption, undo and reopen in native reference tests. Count a pair as one experimental unit. Do not reward a model for guessing the active window.

## Planning arithmetic

Run `python3 -m sss.suites.ascii_school.scaling 21 100 500 1000`. The examples below assume equal shares. The frozen column uses 32 per skill for comparison. ASCII School has three extra needle cases.

| Skills | Examples per skill in 2,048 | Examples matching today's average exposure | Frozen at 32 | Fresh at 8 per round |
| ---: | ---: | ---: | ---: | ---: |
| 21 | 97–98 | 2,048 | 672 | 168 |
| 100 | 20–21 | 9,753 | 3,200 | 800 |
| 500 | 4–5 | 48,762 | 16,000 | 4,000 |
| 1,000 | 2–3 | 97,524 | 32,000 | 8,000 |

A 100-skill experiment needs about 4.76 times the examples to match average exposure. Compute depends on sequence lengths, routing, reuse and transfer. Measure tokens to first mastery, retention after other subjects and time to recover after regression. Compare 21 skills with 100 using a shared fixed subset, an independent expansion panel and fresh tests. Keep the blind suite sealed. Increase developmental difficulty only after a complete level, and preserve historical tests when moving up.

## Reliability of advanced workflows

Even 32 successes out of 32 give a one-sided 95% exact lower confidence bound of only about 91.1% for independent identically distributed trials of a fixed system. To support at least 99% success for each of 100 skills at 95% simultaneous confidence with zero failures, a conservative design needs 757 independent trials per skill. The calculation bounds the probability of any false claim by 100 times 0.99 raised to the trial count. This is a planning example for a single prespecified final assessment. Reusing the same prompts across seeds or rounds does not create independent trials. Adaptive selection requires fresh confirmation. Use independent scenario families when questions share a template.

For ten independent steps each succeeding 99% of the time, the complete task succeeds about 90.4% of the time. Without assuming independence, a union bound gives at least 90% if each step's failure probability in the workflow is at most 1%. For a 99% workflow target, budgeting at most 0.1% failure per step is sufficient. Standalone exercise rates may differ substantially from in-workflow rates. Directly measure complete workflows and failures after earlier mistakes.

[See the separate 125M–160B hardware study](MODEL-SIZE.md) for measured decode rates and the role of active parameters.

## How SSS handles more than one tree

SSS schema 1 caps each tree at 128 nodes and 2,048 frozen cases across validation and blind splits combined. The training controller also caps individual rounds at 4,096 examples. The larger example counts above describe total exposure across multiple batches of lessons. For instance, spreading 9,753 examples over three rounds of 3,251 preserves the average exposure of one 21-skill round at 2,048 examples. Different ordering can still change learning.

Use `sss.skill_panels.partition(leaves, model_contract_id)` with flat SSS leaf documents. It sorts by ID and places whole skills into frozen trees. Each tree retains the existing checks. With 32 validation and 32 blind cases per skill, 100 leaves fit into four trees of 32, 32, 32 and four skills. This capacity test uses synthetic fixture records. No new subject scores follow from it.

Call `panels.validation(records, protected)` with one boolean result per validation identity and all previously protected IDs. The result requires each tree to meet its validation requirements. A failure in one skill cannot be offset by another skill. Overlapping identities, missing results, duplicate results, unknown protected cases and changes to panel membership fail closed. This research summary confers no promotion authority and does not evaluate blind questions.

[See the first 79-subject extension results](ASCII-SUBJECTS.md), including the answer-frequency control.

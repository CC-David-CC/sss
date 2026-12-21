# Speed-first triage for the research categories

[Complete test register](RESEARCH.md) · [Executable grouping and evidence checks](../../sss/suites/ascii_school/triage.py) · [CPU direction screens](fixture-v1/directions.json) · [Depth diagnostics](RECURRENCE.md) · [Three-seed training on Tesla P4](P4.md)

**Ask the least expensive question that could change our next decision.** The 115 specified categories share 28 initial experiment groups. A group can share data or computation. Its members still need their own acceptance checks. No screen qualifies a model, establishes equivalence or demonstrates a plateau.

| Order | Categories | Count | First work |
| --- | --- | ---: | --- |
| Replay | 1, 2, 4, 5, 6, 8, 9, 10, 11, 16, 35 | 11 | Reconcile published counts, coverage and contrasts without training. |
| CPU | 3, 12–14, 37, 39–41, 43, 44, 46, 47, 56, 61, 65, 71–73, 83, 84 | 20 | Use shared numerical checks for gradients, updates, locks and depth. |
| Probe | 7, 15, 20, 22–26, 30, 48, 49, 51, 52, 64, 68, 69, 77, 80, 85, 89, 103, 107, 114 | 23 | Build small oracle, replay or sensitivity checks. Require verified matches and controls. |
| Paired | 28, 29, 32, 34, 38, 42, 45, 53, 54, 58, 63, 67, 74–76, 82, 87, 88, 90, 91, 92–98, 100 | 28 | Use short paired runs or one-block comparisons after validating the probes. |
| Build | 17–19, 21, 27, 31, 33, 36, 50, 55, 57, 59, 60, 62, 66, 70, 78, 79, 81, 86, 99, 101, 102, 104–106, 108–113, 115 | 33 | Implement one missing mechanism per group and check it before scaling. |

## What 20% through 80% mean here

These are scope labels for successive checks. They do not estimate percent accuracy, elapsed time, or the probability of success.

| Target scope | Required evidence before going farther |
| --- | --- |
| 20% | One inexpensive diagnostic with a reference and an integrity check. Mark absent inputs as blocked. Retain valid negative findings. |
| 40% | A short matched control and treatment. Check identical tasks, order, masks, starting state and evaluation window within each seed. |
| 60% | A second seed, negative control, split restart and resource measurements. Recheck apparent wins and surprising losses. |
| 80% | At least three paired seeds, matched timing conditions, distribution of benefits and failures, and a follow-up decision. |
| Full study | Separate preregistered protocol, longer recovery, plateau analysis, scaling and blind assessment when eligible. |

Prioritize low cost and reuse. Extend informative, conflicting or unstable results. A failed integrity check needs repair. A slow start, rising validation loss or one losing seed cannot by itself rule out delayed learning. Include preselected longer recovery controls to check for false early negatives. Never use frozen or blind answers to construct training examples. A screen can generate hypotheses for independent runs. Keep the six-arm residual R4 contract unchanged.

## Time budget

Three historical direct-Q4 continuations match the 48 candidate digests at rounds 257–272. The recorded continuous stretches were 44 seconds across 13 intervals for 4201 and 51 and 52 seconds across 15 intervals each for 4202 and 4203. The split between the first two rounds and the restart for 4201 was excluded. Combined cadence was 147 / 43 = 3.42 seconds between training-completion events on the shared Blackwell. Intervals include intervening evaluation and checkpoint work. They exclude process setup, queueing and finalization.

For the original 86 categories, two arms, one seed and three rounds for each of 86 independent categories would be 516 arm-rounds or 29.4 minutes at this cadence. Two arms by three seeds by sixteen rounds would be 8,256 arm-rounds or 7.84 hours. These are hypothetical direct-Q4 workloads. Several categories require no training, some share computations and others need substantial new code or far more work per step. Estimate each from its own end-to-end pilot before scheduling. R730 P4 elapsed time is a separate cohort. No unmeasured hardware conversion is assumed.

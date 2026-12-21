# Does another pass help?

[Training scores and the full matrix for rounds 128–512](signed-long/README.md)

[Aggregate replay](fixture-v1/signed-scores.json) · [Original experiment](LEARNED-LOOPS.md) · [Scoring functions](../../sss/signed.py) · [Offline explorer](README.md)

**The 30.48M models learned where to spend extra passes within the range they practiced.** All six recurrent runs beat randomly distributing the same number of passes. A forced fourth pass spoiled more answers than it fixed in five of those six runs. On longer tasks the models almost never chose to go past three passes, even when allowed five. These are different findings about judgment, answer quality and generalization.

The original cross-entropy training, eligibility rules and accuracy records remain unchanged. CC-David-CC proposed negative scoring, separating the value of extra computation from the final answer, and testing both loop scopes. The within-table reassignment below is an additional retrospective comparison. We used no blind data for this study.

![Each of six replayed models has gains and losses at successive pass depths](extra-pass.svg)

## Same work, different choices

Each row uses the rotating panel at round 24. Six keys on each of 36 held-out diagrams give 216 questions. Every question needs one, two or three lookups. The models share the same number of unique weights. One design repeats all eight blocks. The other repeats the middle four and uses the two entry and two exit blocks once.

For each diagram, keep the exact six pass counts chosen by a model. Assign them to that diagram's six questions in every possible order. If two of the six counts are three, each question receives three passes with probability 2/6. Weighting that question's observed fixed-depth outcomes by these probabilities gives the exact average over all assignments. Fractional expected answers are intentional. This comparison holds traversal counts fixed within each model and diagram.

| Seed | Repeated blocks | Passes used | Right | Right if reassigned, expected | Gain in percentage points | 95% interval | Right with three passes | Correct path and answer |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 4201 | All eight | 426 | 141 | 106.83 | +15.8 | 13.3 to 18.6 | 145 | 86 |
| 4201 | Middle four | 434 | 170 | 130.00 | +18.5 | 16.0 to 21.3 | 173 | 137 |
| 4202 | All eight | 436 | 123 | 83.33 | +18.4 | 16.2 to 20.4 | 123 | 71 |
| 4202 | Middle four | 432 | 141 | 104.67 | +16.8 | 14.5 to 18.8 | 143 | 99 |
| 4203 | All eight | 440 | 139 | 107.00 | +14.8 | 12.4 to 17.1 | 141 | 78 |
| 4203 | Middle four | 421 | 114 | 91.33 | +10.5 | 7.4 to 13.3 | 115 | 74 |

Repeating the middle four beat repeating all eight by 29 and 18 answers in the first two seeds, then trailed by 25 in the third. The single-pass controls answered 108, 108 and 109 correctly. Their training omitted intermediate supervision. The most informative comparison uses the same trained weights at different depths.

The learned exit got 828 right against 840 when forcing three passes on the same 1,296 model-question pairs. Reassigning its pass counts gave 623.17 expected hits. Count eight block executions per full pass and four per inner pass plus four outer blocks per query. Learned exits used 18,156 block executions against 25,920 for three passes, about 30% fewer at a loss of 0.93 percentage points. This count excludes the stop readout, batching effects and kernel overhead. It cannot establish wall-clock speedup.

The intervals use 2,000 deterministic percentile bootstrap draws of 36 whole diagrams with replacement, keeping all six queries and both compared policies together. They describe diagram variation for one checkpoint and panel. The seeds, arm comparisons and repeated panels share diagrams. The pooled counts below are descriptive. These exploratory intervals do not adjust for multiple comparisons or estimate uncertainty over training seeds.

## What changes with each pass?

Force every question through each depth, including questions that the adaptive model would have stopped earlier. Compare exact answers for the same item before and after each additional pass. One recovery earns +1, one corruption earns −1 and unchanged correctness earns zero. A flip in this measure counts once. The difference between two raw right-minus-wrong scores counts the same flip twice.

| Extra pass | Recovered | Corrupted | Net | Fixed panel net |
| --- | ---: | ---: | ---: | ---: |
| 1 to 2 | 280 | 27 | +253 | +232 |
| 2 to 3 | 242 | 34 | +208 | +182 |
| 3 to 4 | 53 | 75 | −22 | −2 |
| 4 to 5 | 38 | 36 | +2 | −7 |

The rotating and fixed panels each have 1,296 model-question pairs. On the rotating panel, when the model requested pass two, that pass fixed 263 answers and damaged five in 865 cases. Where the model chose to stop at one, forcing pass two fixed 17 and damaged 22 in 431 cases. The corresponding net changes on the fixed panel were +228 and +4. The decision groups have different task mixes. These comparisons show useful selection with room for improvement.

**Longer tasks exposed a limit of the learned rule.** On each run, 216 separate four- or five-hop queries tested different chain layouts with a five-pass budget. Only the 4201 middle-four run continued beyond three, on three queries. No run got a complete correct path and answer on those longer queries. The terminal alternatives are unbalanced there, so the two-choice signed interpretation is withheld. A next experiment could vary chain lengths during training while preserving both diagnostic layouts and a new sealed transfer family.

## A timely wrong answer

At round 12, seed 4201's middle-four model gave 138 correct answers and 78 errors. It stopped at the correct depth 161 times. Of those, 102 had the correct answer and 59 did not. The other 55 contained 36 correct and 19 wrong answers. There were no forced stops in that replay.

| First visible error among the 59 | Cases |
| --- | ---: |
| Intermediate address | 29 |
| Final symbol in the path | 24 |
| Returned letter despite a correct path | 6 |
| Delimiter after the correct letter | 0 |

The intermediate symbols come from the model's trained progress readout. These are observable disagreements. They do not identify a hidden key-selection mechanism or prove which internal representation caused an error. At round 24 the 4202 middle-four model stopped on time for all 216 questions and still missed 75.

## Why keep probability and stability?

At round four in seed 4201 the single-pass, all-eight and middle-four models each got exactly 108 right and 108 wrong. All scored zero. Their mean information gains were **−0.069, −2.736 and −1.185 bits per answer** respectively. All three repeatedly predicted one letter per diagram. Confident mistakes reduce the information score even when the number right stays the same.

At round 12 the all-eight model scored 106 right and 110 wrong, giving −4 or −1.85 per hundred. Its 95% table interval for accuracy was 45.8% to 51.9%. This includes 50%. In the same round the middle-four model scored +60 or +27.78 per hundred. On its separate fixed panel it acquired 45, forgot 55, retained 80 and missed 36 again, for a learning change of −10. Fixed item IDs make this comparison possible. Different rotating questions cannot support it.

## Measurement contract

- **Answer quality.** The versioned core `sss-signed-v1` accepts correct, wrong, explicit abstention and infrastructure failure counts. It reports failures separately. A valid abstention contributes zero points and stays in the denominator. Missing or inconsistent archives abort the report. There is no abstention option in this particular model. The full answer requires both the letter and end marker. A forced exit still receives an answer score.
- **Zero points.** With N valid cases, normalized signed points are 100 × (right − wrong) / N. When every question is answered this equals 200 × accuracy − 100. A fair choice of the two visible terminals is the reference for the balanced exercise. The open vocabulary contains many other tokens. Other tasks need an explicit reference. Adjusted skill is 100 × (accuracy − baseline) / (1 − baseline), undefined for a perfect baseline and potentially below −100. No implicit half-right baseline is applied across S³.
- **Other baselines.** The aggregate records the most common letter in the panel as a descriptive upper bound for one constant answer, the response to key A reused on every key of its table, the same key on the next lexicographically ordered table, one traversal, the trained maximum, matched random depth and prior fixed accuracy where available. Rotating tables changes possible answers too. This control alone cannot establish routing dependence.
- **Judgment.** Early, timely, late and forced exits are disjoint. A forced end cannot earn a timely stop. The trace counts exact address matches and continuation or stop decisions through the shared part of the expected and observed paths. Missing and extra steps are separate. Requiring both path and answer prevents credit for a lucky terminal guess.
- **Confidence.** Sum the log probabilities of the true letter and its conditional delimiter. Compare the resulting joint probability to 0.5 in log base two. The explorer reports natural-log loss per complete answer and ten-bin expected calibration error for the first predicted character. The earlier trainer reported loss per token, half the two-token answer loss.
- **Preferences.** The unweighted answer totals remain authoritative. The symmetric utility uses ±3, ±2 and ±1 by hop count and divides by total weight. The asymmetric variant pays +1 per correct answer, charges 3, 2 or 1 per error and reports mean points per case. A random guess need not score zero there.
- **Stability.** Acquisition minus forgetting measures change in matched correctness. Retention divides retained answers by previously correct answers and stays undefined if there were none. All four transition counts are preserved for the fixed panel. No combined reward or loss change was introduced.

## Reproduction

[Training and original archive protocol](LEARNED-LOOPS.md) · [Observation adapter](../../sss_integration/ascii_pointer_observe.py) · [Scoring](../../sss/suites/ascii_school/pointer_value.py) · [Report builder](../../tools/residual/signed_receipt.py)

The training source was `f5b159de32f4aefc1580627081a10abdd6f416ca`. Each run trained from scratch on 1,548,288 tokens. The round-24 models have three independent initializations and identical lesson, label, token and panel histories. We could replay round 4 and round 12 only for seed 4201. Original records for the other seeds retain per-round metrics. The explorer marks missing weight snapshots unavailable.

Use **Fast screens → Signed scores** in the [offline explorer](README.md). Select a seed, round and panel. Choose a point for the checkpoint, configuration, confidence bins and exact paired counts. The Learned loops view contains all original rounds and the longer-path challenge. The aggregate file includes the two additional seed histories. The [first seed](fixture-v1/learned-loops.json) retains its original digest.

The public checks require only Python and this repository.

```sh
python3 -m unittest sss_tests.test_signed sss_tests.test_pointer_value sss_tests.test_signed_receipt
python3 -m tools.residual.value_chart docs/residual/fixture-v1/signed-scores.json new-chart.svg
```

For an authorized private replay use the original sealed archives and a new private output folder. Verify each manifest digest independently. Reserve a separate GPU allocation, set the original deterministic CUDA environment and set EXPIRY to its Unix end time. Run the first command for each available seed and round. Run the second for the round-24 archives of seeds 4202 and 4203. Run the final command once on CPU with the seven files together.

```sh
umask 077
export CUBLAS_WORKSPACE_CONFIG=:4096:8 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 -m sss_integration.ascii_pointer_observe "$ARCHIVE" "$SHA" \
  "$PRIVATE/observed-$SEED-$ROUND.json" --reserved-until "$EXPIRY"
python3 -m sss_integration.ascii_pointer_audit --transfer "$ARCHIVE" "$SHA" \
  "$PRIVATE/pointer-r24-v1-$SEED.json" --reserved-until "$EXPIRY"
python3 -m tools.residual.signed_receipt "$PRIVATE" "$NEW_REPORT"
```

Each snapshot is verified before and after replay. The first prediction sees no answer. The delimiter follows the generated letter. A separate pass scores the true sequence and checks equality of first-position logits and adaptive decisions under suffix changes. Every historically recorded prediction policy reproduced its exact hit IDs. Fixed-depth answers at the selected depth matched all adaptive outputs across both panels. All 15 checkpoints reconciled. The five observation jobs took about 75 seconds in total on an RTX 3070, excluding process startup and the separate transfer tests. Peak allocated tensor memory reached about 225 MiB. Individual questions, predictions, log probabilities and intermediate symbols remain private. The scoring report regenerated byte for byte from the retained observations. No historical artifact or training job was rewritten.

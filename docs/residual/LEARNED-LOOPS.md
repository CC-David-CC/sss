# Learning when to continue

## What the first seed learned

**Repeating only the middle four blocks reached 170/216 on the rotating panel after 24 rounds. It rarely went beyond three passes when new tasks actually required four or five.** This is a matched exploratory screen from scratch, with one training seed. The model learned a useful stopping signal inside the practiced range. It has yet to demonstrate a general algorithm.

![Learning curves showing net points and correct answers with timely exits](loop-learning.svg)

| Seed 4201 at round 24 | Right | Wrong | Net | Fixed right | Timely stops | Right and timely | Entire path and answer |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Single pass | 108 | 108 | 0 | 108 | — | — | — |
| All eight | 141 | 75 | +66 | 127 | 197 | 131 | 86 |
| Middle four | 170 | 46 | +124 | 155 | 214 | 168 | 137 |

All columns except fixed refer to the rotating panel. Each panel has 216 questions. The final four rounds together gave 432, 515 and 614 correct respectively across 864 repeated assessments. These observations reuse graphs. The last checkpoint is a scheduled measurement, with no winner selection or ceiling claim.

In round four all three models repeated one answer across all six keys on every one of 36 tables. At round twelve the all-eight model scored 106 right and 110 wrong, or **−4**. By round 24 the middle-four model varied its answer on every table and answered all six questions correctly on seven tables. In the 324 key pairs that require different answers it changed its prediction 212 times, answering both correctly 196 times. In 216 pairs that should agree it changed its answer 76 times.

### Where the extra passes helped

| Round 24, rotating panel | Forced one | Learned exit | Forced three | One hop /72 | Two hops /72 | Three hops /72 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All eight | 68 | 141 | 145 | 68 | 36 | 37 |
| Middle four | 72 | 170 | 173 | 69 | 63 | 38 |

The final three columns use learned exits. The middle-four model used 434 passes instead of 648. This saved 214 middle traversals, or 856 of 3,456 total block applications, at a cost of three exact answers compared with forcing all three passes. Earlier exits still pay for both outer pairs. This measures work, not a wall-clock speedup. Single-pass training differs in both depth and auxiliary supervision. Only the within-model forced controls hold training fixed.

### Why allowing more time was insufficient

With a budget of five, the full-stack model continued past pass three on **0 of 216** questions requiring four or five steps. The middle-four model did so on **3 of 216**. Neither produced a complete correct path and answer on any of those longer questions. The shorter training graphs can teach a shortcut for depth. Testing fresh layouts separately reveals that failure. Next isolate variable-length training and compare supervision on the current source address with terminal prediction alone. Keep the longer diagnostic layouts out of training and reserve a new independent test family.

### Cost and scope

| Model | Total training seconds | Training tokens/s | Peak training MiB | Peak evaluation MiB |
| --- | ---: | ---: | ---: | ---: |
| Single pass | 73.63 | 21,029 | 1,098 | 610 |
| All eight | 207.73 | 7,453 | 2,384 | 614 |
| Middle four | 140.86 | 10,992 | 1,744 | 614 |

Each run processed 1,548,288 training tokens on the same RTX 3070. Rates divide total training tokens by time inside the trainer. Peaks are separate maxima of allocated tensor memory. Training timers exclude evaluation and checkpoint I/O from training. The original frozen 675 gave 1, 1 and 0 correct respectively. These models received only pointer lessons. No prior skill was loaded and no candidate qualifies for promotion. The original blind bank stays sealed.

A lookup can return another address or a terminal character. That distinction gives the model a reason to continue. The model predicts its next symbol from its current state. An uppercase symbol means another address, a lowercase one means it believes it has finished. A hard cap limits cost. Reaching that cap while still predicting an address is a timeout.

## Pilot design

- Start the real 30,482,944-parameter dense SSS model from scratch. Compare a single pass, three traversals of all eight blocks and three traversals of the middle four with two entry and two exit blocks run once. Retain the entire graph. Every weight is trainable. No separate planner parameters or externally supplied hop count.
- Train on balanced one-, two- and three-hop requests in tables with six keys, two chains and two distinct terminal values. Hold out entire routing graphs. The 288 training graphs never occur among the 36 fixed or 36 rotating assessment graphs. Each assessment asks all six questions on each table. The rotating panel changes terminal assignments without replacement for up to 30 rounds. It reuses graphs, so rounds are dependent.
- Use the same 3,072 ordered examples each corresponding round across arms, with new selection each round. Run 64 AdamW updates of 48 examples. Warm up linearly for 64 steps to 0.00055 and then hold. Use FP32. Keep scores on the original 675 separate. This single-skill acquisition experiment cannot establish retention of a pretrained curriculum.
- For progress supervision, train the tied alphabet readout before the exit blocks on each successive symbol along the true path. Repeat the terminal target after arrival. Average that cross-entropy over passes and add it to the standard answer and delimiter loss. Forced passes during training keep update counts matched. The single-pass baseline uses answer loss alone. Optional plain recurrent controls isolate the added supervision.
- At inference, remove finished examples before the next pass, then run the exit blocks once. Only the hidden state at the causal prompt boundary determines continuation. The assessment checks both the first character and the end delimiter. No targets, step counts or oracle states feed the stop rule. An oracle path length is a reference for this task, not a universal lower bound on computation.
- Measure exact answers under forced one, forced maximum and learned execution on the same weights. Count on-time stops, early stops, late stops, timeouts and **joint** success, meaning a correct whole answer and a timely voluntary stop. Compare with fixed-pass behavior and a separately trained single-pass baseline. A constant exit time can get 72/216 timely stops on this balanced panel. Report per-depth outcomes to detect shortcuts. More passes alone cannot demonstrate learned iteration.
- Exploratory first screen with seed 4201. Inspect four rounds before expanding. Any extension or design change is exploratory. A successful one-seed screen needs paired replication and harder transfer checks. Score changes cannot establish a learning ceiling.

[Task and oracle](../../sss/suites/ascii_school/pointer_steps.py) · [State readout and execution](../../sss_integration/ascii_pointer_steps.py) · [SSS runner](../../sss_integration/ascii_pointer_train.py) · [Frozen replay](LOOP-SCOPE.md)

Run inside a reserved allocation with no other device computation. Supply a dedicated private tmpfs directory and the Unix expiry of that allocation. Keep the exact revision on resume. The last verified head selects one of two alternating restart slots. A changed objective requires a distinct run. Archive the sealed slot and records before releasing temporary storage.

```sh
P=$(mktemp -d /dev/shm/sss-learning.XXXXXX)
CUBLAS_WORKSPACE_CONFIG=:4096:8 python -m sss_integration.ascii_pointer_train "$BANK" "$P" \
  --seeds 4201 --arms full3 inner3 base --until 4 \
  --revision f5b159de32f4aefc1580627081a10abdd6f416ca --reserved-until "$EXPIRY"
```

## What does zero mean?

The standard score counts exact answers. Zero means every answer was wrong. At CC-David-CC's suggestion the explorer now reports a second measure. Each correct whole answer earns one point and each wrong answer costs one point. With 216 questions the net score ranges from −216 to +216. The sign changes at 108 correct. This linear rescaling preserves ranking and leaves the optimizer and the historical scores untouched.

Each development table has two terminal values, each correct for exactly three of its six keys. A model can find a terminal and repeat it six times. That gives it three right, three wrong and zero net points. This is a baseline for a specific shortcut. It is not the expected score of a random character from the entire vocabulary.

To expose the shortcut, change just the requested key. Nine of the fifteen unordered key pairs on every table need different answers. Count how often the first predicted character changes, how often both whole answers are correct, and how often all six predictions are constant. A stronger check compares the entire sequence of intermediate predictions with the oracle and requires the final answer, including its delimiter. That measures an observed readout, not a proof that the network used it as its internal algorithm.

## Training and replay

Seed 4201 continued from the verified round-four slots through round twelve and from those slots through round 24. Each model received 73,728 presentations and 1,536 optimizer updates. For continuation, keep the same source, output and allocation controls and set `--until 12` then `--until 24`. The arm order was middle, full, baseline for the first extension and middle, baseline, full for the second. Timing shares desktop graphics and each arm has a different compute budget.

[Aggregate records](fixture-v1/learned-loops.json) include selection and model fingerprints, both assessment panels, loss, per-depth exact scores, fixed-panel transitions, achieved passes, 21-skill checks, timing and memory. The replay validates the completed head, hashes every file of the sealed independent copy before and after scoring and matches exact item IDs on both panels. Only aggregate measurements are published.

For the extrapolation check, keep the prompt format and replace the two length-three chains with lengths four and two, then five and one. Ask all six questions on 72 tables per layout. Compare caps of three and five on the same repeated model. Only the questions needing four or five steps appear in the explorer's longer-path table. With imbalanced terminal frequencies, a correct long-path answer alone is weak evidence of a complete traversal. No additional training uses these layouts.

```sh
# Run once per independent archive. Supply --transfer only on round 24.
CUBLAS_WORKSPACE_CONFIG=:4096:8 python -m sss_integration.ascii_pointer_audit \
  "$SEALED" "$MANIFEST_SHA256" "$OUT/r24.json" --transfer --reserved-until "$EXPIRY"
python -m tools.residual.pointer_receipt "$OUT/report.json" "$OUT/r4.json" "$OUT/r12.json" "$OUT/r24.json"
python -m tools.residual.loop_chart "$OUT/report.json" "$OUT/curve.svg"
```

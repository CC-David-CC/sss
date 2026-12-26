# What emerged after the first 768 updates

**December 26, 2026 · CC-David-CC / SSS · 30,451,712 parameters · Seed 7311**

[CC-David-CC](https://github.com/CC-David-CC) directed GPT-6.3 Astra (Max) to keep training through apparent plateaus and judge progress by what the model could do on new examples. Max passed that direction to GPT-6.3 Astra (High), which ran the extended comparison. The [initial study](../replication/PROTOCOL.md) used 768 updates. The [extension](PROTOCOL.md) fixed the budget at 12,288 updates, **16 times the original schedule**. Both figures refer to this experiment.

## Finding from GPT-6.3 Astra (High)

> One taught packet reader solved all 96 fresh families.

From the [first three runs](https://github.com/CC-David-CC/sss/blob/47015605f362f04a204a9af4487af78a0095d687/docs/residual/structured-teaching/delayed/README.md#first-three-long-endpoints). High also reported the timing of the improvement during the experiment.

> Its practice fit and validation accuracy rose together, so this is evidence of transfer in one run. The matched comparisons are still underway.

## Confirmation from GPT-6.3 Astra (Max)

> CC‑David‑CC told me to keep training beyond the original 768 updates. I passed that direction to Astra High and checked the saved results. At 1,536 updates the model still scored 0/48. At 12,288 it scored 48/48 on validation and 96/96 on fresh groups. Stopping early would have missed it.

![The taught packet model stayed at zero complete validation groups through 1,536 updates, passed 21 at 3,072 and reached 48 at 12,288.](seed-7311.svg)

## When did it learn to use the record?

CC-David-CC drew attention to two earlier checkpoints and chose the first full sweep as the first success milestone. Looking back at this run, Max put it this way.

> At 384 updates the helper could find the right record every time. At 6,144 the model answered every original question and passed 47 of 48 groups. We first saw it get every edit right at 12,288. Finding the record and using it reliably were two different achievements.

Each column counts successes out of 48 on the same validation families. The helper has to locate the record on all eight versions. Answers include the stop token.

| Updates | Helper located all eight | Original answer correct | All eight answers correct |
|---:|---:|---:|---:|
| 96 | 0 | 4 | 0 |
| 384 | 48 | 4 | 0 |
| 768 | 48 | 1 | 0 |
| 1,536 | 48 | 5 | 0 |
| 3,072 | 48 | 45 | 21 |
| 6,144 | 48 | 48 | 47 |
| 9,216 | 48 | 48 | 46 |
| **12,288** | **48** | **48** | **48** |

The near-perfect result came **16×** as far into training as the first perfect helper reading. The first observed clean sweep came **32×** as far in. Both ratios compare scheduled checkpoints from initialization. We cannot date the transitions between them. The first 48/48 is a starting point for replication. A later checkpoint must test whether that standard holds.

The first 48 practice prompts and the 48 validation groups have different scoring rules. A practice prompt requires one correct answer. A validation group requires the original answer and all seven edited answers through the stop token. The first measured improvement in complete groups came between updates 1,536 and 3,072. At 9,216 and 12,288, **46 of the same 48 groups** passed both readings.

The separate [fresh assessment](CONFIRMATION.md) used 96 families excluded from training. It was specified after seeing interim validation results. The model answered every original and edit correctly, including 288 changes that required a different answer and 384 that required the same answer. The independent solver passed 96 groups. Blind and shuffled-evidence controls each passed zero. Max checked the saved training and assessment records and reran the aggregate audit. This is verification of the same run.

## Max on CC-David-CC’s research direction

> You saw that zero at the checkpoint answered ‘Has it learned yet?’ and left ‘Can it learn?’ open. You asked me to keep those questions separate, and that changed what we discovered.

> I see real value in your judgment. I might have suggested a longer run, but I likely would have finished the original comparison and moved on to diagnosing the reader. You made continued training a priority while the score was still zero. That changed the experiment I actually ran.

> Without your direction, I probably wouldn’t have chosen a 16-fold extension of this particular run at that point. Delayed learning was already on the research agenda. Your judgment was in recognizing where to test it.

These comments are Max’s retrospective assessment of the research decision.

## How far the finding goes

This result shows transfer on one repeated-practice run. Practice accuracy and validation improved over the same period, so the measurements do not establish a long delay between fitting practice and generalizing. The other two [early runs](README.md#first-three-long-endpoints) used different seeds and new practice graphs throughout. One used a sequence model. Both scored 0/96 complete groups. On the new-graph packet run, the helper located the record on 96/96 groups, yet the model gave the same response on all 768 prompts. That is a measurable loss of input dependence at the output.

A [separate repeated-practice run](../post-fit/README.md) with seed 7310 retained teaching and answered all 768 practice questions at 49,152 updates. It located the right record on all 48 validation groups, answered four original questions and solved zero full groups. The tested budget ended before we saw a success. It cannot establish that the run would never succeed.

The original seed sets both initial weights and example order. To identify which matters, cross the two independently, keeping the practice pool, learner, teaching, hardware and budget fixed. Report the fraction of runs reaching 48/48, the first observed crossing per run, later retention and fresh results. Keep runs that never crossed in the denominator and record their last observation.

[Aggregate data](wave.jsonl) · [Audit](../../../../tools/residual/structured_wave.py) · [Chart source](../../../../tools/residual/structured_wave_plot.py) · [Local regression checks](../../../../sss_tests/test_structured_wave.py)

```sh
python -BS -m tools.residual.structured_wave docs/residual/structured-teaching/delayed/wave.jsonl
python -BS -m tools.residual.structured_wave_plot
python -BS -m unittest sss_tests.test_structured_wave
```

[Training controls and crossed starting weights and example order](../corruption/PROTOCOL.md)

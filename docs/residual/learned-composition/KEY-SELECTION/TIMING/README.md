# Seven selectors finished perfect. Four stayed perfect at every late check.

[Original experiment](../README.md) · [Transition counts](TIMING.md) · [All 3,084 readings](readings.csv) · [Full-size chart](timeline.svg)

A model can reach the right answer, lose the rule and recover before the next checkpoint. Among the seven aligned selectors that ended at 384/384 complete groups, **three had scored zero in between**. Five other selectors were still at zero when the run ended.

![Action and matching-row accuracy every 96 updates for all 12 histories](timeline.svg)

| What we observed from 24,576 to 49,152 | Runs | Which ones |
|---|---:|---|
| Passed at all 257 checks | 4 | Always 8214, Fade 8213 and 8214, Shuffled 8214 |
| Lost groups and returned to full by the last check | 3 | Always 8212, Shuffled 8212 and 8213 |
| Ended with zero complete groups | 5 | All three Action only runs, Always 8213, Fade 8212 |

There were **15 drops and 10 returns**. Nine returns followed a single missed reading. The other followed two. These counts describe what we saw at 96-update intervals. The exact step of a change is unknown, and a reversal between checks could go undetected.

## What broke between the two reads

- **Finding the right row can survive the loss of the action.** With continuous correct row feedback, seed 8213 first lost the action at 45,120. The matching-row head still got all 3,072 choices right at every one of the final 43 checks. At 49,152 the action head got only 768 right.
- **A successful endpoint can hide repeated failures.** Shuffled 8213 got 384/384 at the original 24,576, 36,864 and 49,152 checks. It dropped to zero six separate times between 36,768 and 38,208. The 36,864 checkpoint sat between two of those failures.
- **A drop can reverse, then recur.** Action only 8213 first fell at 35,424 and returned to full at 35,520. It fell again at 46,080 and stayed below full for the remaining 33 readings, counting that one.
- **The reverse happened too.** Always 8214 had one imperfect matching-row check and perfect actions at every check. The two predictions can fail separately even under continuous teaching.

Practice and fresh **individual action accuracy matched at all 3,084 readings**. In the 286 readings with zero complete fresh groups, individual accuracy was 25% at 13 readings, 50% at 257 and 75% at 16. Losing all groups can mean getting one type of decision consistently wrong. The aligned design makes the four combinations of matching row and display order especially important.

Even large margins preceded the five final losses. The smallest correct action margin on the preceding fresh panel ranged from 14.72 to 16.62 logits. The next reading was already wrong. The gap could also move sharply and recover. In Always 8212, the minimum went from 16.64 to −2.26 to 12.98 over three consecutive readings.

For future runs, keep three numbers separate. Record when the rule first works, whether it holds across a fixed window, and where it ends. Keep a recoverable earlier model and optimizer even when continuing the full training budget. A useful next comparison would replay the same pre-drop states and batches with one optimizer setting changed at a time. That intervention has yet to be tested.

## What we measured

The [original study](../README.md) asked a 2,377-parameter selector to choose instruction C or D using a key returned by the first read. The second read gives a wrong answer if that choice is wrong. In this diagnostic both table reads are exact. The matching-row predictor and the action predictor share features. One never receives the other’s prediction. “Always” trains both throughout. “Fade” reduces the row loss to zero by 6,144. “Shuffled” uses the same schedule with the row labels permuted inside each batch. All four schedules use the same inputs at evaluation.

We wrote the diagnostic plan at 16:02:39 UTC on December 29, 2026, **after seeing the original results**. We included all twelve aligned histories. This design ties the processing of each ID and pools the results. The four combinations of display order and matching row have a direct interpretation here. Flat selectors can respond separately to individual IDs. See the [original methods](../METHOD.md) for the flat comparison, training procedure and fixed primary outcomes.

Starting at 24,576 updates, we restored each saved model and AdamW state. We replayed the same practice order up to the original 49,152 horizon in memory. We measured on the original practice and fresh panels after each block of 96 updates, one full pass over the practice set. That gives 257 readings per history including the starting state. We checked the original model and optimizer tensors at 24,576, 36,864 and 49,152, along with the earlier panel scores, changes in correctness and final key interventions. All 36 comparisons agreed. No extra practice went into the saved models. No packet reader weights changed.

The 3,084 readings come from **three seeds** on the same development problems. A seed changes both starting weights and practice order. The 384 fresh groups each require eight correct paths. The same twelve histories appear throughout. This cannot establish a failure rate for future runs, identify the optimizer as the cause or show that an unsuccessful run will never recover.

## Rebuild the figures locally

From the repository root, Python 3.11 or later can reproduce the tables and chart from the three aggregate files and [the earlier measurements](../counts.json).

```bash
set -eu
report=docs/residual/learned-composition/KEY-SELECTION
out=$(mktemp -d)
python3 -BS -m tools.residual.learned.cadence_results \
    "$report/counts.json" "$report/TIMING" "$out/report"
for file in TIMING.md readings.csv timeline.svg
do
    cmp "$out/report/$file" "$report/TIMING/$file"
done
```

[8212](8212.json), [8213](8213.json) and [8214](8214.json) contain practice-order and model fingerprints, scores and signed margins. Each head stores four triples in the order described in the [timing table](TIMING.md). Each triple gives the number correct and the smallest and largest true-class logit minus the other logit. A positive margin favors the correct answer. Ties select class zero. The CSV loss is mean action cross-entropy on that panel.

To replay the optimization, first reproduce the aligned histories in the [local training instructions](../METHOD.md). Keep the resulting `work` directory and use the same environment. Fresh builds on other platforms can diverge. The replay checks against its own local checkpoints before the report checks the earlier fingerprints.

```bash
set -eu
: "${work:?Set work to the original training output directory}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 -B -m unittest -v \
    sss_integration.learned.test_conditional_cadence \
    sss_integration.learned.test_conditional \
    sss_tests.test_key_choice sss_tests.test_cadence_results
rerun=$(mktemp -d)
for seed in 8212 8213 8214
do
    python3 -B -m sss_integration.learned.conditional_cadence \
        "$work" "$seed" "$rerun/$seed.json"
done
python3 -BS -m tools.residual.learned.cadence_results \
    "$work/report/counts.json" "$rerun" "$rerun/report"
```

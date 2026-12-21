# What can we change in a training experiment?

The immediate question is whether alternating a large update on more examples with a small update on fewer examples improves learning or retention. The first experiment averages gradients over supervised tokens within each step. AdamW then rescales the update with its running moments. The rate alone cannot tell us how far the weights moved.

## Separate the controls before choosing ranges

| Control to vary | Hold fixed or match | What it can reveal |
| --- | --- | --- |
| Mean learning rate | Shape of schedule, steps, data | Whether updates are too small or disruptive |
| Size of the swing | Mean rate, period, order and batch | Whether variation itself helps |
| Period | Mean and swing, equal numbers of high and low steps | How long the optimizer needs to settle |
| Starting phase | Same complete cycles and starting checkpoint | Sensitivity to order and the last update |
| Duty cycle | Mean, period and one chosen measure of swing | How much time to spend at the high rate |
| Waveform | Period, mean and variance | Abrupt versus gradual changes |
| Warmup, decay, restart | Vary each separately and account for total rate budget | Sensitivity to training stage |
| Mean examples per update | Same token budget, also report a separate equal-step comparison | Noise and number of weight updates |
| Variation in batch size | Mean batch, rate, total examples, steps, example sequence | Effect of regrouping examples |
| Phase of batch versus rate | Identical batch boundaries and schedule values | Whether the high rate benefits from more examples |
| Loss normalization | Batch plan and sample order | Effect of unequal numbers of supervised tokens |
| Microbatch size | Same optimizer batch, accumulation precision and clipping point | Numerical and memory effects of splitting work |
| Optimizer family | Same training data, budget and separately tuned reference | Differences in the update rule |
| Momentum, second-moment decay, epsilon | Vary one at a time within optimizer | Memory of prior gradients and numerical sensitivity |
| Weight decay and clipping | Vary separately and record how often clipping occurs | Regularization versus suppressed large steps |
| Weight precision | Same grouping, rounding, master state and optimizer | Error from weight storage |
| Gradient sum, moments, compute precision | Change one format at a time | Which arithmetic or stored state limits progress |
| Rounding rule, scale granularity, retained master weights | Vary separately at fixed bit width | Whether small changes survive quantization |
| Recompute and layer lifetime | Same numerical update, compare checkpoint identities | Memory and time cost of retaining intermediates |
| Focus, replay, order, difficulty, new examples | One lesson policy at a time, matched budgets | Forgetting, memorization and transfer |
| Encoding and representation | Matched semantic examples, count both examples and tokens | Whether a task is hard to represent |
| Depth, width, feed-forward profile | Budget-matched designs plus isolated width or depth changes | Where capacity is useful |
| Expert count, routing, active experts, shared layers | Vary separately where possible, report total and active parameters | Conditional capacity and cost per token |

## How to read the first paired run

Use [the schedule definitions](cycles/README.md) and [completed rows](cycles/summary.csv). Compare a fixed batch and rate against each rate order first. Compare the fixed rate across fixed and variable batches next. Within the variable batches compare high-first and low-first against the fixed rate. Finally compare the high-first minus low-first effect between batch plans. That last difference helps distinguish pairing from simple order sensitivity. Swapping the batch order independently would check whether effects come from which examples share an update.

These rows describe planned controls as well as measured ones. A row in this list does not establish a result. Direct Q4 versus Q4 with a master copy changes the rounding policy as well. Replacing the full training method with streamed Q4 changes several quantities. Treat those as system comparisons.

Keep the evaluation suite, starting checkpoint within each seed, lesson sequence, fresh panels and token budget fixed unless the intervention explicitly changes one of them. Repeat across independent initializations. Report whole-answer scores, retained and lost answers, fresh accuracy, training and validation loss, measured time and peak memory. Compare complete cycles and phase-matched endpoints. A score increase alone cannot demonstrate escape from a local minimum.

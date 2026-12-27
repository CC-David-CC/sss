# Can averaging a correction across views help a trained reader?

David (CC-David-CC) proposed averaging updates across seeds to emphasize
what is invariant. This is the **matched-coordinate** version of that
[question](../../UPDATE-AVERAGING.md). Start with three independently
trained models, one per seed. From each parent run a pair of comparisons.
Within a run, all replicas start every update at identical weights.
They see three different renderings of the same problem. We never average
unrelated initializations, arbitrary hidden units or final checkpoints.
Decoding is greedy. The experimental seed selects training history and
ordering. It does not simulate a user's sampling setting.

## What happened in the six continuations?

[Chart, paired scores and verified aggregates](averaging-rtx-2304/README.md)

All six children started at the intended parent clock. Within a seed,
both methods reproduced the same pre-update measurements on the 3070.
Across the move between runtimes the strict parent groups showed no
gains or losses, and the original correct **counts** matched. Equal
counts alone cannot establish identical logits.

Each row below tests fresh tables. In the familiar column the two
operations appear in one of the three orders used in practice. In BA
they run in the omitted order. Each cell gives mean gradient first,
then mean signed change. A retained BA group needs six correct stopped
answers at each of the final two readings.

|Parent|Familiar /1,728|BA /576|Retained BA groups /576|Original single lookup /1,152|
|---:|---:|---:|---:|---:|
|7612|987 / 678|55 / 56|0 / 0|59 / 111|
|7613|169 / 391|37 / 38|0 / 0|157 / 154|
|7614|1,727 / 1,666|98 / 0|2 / 0|155 / 76|

The familiar advantage changed direction across parents. After 1,152
updates both children of 7614 had jumped, from 137 to 1,516 and from
230 to 1,474 over the previous 576 updates. The other four children
were still between 141 and 149. At that reading the two 7614 children
answered only 89 and 13 of 576 BA requests. The fast rise on familiar
orders failed to carry across to reliable order reversal.

### Was the zero just a stopping problem?

The [7614 mean-change run](averaging-rtx-2304/7614-mean_delta.json)
gave 53 → 41 → 13 → 4 → 0 correct BA answers out of 576 at successive
readings. From +576 to +2,304 its mean negative log probability of the
correct **first symbol** rose from 2.58 to 14.56 nats for BA while it
fell from 2.41 to 0.17 for familiar orders. The first symbol is scored
[before checking the stop](../../../../../sss_integration/reader_averaging_eval.py).
If that symbol won on every question, its probability would be at least
1/32 each time, using the [32-token vocabulary](../../../../../sss_integration/structured_teaching.py).
The mean loss could then be at most ln(32), about 3.47 nats.
So stopping alone cannot explain this zero. The aggregate does not
tell us which wrong operation the reader used, or how many stops failed.

The other 7614 child also became less confident on BA on a geometric-mean
basis, even as its exact count went from 49 to 98 over that interval.
Its BA loss rose from 2.56 to 12.41 nats. A few more successful cases
can coexist with more severe mistakes elsewhere.

Every child lost much of its original single-lookup performance.
The parents answered 1,137, 1,150 and 1,149 of 1,152 before the fork.
All 6,912 view gradients were clipped in each 7612 and 7613 run.
For 7614, the counts were 4,207 and 5,502. These are observations from
the same trajectories. They do not tell us whether clipping caused
the difference between parents.

This tests whether to average gradients or the resulting updates for
three matched renderings. We still need a matched single-view baseline
to measure the value of adding views, a shuffled-view comparison to
isolate their alignment and a fixed-rate comparison to isolate the rate
decline. These measurements do not show mastery, a ceiling or a speed
advantage across new devices.

## Fixed before training

Use the [staged packet parents](FIELDS.md) at AdamW step 24,576. The
original runtime used the RTX PRO 6000 Blackwell, PyTorch 2.14.0 and
CUDA 13.2. Use the RTX 3070 with PyTorch 2.7.1 and CUDA 11.8 for both
children of each verified parent. This explicit cross-runtime fork is a
separate study. Record the new pre-update predictions and any disagreement
with the original stored parent outputs. Impose exact state checks for
weights, optimizer, cursor, random states and source identity. The two
rules must have identical starting measurements on the destination. The
original same-runtime continuation and its gates stay unchanged.

|Seed|Parent SHA-256|Order of new runs|
|---:|---|---|
|7612|`40dcfcca0467eea7f54ee8a435382f6d84ceb92eede5a513809e761031627267`|Gradient then delta|
|7613|`e63bf9e80ea464fef65f34544a562667db8e02cf43064195aed9534fb00b279e`|Delta then gradient|
|7614|`06d74692a7c5f6dd2e286f583101b2e87fde97b71decb01aee03ef4b79047ac7`|Gradient then delta|

- **Mean gradient** clips the three gradients separately to norm one, takes
  their mean, then uses a single inherited AdamW state.
- **Mean delta** clips each gradient the same way. Each replica proposes a
  full AdamW step from the current common weights and its own inherited
  moment buffers. Average the three signed changes, apply once, then
  synchronize weights. The moments remain separate. Each proposal already
  includes decay. Applying additional decay would double count it.

Both methods train every weight. Both use AdamW with betas 0.9 and 0.95,
epsilon 1e-8, weight decay 0.01, FP32 and no TF32. Run exactly 2,304 new
updates with the same linear decline from 0.0003 to 0.000075, including
both endpoints. Record at 0, 576, 1,152, 1,728 and 2,304. The final AdamW
clock must be 26,880. Record a negative or missing result as such.
No stopping, extension, model promotion or rate choice based on loss
or scores. The fixed rates and shuffled-assignment variants in the earlier
proposal remain outside this screen.

## Exposure

Each of eight passes shuffles all 2,304 familiar two-read requests once.
The three views in one step use eight identical request IDs. The first
uses the original table. The second permutes the row order. The third
renames the keys, destination identifiers and payload symbols consistently,
including the question and expected answer. Verify answers and row paths
against the generator. There are 18,432 underlying question presentations
and 55,296 presentations counting the three views, or 5,529,600 input
positions per run. Matching order, views, seed and parent are mandatory.
All AA, AB and BB practice uses the original training tables. No BA, held-out
table family, evaluation example or score enters optimization. Only the
existing supervised two-read loss and two native route targets are used.

## What would count as evidence?

The primary descriptive contrast is the per-seed delta-minus-gradient
difference in retained **strict fresh BA** groups at the final two
readings. Each must answer all six views correctly with a generated stop
at both readings. Report the two raw counts, denominator 576 and difference
for all three independent parents. Report both zero where appropriate.
No equivalence or superiority claim from this small exploratory comparison.

Also report one-read retention, fresh and familiar originals, retained
familiar groups, acquired and lost cases, and paired row, key and renamed
views. Familiar six-view groups can include a BA counterfactual. Keep the
original familiar requests visible separately. Report training seconds,
evaluation seconds, restart costs, clipping, throughput and memory
separately. Shared desktop timings include any delay inside a measured
interval. No blind test, promotion, or generalization claim based
on training scores.

## Reproduction and checks

The [runner](../../../../../sss_integration/reader_averaging_study.py)
requires the verified parent itself, including private optimizer and
random states. The aggregate JSON on GitHub is sufficient for
rechecking reports. It cannot substitute for an optimizer restart.
Use one allocated, otherwise compute-free GPU, private scratch and a new
directory per parent and rule. Reserve space for two copies of the
largest restart during readback. Keep every checkpoint private.

```sh
export CUBLAS_WORKSPACE_CONFIG=:4096:8 OMP_NUM_THREADS=1
python -S -m unittest sss_tests.test_reader_averaging_study sss_tests.test_reader_averaging_evidence
python -m unittest sss_integration.test_reader_averaging_study
python -Bu -m sss_integration.reader_averaging_study "$parent" "$out" \
    --method mean_gradient --seed 7612 --until 576
# Use the digest printed after restart readback at step 25,152.
python -Bu -m sss_integration.reader_averaging_study "$parent" "$out" \
    --method mean_gradient --seed 7612 --resume-sha "$verified_sha"
```

Omit `--until` to run through step 26,880. Substitute `mean_delta`
and a new directory for the other rule. Substitute each seed and its
matching parent as a pair. Both children inherit the complete AdamW
state, including step 24,576. Any change in optimizer settings or
generator identity must fail the fork check.

Two checks run outside the learning clock. With identical views, the
methods must produce first-step weights within absolute error 2e−7.
With the three different views, save and reload after one step.
The second update must exactly reproduce the uninterrupted result,
including the three replicas, each private optimizer history, random
states and loss measurements. The measured run starts again from
the same parent and verifies its own second update. Its optimizer
clock and schedule exclude all check steps.

The runner retains one rolling `restart.pt` per child and a seal for
each measured save. A completed child also contains `run.json`.
Copy **only** completed aggregate records to a fresh directory with
names like `7612-mean_gradient.json`. From the repository root run

```sh
python -S -m tools.residual.reader_averaging_study "$report_dir"
python -S -m tools.residual.reader_averaging_study "$report_dir" --check
```

The report checks the original archive receipt, source scores, evaluation
bank, renaming maps, exposure, step counts, learning rates, timing and
retention identities. It rejects partial learning curves. A missing
method leaves a visible pending pair. Reproducing one such report
does not establish a benefit from averaging over single-view training.

## How long did the runs actually take?

The training clock omits retries, evaluation and saving. To see their
combined cost, the last column uses the same host's UTC clock from the
first training launch through the final file checks, rounded to whole
seconds. It includes evaluation, saving, pauses, abandoned work and
waits before restarts. It excludes preflight rejections, separate
post-training probes and archiving. A launch means the trainer started.
A planned restart also counts. Only the training and evaluation columns
come from the aggregate JSON. Elapsed seconds and launches are independent
measurements from the private run logs, matched on the final file digest.
Desktop load varied. These elapsed times measure the cost of this experiment
and cannot isolate the computational cost of a training method.

|Seed|Training|Launches|Train s|Evaluation s|Elapsed s|
|---:|---|---:|---:|---:|---:|
|7612|[mean_delta](averaging-rtx-2304/7612-mean_delta.json)|1|362.3|464.5|880|
|7612|[mean_gradient](averaging-rtx-2304/7612-mean_gradient.json)|1|336.8|488.3|858|
|7613|[mean_delta](averaging-rtx-2304/7613-mean_delta.json)|1|381.6|433.7|870|
|7613|[mean_gradient](averaging-rtx-2304/7613-mean_gradient.json)|1|366.4|478.7|883|
|7614|[mean_delta](averaging-rtx-2304/7614-mean_delta.json)|1|373.0|438.1|865|
|7614|[mean_gradient](averaging-rtx-2304/7614-mean_gradient.json)|1|349.5|479.9|866|

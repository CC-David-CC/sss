# Does a longer prefix teach the reader faster?

[**How many examples should come before a question?**](context-budget-12288/README.md)
compares zero through seven examples after 12,288 updates, including a
separate test where the reader needs evidence from an earlier example.
The original short screen follows below.

David proposed varying the number of solved examples before a question.
This is a short **development** screen on the one-read prerequisite, from
scratch. No blind tasks, saved candidates, or promotion decisions. Separate
two questions.

1. Do visible examples in training help the model answer a new question
   **alone** earlier? Compare paired learning curves against examples processed
   individually, both at equal updates and on the training clock.
2. Does a trained model answer better **with** demonstrations? Compare the
   very same targets with 0, 1, 3 and 7 solved examples, including a different
   table that produces exactly the same answer sequence. Evaluate every
   trained arm at every prefix length, including lengths unseen in training.

[Longer training curves](depth-rtx-12288/README.md) ·
[What the first long pair showed](CONTEXT-DEPTH.md#what-the-first-paired-runs-show) ·
[Earlier question versus displayed answer](CONTEXT-INTERVENTION.md)

## Three seeds on the RTX PRO 6000 Blackwell

[Chart and scores](ctx-pro-1152/README.md) · [Paired device checks](CONTEXT-DEVICES.md) ·
[Longer comparison protocol](CONTEXT-DEPTH.md)

At 1,152 updates **both single and open8 totaled 20 correct across the
three sets of 96**. Their individual scores were 3, 7, 10 and 4, 7, 9.
After open8 training, showing one, three or seven solved examples did
not change the count on any seed, even with examples from a different
table. Mean training time was 11.90 seconds for single and 12.06 seconds
for open8. These timings exclude probes. The third set used the very
same source and inputs as the earlier pair. The pair remains below as a
snapshot of the first two seeds.

The two devices used the same initial weights, practice order, data
and 1,152-step protocol from `5ac165c`. All 15 paired final weight hashes
differed between execution stacks. Within either stack the masked8 and
single models matched exactly in every seed. On seed 7614, for instance,
the Blackwell single model changed 41 of its 96 predictions when we
changed the requested key, but it never answered both versions correctly.
The 3070 single model changed zero. A model can react to a key without
using it reliably. The different software stacks and devices changed
together, so these results cannot isolate a hardware effect.

## Three seeds on the RTX 3070

[Chart, per-seed matrix and measurements](ctx-rtx-1152/README.md) ·
[Longer training and restart protocol](CONTEXT-DEPTH.md)

**More examples did not consistently help by 1,152 updates.** Alone,
the three single runs scored 4, 7 and 9 out of 96. Open2 and open4
matched those counts. Open8 scored 4, 5 and 4. The last open8 model
improved from 4 to 9 when shown seven solved examples. Seven examples
from an unrelated table with the same visible answers produced the very
same gains. Showing the relevant table added no correct answers there.

On every unassisted test pair, changing the requested key changed the
correct answer. Across the 15 runs, only open2 on seed 7612 changed its
prediction at all (4 of 96 pairs). No model got both sides of a pair
right. This is too early to tell how context affects a reader that has
learned to look up the requested key.

Single and masked8 produced identical final weights within each seed.
The average training times were 55.72 s for single and 61.04 s for open8,
a difference of about 10%. Desktop activity and cooling pauses varied.
We counted only complete runs. Three interrupted attempts (one on 7613,
two on 7614) contributed no rows. These development results use the same
practice and question sets as the other device, with a different runtime.
Keep timing and quality comparisons within a device.

## What the first two Blackwell seeds show

[Chart, per-seed matrix and measurements](ctx-pro-1152-pair/README.md) ·
[Longer training and restart protocol](CONTEXT-DEPTH.md)

**We found no consistent early advantage from longer prefixes.** With
questions trained individually, the two models got 3 and 7 of 96 alone
at step 1,152. With eight in a causal sequence, they got 4 and 7. Giving
the latter models seven solved examples at test time left the scores at
4 and 7, including when the examples came from an unrelated table.
For open4 on seed 7613, seven relevant demonstrations raised 7 to 10,
but the other table also raised it to 9. That leaves one extra correct
answer in this comparison. No arm reached 48 of 96 at any reading.

The single and masked8 runs had identical final weight hashes within
each seed. Each arm processed 9,216 practice examples, or 921,600 input
positions. Training alone took 11.65 to 12.62 seconds per arm. The two
complete five-arm jobs took about 85 seconds each inside the runner,
including setup and probes. These are small development screens. Repeated
questions, overlapping training sets and two seeds limit inference.
The third seed did not fit the first time window. Keep this two-seed
snapshot separate from any subsequent full cohort.

Each question already provides its lookup table. An earlier example can
demonstrate how to read it, but the current question can be answered
without that demonstration. This differs from discovering a hidden rule
available only in the examples. [Bertsch and colleagues](https://arxiv.org/abs/2405.00200)
also found that the benefits of longer test contexts varied with task and
example ordering in their larger-model experiments. Their results do not
predict a best length for this reader.

## Fixed design

Each update contains eight distinct keys in the same table and relation.
One example uses 99 prompt positions and a previous answer position. Train
on all eight answer and stop pairs. The 800 input positions and 16 target
positions per update do not change. Positions within a table restart at
each boundary. No segment IDs or additional parameters.

| Training arm | Total positions per sequence | Visible *prior* examples | Mean prior |
|---|---:|---:|---:|
| single | 100 | 0 | 0 |
| masked8 | 800 | 0, isolated by causal block masks | 0 |
| open2 | 200 | 0 to 1 | 0.5 |
| open4 | 400 | 0 to 3 | 1.5 |
| open8 | 800 | 0 to 7 | 3.5 |

Use the existing 30,451,712-parameter causal reader. All weights train in
FP32 with AdamW at 0.0003, betas (0.9, 0.95), weight decay 0.01 and gradient
norm clipping at 1. Use the existing answer and stop loss plus 0.25 times
each of the field hints and current-table route loss. The route probability
does not redistribute mass spent on other examples. This is a particular
supervision choice, so a decrease could reflect that incentive. No new
positional encoding, optimizer or vocabulary. Identical initialization and
identical ordered query batches within each seed. One practice cycle covers
all 1,536 training queries twice in 384 updates. Prefixes of a cycle need
not be balanced. No change to the long-running curriculum.

Development targets are two queries per table across 48 unseen tables,
plus a row permutation and a changed key with a different correct answer.
Neither targeted key is a demonstration for its relation. All demonstrations
use distinct answers and exclude the target answer. This creates an
elimination shortcut. Under uniform guessing among remaining payloads,
the rates at 0, 1, 3 and 7 demonstrations would be 1/12, 1/11, 1/9 and
1/5. Compare related prefixes to **equally long** practice-table prefixes
with identical demonstrated answers. This control also changes the
familiarity of the table. The main metric is the whole answer, including
the stop produced after feeding back the model's own prediction. The
question's gold symbol is never a context input.

Predeclare capacity at 96 updates, then a paired screen at 1,152 where
possible. Read at step 0, 96, 288, 576 and 1,152. Report 2,304 separately
if extended. Seeds 7612, 7613 and 7614 are the independent units. Progress
on unassisted development accuracy drives the comparison. Record gains,
losses, correct-symbol probability and time separately. Also compare
unassisted row permutation and changed-key probes at the horizon. Report
the step of the first sampled 50% crossing, if any. Time excludes probes
and initialization, with total process time reported separately. Compare
hardware separately. Keep incomplete sets visible and avoid treating 96
paired questions as 96 independent tables. Early screens do not establish
a learning ceiling, delayed generalization or multi-read transfer.

## Replay

Use the project's existing PyTorch integration environment on an allocated
device. The output must be new. Reverse or rotate arm order across seeds
with `--arms`, keeping all other arguments paired. Each invocation is a new
scratch run. No checkpoint or archive read or write.

```sh
python -S -m unittest sss_tests.test_reader_context
OMP_NUM_THREADS=1 python -m unittest sss_integration.test_reader_context
CUBLAS_WORKSPACE_CONFIG=:4096:8 OMP_NUM_THREADS=1 python -Bu -m sss_integration.reader_context \
    /path/to/new-result.json --seed 7612 --end 96
```

Input definitions are in [reader_context.py](../../../../../sss/suites/ascii_school/reader_context.py)
and execution in [the integration](../../../../../sss_integration/reader_context.py).
Only host-guarded, single-GPU execution is intended. The CUDA allocation
cap is an additional bound and does not reserve devices or replace the host
lease. A final JSON file contains only aggregates, input identities and
weight digests, published atomically after all requested arms complete.

## Hardware pilot

[The RTX 3070 pilot](ctx-rtx-96/README.md) is a single-seed capacity and
arithmetic check at 96 steps on source `5ac165c`. The models answered 4 to
9 of 96 alone. At seven demonstrations the related and unrelated counts
matched in every arm. Training times range from 3.75 to 4.77 seconds per
arm. These measurements say little about the onset of learning.

The [source of the comparison](../../../../../tools/residual/reader_context_report.py)
checks identities, schedules, complete paired arms, answer transitions and
resources. To verify the tables and chart, run the following from the repo
root. To reproduce in a new directory, copy the seed JSON files there and
omit `--check`. Never combine GPU models or training horizons.

```sh
python -S -m tools.residual.reader_context_report --check \
    docs/residual/reader-transfer/paired/substeps/ctx-rtx-96
```

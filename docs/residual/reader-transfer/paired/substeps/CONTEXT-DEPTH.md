# When does a longer context start helping?

The [early screen](CONTEXT.md) compared training and test prefixes. On
its first 3070 seed at 1,152 updates all five arms got 4 of 96 unassisted
queries right. Changing the key changed no answers in four of five
conditions. The correct answer changed every time. The long comparison
asks whether earlier evidence identifies a useful training signal before
the final answer follows it.

## What the first paired runs show

[Curves and raw aggregates](depth-rtx-12288/README.md) ·
[Time budgets and retention](depth-rtx-12288/AUDIT.md) ·
[Which question did it answer?](interventions-rtx-12288/README.md)

On seed 7612, we trained the same eight questions per update, with the
same starting weights, question order and target positions. The isolated
reader processed eight separate sequences. The other reader processed
one packed sequence where a question could access earlier solved examples.
The groups used one table and one operation.

|Updates|Isolated exact /1,152|Visible groups of eight /1,152|
|---:|---:|---:|
|1,152|96|96|
|1,728|96|96|
|2,304|102|96|
|3,072|99|96|
|4,608|95|96|
|6,144|539|96|
|9,216|1,152|96|
|12,288|1,147|96|

At 4,608 updates, the isolated reader's fourth block put its highest
attention on the correct row in 1,140 questions, while only 95 answers
were correct. The answer improvement came later. It retained 1,147
answers from 9,216 to 12,288 and lost five. The grouped reader gave one
constant symbol at each of the last two readings. The constant changed,
leaving zero correct questions in common despite equal scores. It also
scored just 128 of 1,536 on the final practice census.

In this pair, training took 567.5 and 679.0 seconds respectively, including
delays inside timed intervals. The first run resumed from its verified
1,152 checkpoint and had an I/O pause during training. Both had variable
desktop activity. Independent of those timings, the scores above are
at equal update counts. This is one seed. The contrast between visible
and isolated questions may depend on the batch order and representation.

## Does shuffling the tables change the result?

![Per-order trajectories, including unfinished cells](depth-rtx-12288/training.svg)

The first four completed runs share seed 7612. Every arm processed the
same number of practice requests. Shuffling changes the order **and**
which questions appear in the same update. The wall clocks come from a
shared desktop. This comparison cannot isolate either effect by itself.

|Training|At 4,608|At 6,144|At 9,216|At 12,288|First observed 50% in training seconds|
|---|---:|---:|---:|---:|---:|
|One table, isolated|95|539|1,152|1,147|444.1|
|Shuffled, isolated|577|1,036|1,148|1,152|236.7|
|One table, visible eight|96|96|96|96|Unreached|
|Shuffled, visible eight|96|96|96|96|Unreached|

The isolated readers both learned this retrieval task. Their first
observed half-correct readings were 9,216 and 4,608 updates. These are
coarse sampling times. Both visible-eight readers ended with one
constant symbol. Each retained zero exact answers between the last two
observations despite identical totals. A constant response scores 96
out of 1,152 because all twelve values occur equally often.

The shuffled isolated run yielded to a host memory limit and resumed
from a verified 6,144 checkpoint. Its 600.2 training seconds include a
pause for I/O in a measured interval. They exclude discarded work after
the saved boundary and the wait between invocations. The shuffled
visible-eight run took 635.0 training seconds.

A second intervention repeated the earlier failure. The shuffled
isolated model went from 96 correct out of 96 to one with one example
and zero with two through seven. With one example, 89 predictions were
the prior question's answer. The [paired controls](interventions-rtx-12288/README.md)
show what changed when the earlier key and displayed answer varied
separately. The [follow-up design](CONTEXT-CUES.md) adds a task where
the examples contain essential information. Keep these first-seed
observations separate from any later replications.

## Replication on 7613

[Matched training and example counts](amount-rtx-12288/README.md) ·
[Raw interventions](interventions-rtx-12288/README.md)

The second seed also learned to answer standalone questions when practice
kept them isolated. It reached the first observed 50% at update 6,144 in
both orders. Shuffling reached that threshold sooner only on 7612.
Shuffling therefore has a less consistent effect on learning speed than
the gap between isolated and visible-eight training in these two seeds.

|7613 training|Exact /1,152|Kept since 9,216|First 50% in training seconds|Alone /96|One prior example /96|
|---|---:|---:|---:|---:|---:|
|One table, isolated|1,117|966|245.9|94|0|
|Shuffled, isolated|1,134|1,034|255.2|96|0|
|One table, visible eight|96|0|Unreached|5|5|
|Shuffled, visible eight|96|0|Unreached|9|8|

For the shuffled isolated reader, changing only the earlier question's
key changed 95 of 96 predictions. Editing only its displayed answer
changed zero. With seven examples, reversing the order changed all 96
predictions. In 91 cases the prediction followed the first example's
answer in both orders. This intervention diagnoses a strong preference
for the earlier request in this representation. It cannot establish that
longer prompts are generally harmful.

The shuffled isolated run resumed from 2,304 after the connection to
the initial run ended. The grouped visible-eight run resumed from 288
after a host I/O guard. Both restart identities were verified. Training
seconds omit discarded work after a saved boundary. An additional seed
and the two intermediate group lengths were pending at this reading.

## Design recorded before long training

Train the same 30,451,712-weight causal sequence model through the first
12,288 single-read updates of the existing curriculum. This matches the
[earlier comparison horizon](PAIR.md). It covers 98,304 examples per arm,
64 passes over 1,536 practice questions. No second-read examples, evaluation
updates or transfer of selected weights. Replicate across 7612, 7613 and
7614. Measure from scratch on one device, separately from other hardware.

- Grouped order extends the screen exactly. Compare single, open2, open4
  and open8. The masked8 control stays in the short screen. It implements
  the same independent computation as single and has higher cost.
- Mixed order reuses the existing staged reader's shuffled curriculum,
  retaining individual examples or opening all eight causally. These two
  arms test whether the order within each update accounts for the result.
  Between orders, compare full cycles only. The same multiset need not
  produce the same gradients.
- At each reading, measure correct key, requested relation, full row and
  answer with a generated stop. Use the top row by mean attention at block
  four for the location diagnostic. It is a proxy for locating evidence.
  No causal mechanism follows from attention alone. Score all 1,152 fresh
  queries and all 1,536 practice queries alone. No teacher at inference.
  Track acquired and forgotten answers and the number of matching whole
  answers on the two most recent readings.
- At 1,152, 2,304, 4,608, 9,216 and 12,288 updates also test the same
  96 questions with 0, 1, 3 and 7 demonstrations and matched different-table
  prefixes from the screen. At the final reading fill in 2, 4, 5 and 6,
  using the first N demonstrations from the same seven-example sequences.
  The 96 are a subset of the 1,152, never an
  independent replication. Some prefix demonstrations are themselves
  members of the larger census. No demonstration appears in the census
  input, which always asks exactly one question at a time.
- Report the first sampled crossing of 50% unassisted fresh answers, with
  time, and the first **pair** of consecutive readings above 90%. Use the
  same criteria for the correct row. Report misses as unreached. Check for
  both acquisition and later loss. The primary time is synchronized training
  seconds. Report probe cost separately. At mixed results, keep individual
  seeds visible. The horizon is a comparison budget, never a claim that
  learning has ended.

The optimizer, clipping, objective, local table positions and causal
mask are unchanged from the short screen. Each arm writes a private
restart via the existing model, optimizer, RNG and cursor checks. Only
aggregate scores and identities are eligible for publication.

## Reproduction

Start a separate directory for each entry in the product of the three
seeds and the six conditions. The following commands show a split run.
Use the host allocation and space guards. The runner requires one visible
GPU, an isolated working directory and room for a temporary copy while
it verifies each restart. Keep restart files private.

```sh
export OMP_NUM_THREADS=1 CUBLAS_WORKSPACE_CONFIG=:4096:8
python -S -m unittest sss_tests.test_reader_context_depth
python -m unittest sss_integration.test_reader_context_depth
python -Bu -m sss_integration.reader_context_depth ./g2-7612 \
    --seed 7612 --cell grouped-open2 --until 2304
# Supply the SHA-256 printed with the checked 2304 restart.
python -Bu -m sss_integration.reader_context_depth ./g2-7612 \
    --seed 7612 --cell grouped-open2 --resume-sha "$verified_sha"
```

Omit `--until` for uninterrupted training. The runner keeps one rolling
restart per condition. Earlier seal files are the history of those bytes,
not pointers to additional retained checkpoints. It verifies the current
file digest, seal, model, AdamW step and treatment before resuming. It
rejects a completed result directory. Only `run.json` denotes a complete arm.

## Additional descriptive checks

During the first single run, before the paired long results, we added a
second way to read the training clock. For budgets of 120, 300 and 480
training seconds, report the most recent score observed by then. These
points span the early, middle and later parts of the first projected
training time. They supplement the original milestones. They cannot show
when an answer changed between observations. The clock includes a pause
within a timed segment and excludes probes, restart checks and file writes.
Time comparisons remain descriptive on a shared desktop.

For the final two readings, report both directions of answer change on
the full development census. For the 96-question subset at the last step,
show two separate contrasts at every length. Compare the same-table prefix
with no examples, then with a different table producing the identical
sequence of example answers. The second comparison helps identify changes
due to the answer sequence alone. A prompt can improve an answer without
teaching a skill that transfers to a standalone question.

## Rechecking the reports

The [reporter](../../../../../tools/residual/reader_context_depth_report.py)
checks the input banks, expected stream, complete step sequence, clocks,
model hashes, table counts and transition totals. It requires identical
runtime and seed-matched starting weights. For each grouped arm, step
1,152 must reproduce the earlier same-device screen's final weight digest
and all paired probes. Its paired comparisons use only shared seeds.
Inspect the per-seed time rows because the 3070 also serves desktop graphics.
The clocks include any interruptions within a training or evaluation interval.
Probe time and checkpoint writes are outside the training times.

For a new report directory beside `ctx-rtx-1152`, copy **only** completed
aggregate records using names such as `7612-grouped-single.json`. Keep
the original model files and private flags outside the report. Use the
following commands to generate or verify a version.

```sh
python -S -m tools.residual.reader_context_depth_report "$new_directory"
python -S -m tools.residual.reader_context_depth_report "$new_directory" --check
```

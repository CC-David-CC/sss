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

## What changed with three seeds?

These comparisons change how the **same eight** training questions
interact. All four initial conditions see 98,304 practice questions
per seed. The final question supplies the table, operation and key.
The [example-count matrix](amount-rtx-12288/README.md) also compares adding
zero through seven demonstrations at test time.

|Seed|Isolated, one table|Isolated, shuffled|First 50%, one table|First 50%, shuffled|
|---:|---:|---:|---:|---:|
|7612|1,147|1,152|9,216|4,608|
|7613|1,117|1,134|6,144|6,144|
|7614|1,106|199|4,608|Unreached|

Exact answers are out of 1,152 fresh questions at 12,288 updates.
The last two columns give updates. In this comparison, shuffling
helped one seed cross halfway earlier, tied on another and failed
to cross on the third. Keeping the table together with each question
isolated reached at least 95% exact on every seed. The first two
seeds alone gave a much more favorable picture of shuffling.

On the third shuffled, isolated run the highest attention row matched
the target on **every question** at steps 4,608 and 6,144. The reader
answered only 104 and 92 correctly. From 9,216 to 12,288 the count
improved from 187 to 199 but only **six** answers stayed correct.
It gained 193 and lost 181. Its average probability on the true symbol
was 16.2% at the endpoint, up from 8.3% at 6,144. Location, confidence
and exact retention tell different parts of the story. This model
has not established a stable solution within the comparison budget.

The grouped 7614 isolated reader improved to 1,146 correct at 6,144,
again scored 1,146 at 9,216, then gained five and lost 45. It still
retained 1,101. On the paired subset it solved 93/96 alone and 0/96
after one demonstration. With access to that demonstration blocked,
it solved the same 93 questions as before.

With eight questions visible in each group, the grouped models scored
96, 96 and 96. The shuffled models scored 96, 96 and 90. **None** of
these six runs got even one individual answer right at both 9,216 and
12,288. These nearly identical totals conceal a complete turnover of
correct answers. All six also had a mean answer loss of 1.24475–1.25147
nats per token during the last 3,072 training updates in their actual
packed format. Predicting the stop perfectly while distributing the
answer probability uniformly would give 1.24245. We find no average
advantage over that reference, even with the training context present.
We have no evidence that adding examples generally hurts other tasks.

On seed 7614, the grouped visible-eight run restarted from verified
updates 576, 1,152 and 2,304 after two memory guards and an I/O guard.
The shuffled isolated run resumed from 1,152 after another I/O guard.
All four arms for that seed finished the same 12,288 updates.

## All six training conditions

David asked whether seeing more solved examples would speed up learning. Here
the question itself already tells the reader what to do. The
[count matrix](amount-rtx-12288/README.md) separates training group size
from how many examples appear before a test question. A group of two
trains one unassisted request and another that can see one worked example.
All eight questions in each update receive supervision in every condition.

|Group|7612|7613|7614|Total / 3,456|Retained / prior hits|Net answers per training second, by seed|
|---|---:|---:|---:|---:|---:|---|
|Same table, 1|1147|1117|1106|3370 (97.5%)|3214 / 3285|1.852 · 2.073 · 2.199|
|Same table, 2|108|101|101|310 (9.0%)|51 / 280|0.022 · 0.010 · 0.009|
|Same table, 4|104|91|96|291 (8.4%)|1 / 279|0.015 · -0.010 · 0.000|
|Same table, 8|96|96|96|288 (8.3%)|0 / 290|0.000 · 0.000 · 0.000|
|Shuffled, 1|1152|1134|199|2485 (71.9%)|2188 / 2386|1.760 · 1.944 · 0.221|
|Shuffled, 8|96|96|90|282 (8.2%)|0 / 288|0.000 · 0.000 · -0.010|

Every count in a seed column uses the 1,152 standalone questions. The
retention column follows the same individual answers from 9,216 updates
to 12,288. There are 48 fresh tables, each tested on multiple queries.
Predicting a constant valid symbol and stop solves 96 per seed. Our
descriptive efficiency column subtracts those 96 answers from each final
count and divides by that run’s synchronized training seconds. It measures
the endpoint margin over a trivial baseline per second invested, with the
three rates in seed order. It cannot predict future gains. See the
[equal-time audit](depth-rtx-12288/AUDIT.md) for sampled scores.

The sharpest split is between **scheduling related questions together**
and **letting them see each other**. The first setting by itself worked
well. Giving a request access to just one earlier request in its pair
was enough to change the outcome on all three seeds. In the pair-trained
models, the highest attention weight selected the target row in 3,284
of 3,456 standalone trials. Just 297 of those trials gave the right
answer and stop. Finding a row by this measure did not imply using it.
This is a diagnostic of the fourth block, not a test of every head.

The [interventions](interventions-rtx-12288/README.md) help interpret the
isolated models. On 288 matched trials, they answered **283** correctly
alone. Adding one solved example on the same table left **two** correct.
They gave the earlier question's answer 248 times. Changing only the
earlier key changed 278 predictions. Changing only its displayed answer
changed **two**. Masking just the displayed answer still left two correct.
Blocking all cross-example links restored every standalone prediction.
With seven examples in both orders, 220 predictions followed the first
example's answer as it moved, and none tracked the last by the same rule.
These are dependent tests on the same 96 questions per seed. The effect
is consistent with answering a different request. Simply copying the displayed
answer would have predicted a different response to the key edit.

The paired score can also hide offsetting changes. In the pair-trained
readers, adding one example moved 27 correct to 25 by repairing 12
mistakes and introducing 14 others. The [paired counts](amount-rtx-12288/README.md)
also track the corresponding change in probability on the true symbol,
with every length measured against the same reference.

For fully specified questions, try isolating requests first. The
[follow-up design](CONTEXT-CUES.md) tests whether a preference for the
current question helps and whether the reader learns to use earlier
examples when they provide missing information. The mechanism and
budget matter. These runs cannot tell us how many examples a larger
model should receive or whether further training would change the ranking.

The last group-of-four run on seed 7614 hit a host memory guard while
saving update 9,216. Its temporary file had no verified seal. We restarted
from the previous verified save at 6,144. The repeated 9,216 measurement
matched the earlier key, relation, location and exact counts. Only the
verified trajectory enters the tables. Elapsed time includes the retry.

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
|7612|[grouped-open2](depth-rtx-12288/7612-grouped-open2.json)|1|554.4|136.1|710|
|7612|[grouped-open4](depth-rtx-12288/7612-grouped-open4.json)|1|543.6|109.4|675|
|7612|[grouped-open8](depth-rtx-12288/7612-grouped-open8.json)|1|679.0|112.7|818|
|7612|[grouped-single](depth-rtx-12288/7612-grouped-single.json)|2|567.5|104.3|776|
|7612|[mixed-open8](depth-rtx-12288/7612-mixed-open8.json)|1|635.0|104.7|764|
|7612|[mixed-single](depth-rtx-12288/7612-mixed-single.json)|2|600.2|121.6|990|
|7613|[grouped-open2](depth-rtx-12288/7613-grouped-open2.json)|1|493.6|111.1|625|
|7613|[grouped-open4](depth-rtx-12288/7613-grouped-open4.json)|1|515.9|108.3|645|
|7613|[grouped-open8](depth-rtx-12288/7613-grouped-open8.json)|2|618.0|108.1|811|
|7613|[grouped-single](depth-rtx-12288/7613-grouped-single.json)|1|492.5|106.7|621|
|7613|[mixed-open8](depth-rtx-12288/7613-mixed-open8.json)|1|558.4|111.7|686|
|7613|[mixed-single](depth-rtx-12288/7613-mixed-single.json)|2|533.8|126.5|862|
|7614|[grouped-open2](depth-rtx-12288/7614-grouped-open2.json)|1|562.5|132.0|716|
|7614|[grouped-open4](depth-rtx-12288/7614-grouped-open4.json)|2|523.1|109.8|957|
|7614|[grouped-open8](depth-rtx-12288/7614-grouped-open8.json)|4|675.8|126.4|1258|
|7614|[grouped-single](depth-rtx-12288/7614-grouped-single.json)|1|459.3|125.8|602|
|7614|[mixed-open8](depth-rtx-12288/7614-mixed-open8.json)|1|601.7|118.6|740|
|7614|[mixed-single](depth-rtx-12288/7614-mixed-single.json)|2|466.6|111.2|698|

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

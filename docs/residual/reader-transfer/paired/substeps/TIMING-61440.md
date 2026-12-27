# When did the answers start to improve?

This is a **retrospective replay protocol** for the three staged packet readers.
The [original observations](learning-73728/README.md) leave 12,288 updates
between full composition tests. In that gap reader 7614 went from 161 to
1,670 correct answers on 1,728 familiar questions about fresh tables. Reader
7613 improved on practice and lost fresh answers. Reader 7612 recovered.
The endpoints alone cannot distinguish a short jump from thousands of
small gains.

## What would distinguish the explanations?

Freeze the original endpoints at 61,440 and 73,728 updates. Follow all
three histories on exactly the same examples every 384 updates. This gives
33 readings and 32 intervals per seed. Every eighth interval ends at an
existing model fingerprint. This study chose the interval after seeing its
endpoints. It can localize an observed change. It cannot estimate how often
a new model will make one.

* Count a practice crossing at 2,189 of 2,304 original familiar answers
  and a fresh crossing at 1,556 of 1,728. The first reading is a left
  boundary. When a reader already passes there, acquisition may have
  happened earlier. If both gates first pass in one interval, the order
  within that interval remains unknown.
* Report the earliest local crossing for each gate, the first joint
  crossing, exits and the earliest joint reading that stays above both
  gates for all remaining observations, requiring at least two. Report
  every interval tied for the largest fresh gain. Between readings the
  exact timing is unknown. The original confirmation rule still requires
  two adjacent full readings 12,288 updates apart.
* On the same requests, count gains, losses and retained successes
  separately. Count whole tables with net improvement and deterioration.
  Repeated questions on one table share information. Treat the seed as
  the replication unit.
* A correct answer requires the emitted value and stop. A strict group
  requires all [six views](../BA-VIEWS.md). Count correct first and
  second locations, both in the same request, and both followed by an
  exact answer. These use the native read weights in stages two and
  three. A high location score alone does not establish causal use.
* Keep the unpracticed order B then A separate from AA, AB and BB.
  The fresh panel contains 48 whole tables with 12 BA groups each.
  On practice tables the BA order was also excluded. An exact solver
  must pass every group and a constant answer must pass none. Rolling
  model answers by a whole table gives a mismatched-table control.
  No sealed final assessment enters this measurement.

Training loss here averages the two teacher-forced output positions
over each preceding 384-update interval. Panel loss measures just the
first answer symbol at a single reading. Neither quantity decides when
to stop. Timing, memory and measured overhead apply only to this replay.

## Reproducibility

The [observer](../../../../../sss_integration/reader_substeps_zoom.py)
runs the existing comparison trainer in a dedicated process. It wraps
its evaluation bank, measured updates and normal reading writer only
for the duration of that run. It uses the unchanged batch order, AdamW
moments, random states, restart proof, recomputation policy and two
free generation calls. The first predicts the symbol. The second
receives that prediction to generate the stop. The observer restores
training mode and checks parameter identities, gradients, optimizer
step and random state after every measurement.

All six historical manifests and their 24 reading files have pinned
digests. Both original boundary readings must match, including private
group flags. The normal trainer must reproduce the model hash, entire
scores and training interval at **64,512, 67,584, 70,656 and 73,728**.
Recomputed elapsed times and output file hashes can differ. A failed
check invalidates the replay. The checkpoint stream goes to the null
device after in-memory verification. No original file is modified.

The CPU test uses a miniature run with and without the observer and
compares every model and optimizer tensor plus generator state. It also
tests correct answers with a wrong second location, missing stops, an
altered interval, corrupted evidence and unchanged totals with turnover.

```sh
python -BS -m unittest sss_tests.test_reader_substep_zoom
OMP_NUM_THREADS=1 python -B -m unittest sss_integration.test_reader_substeps_zoom
```

A historical run requires private inputs on the original CUDA runtime
and an assigned accelerator. Supply a read-only source descriptor with
the verified parent twice, once for restart testing and once for the
measured replay. Use a new private output directory on each attempt.
For example, with the input stream on descriptor 3 and paths supplied
by the operator, the commands below run and verify one reader.

```sh
OMP_NUM_THREADS=1 CUBLAS_WORKSPACE_CONFIG=:4096:8 python -Bu -m sss_integration.reader_substeps_zoom \
  7614 "$PREVIOUS" "$ORIGINAL" "$OUTPUT" --source-fd 3
python -BS -m tools.residual.reader_substeps_zoom "$OUTPUT/aggregate.json"
```

Only a verified aggregate is suitable for review. The
[checker](../../../../../tools/residual/reader_substeps_zoom.py)
checks the two published endpoint records, intermediate model digests,
interval loss reconciliation, costs, turnover and feasibility of every
reported count. It rejects extra fields including individual examples.
The public summaries alone cannot reproduce the private mask checks.

## Which instruction improved?

Use the optional order report to distinguish a gain on one practiced
program from a gain shared by AA, AB and BB. Keep BA separate.
The observer splits the existing predictions by the two operation
tokens. It makes no extra model calls. This is an exploratory breakdown
of the same replay, with the original acquisition and timing rules intact.

Each reading has 768 practice and 576 fresh questions per instruction.
Practice here describes the tables. BA stays out of training, even on
practice tables. Count each of the following on the same requests.

* **Exact** requires the correct original symbol and stop.
* **Same** also requires a changed key and a reordered table. All three
  versions use the same pair of operations. Other edits can change
  which program the reader must execute.
* **Strict** requires all six views. For example, changing the first
  operation of AA to B crosses into BA. A drop here can coexist with
  successful generalization to new tables for AA.
* **Linked** requires both correct original row locations. **Joint**
  also requires the correct answer and stop. Report each location
  separately. Location scores alone leave causal use unresolved.

For each metric track kept, gained and lost groups between readings.
The [validator](../../../../../tools/residual/reader_substeps_zoom.py)
reconciles counts with the original trajectory and checks that strict
successes are a subset of same-instruction successes, which are a subset
of original successes. The aggregate cannot recover individual identities.
Use a fresh output directory for this form of the command.

```sh
OMP_NUM_THREADS=1 CUBLAS_WORKSPACE_CONFIG=:4096:8 python -Bu -m sss_integration.reader_substeps_zoom \
  7614 "$PREVIOUS" "$ORIGINAL" "$OUTPUT" --source-fd 3 --orders
python -BS -m tools.residual.reader_substeps_zoom "$OUTPUT/aggregate.json" --orders "$OUTPUT/orders.json"
```

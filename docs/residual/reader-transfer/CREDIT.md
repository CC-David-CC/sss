# Which signal makes a located row useful?

New validation branch after the 7610 packet one-call control trained
for 576 updates. It located 1,152/1,152 original validation rows at
the endpoint but gave the same response on all 5,760 views. In the
separate 7311 repeat run, exchanging the prompt after block six
transferred both first symbols in 14/48 key, 12/48 relation and 13/48
needed-fact pairs. Exchanging after block two transferred zero of each.
Both cuts preserved all nuisance answers. These development observations
motivate a depth intervention. Neither screen qualifies a reader for
a dependent stage.

## Matched practice-only interventions

Use the [single-operation design](COMPOSE.md), its 1,536 original
practice queries, 1,152 validation queries and their complete paired
views. Both architectures use the identical 30,451,712 weights at
initialization, seeded order, answer-and-stop objective and 0.25
auxiliary trace objective. Keep ordinary generation unchanged. Never
supply the selected row or a generated token as a replacement input.
Use one new validation seed 7611 for all cells, FP32 and the original
AdamW schedule. Run full updates even after fit or apparent collapse.
At every measured stage compute all candidate losses. Add **one**
extra term with coefficient 0.25, or zero for the matched baseline.

| Signal | Where the gradient goes | Negative |
|---|---|---|
|Early answer|Next-symbol cross entropy after block two|Roll answer labels by one within batch|
|Later answer|Same at block six|Same roll|
|Native location|Negative log probability of the true row under mean head attention at block four|Roll target row indices by one|
|Unchanged|No extra gradient|Same loss computations with coefficient zero|

The location probability is the existing row mass for a sequence
learner and the existing normalized read weight for packet attention.
Keep any non-record mass for the ordinary model. Clamp only inside
the logarithm at 1e-12. Shared codebook, final norm and all preceding
states receive the extra answer gradient. Do not interpret differences
between answer and location as a pure change in depth. Record accidental
matches, average component losses, gradient norms, cost and attention
to distinguish a useful signal from a change in optimization scale.
The code computes all auxiliary terms on practice and routes no
gradient through held-out examples.

## Fixed screen

Fit every cell for 2,304 updates (12 epochs), batch eight, 1,843,200
positions per arm. Evaluate at 0, 96, 288, 576, 1,152, 1,728 and 2,304.
Use the one-call assessment and all software and neural controls in
[the composition design](COMPOSE.md). The lowered intervention cost
of a shortcut that never solves the problem carries no credit. Report
the primary measure as all-view validation groups retained at both of
the final two readings. Show gained, lost, early and late fit, both
directions of required edits and invariance to alternative valid paths
and reordering. Show per-stage first symbols, stop, row location, state
and true margin changes. Check each split restart and save the final
model, optimizer, order, RNG and cursor. Budget 60 minutes and 400 MB
of checkpoint transfer per cell. No blind or fresh-panel selection.

Predeclare a useful candidate as at least 90% strict retention and
five points over both the no-extra-gradient control and the matching
shift, with solver 100% and each blind or exchanged-table score at most
5%. Compare early and late answer loss at identical exposure and fit.
Use paired 2,000-draw bootstrap intervals over the 48 validation tables
with seed 7611 keeping all keys and relations together. Single-seed
intervals do not include initialization uncertainty. Replicate both
gains and failures on three new seeds and untouched content under a
separate protocol before making a mechanism claim. Continue independent
long training and two-operation experiments regardless of this result.

## Local execution

[Training and checkpoint verification](../../../sss_integration/reader_credit.py) · [Gradient, baseline and restart tests](../../../sss_integration/test_reader_credit.py) · [Generator](../../../sss/suites/ascii_school/reader_compose.py) · [Evaluation](../../../sss_integration/reader_compose_eval.py)

Use the same P4 environment as the one-call control. Seed 7611 uses
the same shuffle algorithm, with a new state and twelve epochs.
The log records interval means in the order declared by the run.
The split check uses two steps on a scratch trajectory and restores
the initial state. The 14 cells are pending until verified.

```sh
export CUBLAS_WORKSPACE_CONFIG=:4096:8 OMP_NUM_THREADS=2 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python -B -m unittest sss_integration.test_reader_credit sss_integration.test_reader_compose
for signal in baseline early early_shift later later_shift route route_shift
do
  for arch in sequence packet
  do
    cell=${arch}_${signal}
    python -Bu -m sss_integration.reader_credit "$ROOT/$cell" --cell "$cell" --device cuda
  done
done
```

## Audit by completed comparison

[Reducer](../../../tools/residual/reader_credit.py) · [Checks](../../../sss_tests/test_reader_credit.py)

Use a new file per cumulative block. Baseline requires both initial
controls. Route adds both native read interventions and both shifted
versions. Early adds both early answer interventions and both shifts.
Later completes the full set. Preserve all previous files and report
unfinished cells separately. Each record keeps counts retained within
each table. Preserve the table order across conditions when taking
paired differences. A table contains all 24 operation and key pairs.
The reducer reconstructs shifted-label collisions from the practice
schedule. The step-zero timer includes the empty update loop.

```sh
python -BS -m unittest sss_tests.test_reader_credit sss_tests.test_reader_compose_report
python -BS -m tools.residual.reader_credit "$OUT/$block.jsonl" --block "$block" --source "$ROOT"
python -BS -m tools.residual.reader_credit "$OUT/$block.jsonl" --block "$block"
```

The separate [read exchange](EXCHANGE.md) asks whether a particular
attention output can change the generated answer on these same models.

## Streamed checkpoints

The optional `--checkpoint-fd 7` sends the same verified snapshot to an
already open binary sink instead of creating a local endpoint. Set up
a dedicated descriptor with an empty destination. Verify the received
size and SHA256 independently, compare with `run.json`, then reload
the archived bytes as `endpoint.pt` for the same checks and reduction.
A successful write alone is insufficient. The final measurement
precedes serialization. In this mode save time includes preparing,
reloading, checking and writing the in-memory buffer. Report subsequent
transfer and verification separately. Compare training and evaluation
times before saving across storage modes.

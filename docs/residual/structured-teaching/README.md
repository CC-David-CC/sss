# Structured one-hop teaching at 30.45M parameters

[Can models still answer after explanation training stops?](dialogue/README.md) · [Schedules](dialogue/schedules.svg) · [Retention](dialogue/retention.svg)

[What happens after the hints stop?](full-tuning/README.md) · [Learning curves](full-tuning/learning.svg) · [49,152-update follow-up](full-tuning/POST-FIT.md)

[Longer practice and the four-record selection controls](calibration/README.md)

**Development smoke only.** Both models learned to copy from a single
record. With 24 records, none of the four main cells passed even one
complete validation group. Both architectures and both teaching settings
remain unranked. There was no held-out evaluation, skill promotion or
change to Level 0. These models use a structured alphabet and cannot take
the general session-lesson assessment.

[Generator](../../../sss/suites/ascii_school/structured_teaching.py) ·
[Training adapter](../../../sss_integration/structured_teaching.py) ·
[Runner](../../../sss_integration/structured_smoke.py) ·
[Probe](../../../sss_integration/structured_probe.py) ·
[Tests](../../../sss_integration/test_structured_teaching.py) ·
[Aggregates](smoke.json) · [Audit](../../../tools/residual/structured_smoke.py)

## Matched design

Revision `351366c`. Seed 7310, scratch, identical initial weights,
practice order, examples and tokenizer. Each graph has 12 nodes and
two directed relations. Each node has one outgoing and one incoming edge
for each relation. Payloads are a permutation of 12 symbols. Give both
models a source ID and relation, 24 randomly ordered facts (source,
relation, destination, destination payload) and an answer prompt. IDs
use 0–11, relations 12–13, payloads 14–25, prompt 26, stop 27 and mask
28. Predict the payload token then stop. In blocks of 24 graphs each
target value occurs twice and each supporting row position once.
The original queries balance relations. The independent text executor
and direct trace must agree with the unique matching fact. Exclude graph
topology collisions between splits, including edited families.

Use the same eight untied blocks, width 512, eight heads, gated feedforward
width 1792, shared token embedding and output weights, field and record
positions, normalization and three teaching outputs. Both have 30,451,712
parameters, 31,232 below the 30,482,944 reference. There are no frozen
model weights. The teaching head accounts for 1,536 parameters and has
zero objective weight in the untaught arms. Each two-block stage is a
measurement point. Backpropagate through all stages.

* Sequence uses ordinary causal token attention.
* Packet updates the query causally and each fact from the query and
  its own causal prefix. Its bank binds the relation slot's key to the
  same record's payload slot value. The answer prompt and subsequent
  token read a learned soft mixture over the bank. These explicit field
  roles give a structural prior. Neither learner receives the supporting
  row index as input.
* Teaching adds 0.25 times the stage-mean sum of binary source/relation
  match loss and cross entropy over the unique supporting row. The same
  per-fact head reads each payload state for both architectures. Labels
  are used only for practice. Free generation provides the actual first
  prediction to the model before scoring the stop token.

One pass over 768 practice families, 96 updates of eight, AdamW at
0.0003, betas 0.9 and 0.95, decay 0.01, clip norm 1, FP32. Each full
cell trains on 76,800 positions with no padding. The answer loss covers
two positions per example. The two separately initialized copy controls
use the same seed and just one matching record, 6,144 positions. The
main cells share an input budget. Attention costs differ. Per head per
layer a length-100 causal sequence has 5,050 allowed edges. Packet
attention has 3 header edges, 24 × 18 local edges and 2 × 24 read edges.
These are useful edge counts. Dense kernels, writes and scheduling affect
actual work. No equal-FLOP or speed advantage is inferred.

## Validation at fixed steps

Score 48 validation families at 0, 32 and 96. Strict groups require
original and all edits correct through stop. Change query key, relation
or necessary edge to force an answer change. Reordering, renaming IDs,
swapping irrelevant edges and using an alternative path preserve the
answer. The copy task uses a changed payload and a renamed ID. Last CE
is mean practice answer loss over updates 33–96. Seconds cover training
updates. The JSON separates probe and total cell times including the
in-memory split restart, which reproduced model, optimizer, RNG and cursor
at update two. Cell totals include initialization and first-use overhead.

| Cell | Originals 0 / 32 / 96 | Final groups | Last CE | Train s | Peak allocated bytes |
|---|---|---:|---:|---:|---:|
| Sequence copy | 0 / 15 / 48 |48|.102|.927|920477696|
| Packet copy | 0 / 48 / 48 |48|.086|1.419|920477696|
| Sequence off | 0 / 4 / 4 |0|1.308|.936|930234368|
| Packet off | 0 / 4 / 3 |0|1.335|1.352|942831104|
| Sequence on | 0 / 4 / 4 |0|1.312|.939|930234368|
| Packet on | 0 / 4 / 4 |0|1.322|1.274|942831104|

The independent oracle passed every group. Both trained copy controls
exceeded the required 90% originals and 80% relevant pairs with 48/48 on
each. Constant, masked and dynamically wrong answers passed zero groups.
Permuting evidence between examples left two copy groups correct by
coincidence and zero main groups. Blind and permuted inputs each got
4/48 main originals at the endpoint. Main results failed the required
five-point separation from wrong controls. A constant valid payload
is right on four originals. Missing discrimination blocks architectural
claims even though the easy controls passed.

All main cells generated the stop token correctly on every original.
None got both versions right on any answer-changing edit. At step 96
the untaught packet cell changed three answers on key edits, one on
relation changes, five on necessary edits and **22 on row reordering**.
The other three cells generated one distinct answer each across originals
and made no flips. The packet cell with teaching put 5.2% mean final
attention on the supporting row and selected it first on only 2/48.
The learned sequence counterpart selected it first on 0/48. Sequence
attention sums token weights within rows and can also attend outside rows.
Route values have different interpretations across architectures.

As a diagnostic only, replace the answer-prompt read in every block with
the value at the correct row or the next row cyclically. In table order
excluding copy, the two interventions scored 1 vs 0, 6 vs 2, 4 vs 4 and
5 vs 4. This patch changes the usual sequence attention operation.
Supplying access alone gave little recovery. Replacing the read with
zero reduced each trained copy control from 48 to four. Per-stage logs
include paired token logit changes and margins, prompt state distances,
route distances aligned for reorder, and the gradient of final payload
loss at each stage's prompt. No credit probe updates the model.

High practice loss and no earlier demonstrated reliable dependence leave
underfitting plausible. Constant final answers alone cannot establish
internal collapse. The current margins cover the payload token. Longer
exposure, measured forgetting, replay versus diverse practice, multiple
seeds, full-sequence margins and untouched evaluation remain pending.

## Local reproduction

Use Python 3.12 and torch 2.14.0+cu132 on one approved GPU with an empty
private OUT. Only the reducer output is suitable for the aggregate audit.

```sh
export CUBLAS_WORKSPACE_CONFIG=:4096:8 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 CUDA_CACHE_DISABLE=1
python -B -m unittest sss_integration.test_structured_teaching
python -Bu -m sss_integration.structured_smoke "$OUT" --device cuda
python -BS -m tools.residual.structured_smoke --source "$OUT" --result "$OUT/aggregate.json"
python -BS -m tools.residual.structured_smoke --result "$OUT/aggregate.json"
python -BS -m unittest sss_tests.test_structured_smoke
```

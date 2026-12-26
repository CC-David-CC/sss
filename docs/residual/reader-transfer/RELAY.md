# Can two independently trained readers replace each other?

Development test after [native row supervision](CREDIT.md) and the
[externally scheduled chains](CHAIN.md). The 7311 repeated-practice
reader reused its own answers through eight calls on development
graphs. The 7611 packet reader with row supervision retained 1,143
of 1,152 different single-operation validation groups. Neither result
shows whether the two readers can replace one another on unseen
content. Lock this diagnostic before generating the new tables.

## Substitutions on a shared symbol interface

Freeze 7311 packet taught repeat and new-stream at 12,288, and 7611
packet and sequence baseline and row-supervised at 2,304. Test all
36 ordered pairs including both homogeneous positive candidates,
all ordinary baselines and the new-stream failure. No checkpoint
selection or retraining. Verify state, optimizer counters, model
identity and input checkpoint as in [exchange](EXCHANGE.md). Use the
same learned and software controls on each model. This branch is
separate from qualification of a reader for routing synthesis.

Generate 48 validation tables from structured teaching starting at
index 220008. Reject duplicate topology within this set and against
the one-call 7611 and address screens. Check disjointness against
7311 practice, including the new stream. Use a seeded independent
row permutation for each table. Make a second matched set by cyclically
incrementing every payload, preserving addresses, permutations,
degree, and histograms. The same first-call request now needs a
different answer. Leave all subsequent calls on their original tables.
This new contrast must change the final answer since every operation
is a permutation. Also switch first key, first relation, reorder
the first table and take the first alternate valid path, exactly as
in [the original chains](CHAIN.md). Verify every answer using the two
independent oracles. Exhaust all 12 starting keys and both AB and BA
on 24 table pairs. Keep all six views per group together.

Alternate *models by step*, starting with the first named reader,
independently of which table starts. Use a generated payload followed
by stop, mapped to the next key as before. Both models see the same
input format. No internal states are shared. Missing or invalid
answers fail the execution. Score depths 1, 2, 3, 4 and 8 on all
576 groups per ordered pair per depth. A cache of deterministic
one-call responses may serve all compositions. Report cache cost,
physical and logical calls and total evaluation time separately.

## What would count as replacement?

Require 90% all-step, all-view success for each homogeneous candidate
and each mixed direction at depths two and eight. Require at most
five percentage points lost versus the corresponding first reader
alone at those depths. Independently substitute a failed reader for
just the even calls, then just the odd calls. Include a software
solver, constant, key passthrough and wrong output. Separately feed
the final reader the true intermediate key, cyclically shifted,
fixed deranged or constant key. These final-only interventions cannot
count as successful execution. Require 100% solver and at most 5%
strict in each negative software condition. Require at least five
points over the failed substitutions for an informative positive.
Retain failures even if a reference never works.

Report all-step and final strict, first error, recovery, paired flips
and both-correct including order AB versus BA, held and lost groups
versus the homogeneous start reader. Use 2,000 paired resamples of
24 graph pairs with seed 7610. Show all models regardless of the
primary contrast. The main comparison replaces every even call of
the 7311 repeated model by the 7611 packet row reader, and conversely.
Use two CPU cores and deterministic FP32, batch 16, up to 30 minutes
per model. Record stage-wise location, margin and symbol accuracy.
This tests externally scheduled substitution on a known codebook.
It cannot demonstrate learned control, equivalent internal states,
independent recovery or transfer of an unknown encoding. Keep
per-request caches private.

Use deterministic row permutation seed `relay-1/{index}` with Python
Random. Use the first admissible graph in 100 attempts, dropping any
overlap with either 7611 or the address screens. Reject the run on
any overlap against the full 98,304-row practice stream (regenerate
with `python -BS -m sss.suites.ascii_school.structured_schedule practice.bin`,
digest `6ef2c455201889f6df60d616f7674b8461b8f2a16242cf3e839b362bf25010e6`).
Keep the two changed-payload orders in the one-call census, even
though only the first is needed for execution. Report the original
and recoded first calls separately. A first-step effect on an unseen
payload assignment is distinct from learning an operation order.

## Generate and cache

[Generator and independent path check](../../../sss/suites/ascii_school/reader_relay.py) · [Frozen evaluation](../../../sss_integration/reader_relay.py) · [Graph checks](../../../sss_tests/test_reader_relay.py) · [CPU checks](../../../sss_integration/test_reader_relay.py)

Use the [exchange environment](EXCHANGE.md#run-the-frozen-diagnostic)
with 16 independent examples per batch. Obtain the six checkpoint
hashes from the corresponding [exchange records](paired/read-interventions.json)
and use the same directories. Supply `repeat` and `new` for seed 7311,
otherwise the 7611 cell name. The 4,608 serialized input sequences
in deterministic order have SSS digest
`9fa85162abef97e25cea58ede5871ea68ba40ad1d504eaa805b9726cbc2dae25`.
The cache includes private ordered responses. Never commit it.

```sh
python -BS -m unittest sss_tests.test_reader_relay sss_tests.test_reader_chain
python -B -m unittest sss_integration.test_reader_relay sss_integration.test_reader_exchange
python -Bu -m sss_integration.reader_relay "$ENDPOINT_DIR" "$PRACTICE" "$name" "$SHA256" "$PRIVATE/$name.json"
```

## Combine without additional model calls

[Composition](../../../sss/suites/ascii_school/reader_relay.py) · [Aggregate checks](../../../tools/residual/reader_relay.py)

The generator precomputes each execution in both directions. A failed
symbol or stop prevents further valid keys in the free condition.
Cache lookups for the intervention at the last step always use the
model scheduled for that step. The independent control must use the
same reader for the final call even when earlier readers change.
Each row covers 576 groups and 3,456 times depth logical calls.
The reducer checks all 180 rows, including failures. Paired intervals
use 24 clusters of two directions by 12 keys. A model change at step
two must have no effect on a one-step program.

```sh
python -BS -m tools.residual.reader_relay "$OUT/relay.json" --source "$PRIVATE"
python -BS -m tools.residual.reader_relay "$OUT/relay.json"
```

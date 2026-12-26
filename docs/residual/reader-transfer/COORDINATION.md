# Can a fixed budget preserve whole answers across related requests?

[Earlier result](paired/WRITE-BUDGET.md) on the frozen Repeat reader.
A priority rule using the first answer and request produced 13 more
correct responses than request alone, with interval [−9, 37]. It
solved 11 complete families versus 48. The request-only tiebreak
assigned all eight reruns for a graph pair to one graph. Test whether
coordinating decisions restores consistency, and whether the learned
score still adds anything once coordination is matched.

## Lock

Retain [the full design](WRITE-BUDGET.md), four packet endpoints,
CPU environment, two writes, collision handling, request and state
features, fit on the identical 48 practice families and fixed penalty.
Rebuild every policy from the same predictions without looking at
development outcomes. Freeze a new 96-family development panel at
indices 262008–262103. Apply the erasure panel exclusions with the
same full packed stream, also excluding the erasure panel itself.
Keep the first admissible graph at each index. Check balance, edits,
split disjointness and ordered digests before running a reader.
Require practice input identity with the earlier pilot. No reader
updates, threshold tuning or exposure of protected questions.

Consider a batch of two tables, each with key and relation changes,
two codebooks, two orders and both directions. As before the four
slots per decision are table one key and relation, table two key
and relation. Choose one for each of eight views, exactly 384 of
1,536 calls in total. The scheduler knows which calls share a table
and edit type. This is **batched allocation** with all 32 first
passes available before any second read. It does not test scheduling
on a stream of unrelated arrivals.

## Controls for grouping

All policies use the same tie permutation per table pair and the
same exact budget. Reuse seed 7687. Compute these priorities on the
practice-fitted joint scores before accessing any labels or two-write
outcomes. Use arithmetic means in double precision.

* **Local** uses the original per-call score.
* **Order** averages scores over just the two orderings of each call.
* **Bundle** averages all eight views of each slot and repeats the
  winning slot across the eight decisions. Execute the selected
  calls on their own, then verify them against the counterfactuals.
* **Opposite** moves that entire choice to the other table, keeping
  the chosen edit type fixed. **Random table** uses the same type
  and chooses a table by the original common tie priority.
* **False groups** use the same eight-way averaging after swapping
  slots between the tables for the reversed order only. Undo the
  swaps on the selected calls. Each group now mixes two unrelated
  tables but keeps the same edit type across all eight views.
  Report any changes in total type counts compared with Bundle.
* **Request** fits the earlier header-only rule. Also compare
  relation first, key first, local random priority, and **wrong**
  using the true bundle choice and offsetting the second write.
  For independent random priorities sample a fresh permutation for
  each of the 384 decisions in allocation order with Random(7691).
* Include ordinary, full recomputation, one and two writes. Give
  hindsight bounds for answer count by selecting the best gain
  per decision or best summed gain per bundle. These two controls
  alone may consult outcomes. They give no bound on strict accuracy.

Report decisions that disagree across order pairs, the number of
distinct winning slots per graph pair, edit counts, both correct,
flips, margin, lost, gained and retained strict families and answers.
For each comparison use 2,000 paired draws of 48 table pairs with
replacement from Random(7692), indices 49 and 1,949. Show practice
accuracy, execution time and scoring overhead. Hold reader, practice
and fitted rule fixed in the bootstrap. Cap each run at 60 minutes
and 4 MB of aggregate output.

## Decisions on Repeat

Require the same input, reader and budget checks as before. Require
the selected outputs to match the corresponding counterfactual
answers and stops exactly. Failed controls or missing arms prevent
a lead. Report all three other readers separately.

1. Test coordination on complete families. Bundle must add at least
   five strict families with positive lower limits over Local and
   False groups. Against Local also require a lower limit of at least
   −32 answers. Report the tradeoff even if the consistency test fails.
2. Separately test learned prioritization on individual correct
   answers. Require gains of at least 16 and positive lower limits
   against Request, Opposite, Random table and Wrong, with no
   decrease in strict count from Request. If even the best bundled
   allocation cannot add 16 over Request, report inadequate headroom.

Neither test establishes spontaneous coordination inside the learner.
The scheduler gets grouping information and sees a structured batch.
These are exploratory leads after inspecting a previous panel.

## Panel lock and execution

The practice family and input digests match the earlier allocation
study exactly. The new 96-family panel passed full-stream exclusion.
The panel fingerprint is
`5a6d56c58df50d24e3de5bb920680bff72e40caabea6d1e067863cce21ed395c`.
Its 1,536 ordered calls have digest
`b88196aab6a0219d9e37074c75cb7202849ed33bc7b53c85fcfb9485d12136e4`.

[Panel and allocation](../../../sss/suites/ascii_school/reader_coordination.py) ·
[Oracle](../../../sss/suites/ascii_school/reader_crossing.py) ·
[Selection tests](../../../sss_tests/test_reader_coordination.py) ·
[Execution](../../../sss_integration/reader_coordination.py) ·
[Paired checks](../../../sss_integration/test_reader_coordination.py)

Use the [same four endpoints](WRITE-BUDGET.md#local-reproduction)
and packed practice file with an empty output directory.

```sh
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
python -BS -m unittest sss_tests.test_reader_coordination
python -B -m unittest sss_integration.test_reader_coordination
python -Bu -m sss_integration.reader_coordination "$ROOT" "$PACKED" "$OUT/$seed-$cell-$mode.json" "$seed" "$cell" "$mode" "$SHA256"
```

## Aggregate audit

The [audit](../../../tools/residual/reader_coordination.py) checks
each endpoint against the original reader and the exact practice
summary against the [earlier allocation](paired/budget1.json).
It checks slot counts, order consistency, paired turnover and
hindsight limits. The two decisions can differ. The [tests](../../../sss_tests/test_reader_coordination_audit.py)
include passing, failing and incomplete comparisons. Only the
primary reader can support a lead. Recomputing the intervals and
checking exact symbol agreement require the execution above.

```sh
python -BS -m unittest sss_tests.test_reader_coordination_audit
python -BS -m tools.residual.reader_coordination "$RESULT" --source "$OUT"
python -BS -m tools.residual.reader_coordination "$RESULT"
```

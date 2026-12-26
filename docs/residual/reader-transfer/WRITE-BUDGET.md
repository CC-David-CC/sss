# When should a reader rewrite a second record?

On [the two-address test](paired/RETARGET.md), Repeat got both
answers right on 192/192 key pairs after one write, versus 31/192
relation pairs. A second relevant write solved both. This suggests
a simple rule based on the requests. Test whether the reader's
**state after one write** helps decide *which* calls to revisit
at a fixed budget. In particular, a second write might have little
value when the answer is already right or cannot be repaired.

## Freeze the reader and divide the data

Keep the four 30,451,712-weight packet readers from the two-address
study, including Row and the two failed controls. No model updates.
Fit only a small allocation rule on 48 new practice families. Evaluate
once on 96 different development families. Keep assessment outcomes
out of the rule. No protected data or changes to the previous tests.

Use [the structured generator](../../../sss/suites/ascii_school/structured_teaching.py)
on practice indices 256008–256055 and validation 258000–258095.
Reject graph collisions including edited topologies, using the
[compensation exclusions](../../../sss/suites/ascii_school/reader_compensation.py)
plus its new panel, the relay and second fanout panels. Use the first
valid attempt in 0–99. Check disjointness against the full packed
98,304-example practice stream separately before running. Maintain
balanced payload, relation and placement for original questions.
Use the [crossed codebooks and paired requests](../../../sss/suites/ascii_school/reader_crossing.py)
at the same indices. Every graph has 16 cases across key versus
relation change, two orders, two codebooks and both directions.

## Exactly one extra write in four

Use the previous helper to predict both addresses, including
collision handling. The first write always recomputes the selected
current record using the requested header. The second adds the
predicted previous record. Require actual generated symbols and stops.
Cache both outcomes privately to grade counterfactual policies. Also
run the primary policy separately on development data with the
budget enforced before seeing any two-write result. Only the chosen
calls receive a second pass. Reuse the first-pass decisions and
generate both writes again for the selected calls. Hence the
*final state* uses five refreshed addresses per four calls and
the implementation computes **six** writes including the repeat.
All fixed-budget policies pay for four initial calls and one rerun.
Report measured times separately from simulated assignment scores.

Match corresponding calls on consecutive pairs of graphs. For
fixed order, codebook and direction, one allocation set contains
one key change and one relation change on each graph, in graph-major
order. Choose exactly one of these four. For ties, use a single
permutation of the four slots per graph pair from Random(7687)
in pair order, resetting at each split. Use the same tiebreaker
across views, policies and readers, moving priority with the state
in the swapped control as specified below. No other feature of the graph
pair, query labels or correct answers enters the chooser.

## What can be learned from practice?

For each reader separately the fitted target is the signed gain
in correct generated answers from a second write on practice,
in {−1, 0, 1}. Fit deterministic ridge regression with a free
intercept and unit penalty on each other coefficient, using
unstandardized features in float64. Include a header bit for a
relation change. From the first answer logits use the top-two gap
divided by 10, maximum softmax probability and softmax entropy
divided by log(32). Use their three products with the header bit.
The primary is this full specification. No feature selection,
tuning, confidence filtering or fitting on validation.

Compare identically budgeted policies using the following scores.

* Request alone uses the fitted intercept and bit from a new fit.
  Also give hard relation-first and its reversal, key-first.
* State alone fits the three state features without the bit.
  Low confidence chooses the smallest gap directly.
* Swapped state exchanges the three state features between graphs
  within edit type before scoring with the primary fit. Keep the
  correct request type and recompute products. It preserves the
  mix and number of allocated edits exactly.
* Random uses only the tiebreaker. Best and worst use actual signed
  gains as positive and negative capacity bounds during scoring only.
* A wrong-write control uses the primary allocation with the second
  address offset exactly as in the previous experiment. Report
  always one and always two separately with their different costs.

## Decisions

Primary on Repeat is the correct answer count out of 1,536 with
the full rule minus each of request-only and swapped state. Require
at least 16 extra correct answers and positive lower 95% limits
against **both**, plus the same advantages over wrong writes and
random. Require all-two, ordinary and full recomputation to solve
at least 87/96 complete families, scan all 96 and blind, constant,
shifted and own answers at most four each. Require the realized
budgeted outputs to agree exactly with choosing between the two
counterfactual outputs. If the best possible policy cannot gain
16 over the better of the two primary controls, report insufficient
headroom. A failed control or a floor prevents a mechanism claim.
Show the same measures for all readers without promoting secondary
results. The four readers have different practice histories.

Report practice fit, squared gain error, predicted and realized
mean gain, allocated relation count, gains, losses and strict
families, true margins, both correct and flips for each paired
edit, order invariance and residual errors. Also report results
conditional on the observed sign of a second write's benefit.
Use 2,000 paired bootstrap draws of the 48 graph pairs from
Random(7688), keeping all policies, outputs and views together.
Give sorted indices 49 and 1,949. They condition on the fitted
rule and reader. This exploratory comparison tests externally
scheduled work. It does not show that the reader can decide when
to halt an unrestricted computation.

Use deterministic CPU FP32 PyTorch 2.7.1+cu118 for reader inference,
two threads and batch eight, preserving quartets for counterfactual
generation. Check both model and checkpoint hashes before and after.
Allow at most 60 minutes and 4 MB aggregate per reader. No extension
on disappointing results. Retain all failed cells.

## Panel check before any 30M inference

The first candidate failed the full-stream exclusion. Two of 48
allocation practice graphs and ten of 96 validation graphs shared
a topology with the 98,304-example changing stream. No model saw
that candidate in this study. Apply the full exclusion *during*
generation, taking the first legal attempt at each unchanged index,
then scan the packed practice stream again. No overlap remained.
Use [the original packed stream](../structured-teaching/delayed/README.md#local-replay)
with digest
`6ef2c455201889f6df60d616f7674b8461b8f2a16242cf3e839b362bf25010e6`.

| Split | Family fingerprint | Digest of ordered case inputs |
|---|---|---|
| Practice | `cdcd4fdcce71cbbd1fc6ae9bc60c7216f6efde7699b51893ec0d68ab086198f4` | `88e711c48b7c78237ea0942b93faeeb55f6e08871f614e25d9031b9badb6f14d` |
| Validation | `fbde9cba2fe9eb251d5abc532fdb5c01e3b8ca7bcbd5d5a0f06047e6ff1b9fbc` | `c95d633d2c8d8a54a18f4701b71865da4a2175f2c30ad4707670002c68ef0750` |

[Generator and allocation](../../../sss/suites/ascii_school/reader_budget.py) ·
[Split and tie checks](../../../sss_tests/test_reader_budget.py) ·
[State and request policies](../../../sss_integration/reader_budget.py) ·
[Selected rerun checks](../../../sss_integration/test_reader_budget.py)

The selected rerun caches donor payload projections during the
ordinary location forward. It then recomputes exactly two writes
for each selected call. It must reproduce both output symbols from
the all-two counterfactual for those calls. Swapped state preserves
the chosen request type except where tied scores span types.
Report such ties and use the *same* permutation of the tiebreaker
as of the swapped states so that type counts stay exactly paired.

## Local reproduction

Start with generator `d745e63` and [runner](../../../sss_integration/reader_budget_run.py)
`b3cb9a8`. Use [the four checkpoint arguments](REFRESH.md#reproduction)
with an empty output directory. Set `PACKED` to the verified stream
above. Run the inference command once per reader. Then run the
[audit](../../../tools/residual/reader_budget.py) once with all four
results and again on the aggregate alone.

```sh
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
python -BS -m unittest sss_tests.test_reader_budget
python -B -m unittest sss_integration.test_reader_budget
python -Bu -m sss_integration.reader_budget_run "$ROOT" "$PACKED" "$OUT/$seed-$cell-$mode.json" "$seed" "$cell" "$mode" "$SHA256"
python -BS -m tools.residual.reader_budget "$OUT/budget1.json" --source "$OUT"
python -BS -m tools.residual.reader_budget "$OUT/budget1.json"
```

The audit checks gains against realized answer changes, matched
allocations, bootstrap decisions and the independent controls.
It cannot reproduce logits or refit the rule from aggregate data.

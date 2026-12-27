# Can a second example correct a bad first one?

David (CC-David-CC) asked whether adding more demonstrations helps.
[With a single clean demonstration](CONTEXT-CHOICE.md) the two-rule
procedure selected the right instruction in every same-table history.
The final answers still depended on the reader. Here the first
demonstration can be misleading. We ask what changes when additional
examples have independent errors or repeat a shared mistake.

This is an exploratory protocol fixed before the new measurements.
We reuse the three frozen isolated readers, all 48 development tables,
both demonstration panels and the ordered seven examples in each history
from [the clean procedure](choice-rtx-12288/README.md). No additional
training, weight changes, stopping based on results, blind tests or
checkpoint selection. The external procedure knows both possible rules.
Its results cannot establish that [the model by itself](CONTEXT-CUES.md)
can interpret a sequence of demonstrations.

## What changes?

Keep the same final question and its hidden instruction. Replace a
faulty demonstration's displayed answer with the answer for the
**opposite** instruction on that demonstration's key. Both answers
are valid entries. Neither is a possible answer to the final question.
The target, order, example keys and table remain untouched except in
the explicit repeat control. An error makes a plausible competing claim.

|Condition|Questions displayed|How often is a displayed answer wrong?|
|---|---|---|
|Clean|Distinct examples|Never|
|Independent|Distinct examples|One chance in five at each position independently|
|Common|Distinct examples|One chance in five that every position is wrong together|
|Repeat|Copies of the first example|One chance in five that the first answer, copied throughout, is wrong|

One in five is a deliberately chosen stress test. It is not an estimate
of real error rates. We align corruption positions across U, V and W
within a table. For example, a fault at position three changes the third
answer in each of those histories according to its own key and rule.
The three histories are paired counterfactuals. They are never three
independent draws of the corruption. The clean comparisons between U, V
and W need not all survive individual label changes.

For independent noise we enumerate all 128 seven-bit masks. A mask
with k errors has integer weight 4^(7−k) out of 5^7 = 78,125. Use the
same mask at every length from zero through seven. Unseen bits have
no effect and summing their weights gives the exact shorter-prefix
distribution. The common and repeat conditions instead use just the
all-clean and all-faulty masks with weights 62,500 and 15,625.
A mask contributes probability mass. It does not create a new table.

## How is the answer selected?

For each displayed answer obtain its log probability under B minus
its log probability under A. Use only the displayed symbol for each
decision. Compare two fixed procedures on identical evidence.

1. **Sum** adds the signed differences as in the clean experiment.
2. **Vote** adds their signs. Each example gets one vote, with an exact
   tie casting no vote.

Each procedure selects B only for a positive total. A tied total
selects A. The frozen reader receives the selected instruction and
generates an answer and a stop greedily. It receives no expected final
answer. The choice logic receives no correctness feedback, flip
indicator, failure rate or hidden instruction.

Since the reader answers each question independently we can cache
the scores for both possible displays and both possible final outputs
for each question before combining them. The probe must reproduce
the original sum's **clean** results at all eight lengths exactly,
including signed margins, individual and joint counts, transitions,
stops and ties. We pin the [clean control files](choice-rtx-12288)
by SHA-256 at commit `f08352f` and check the training receipts,
checkpoint, model, optimizer step and random state. Per seed this
uses 8,064 score queries and 576 two-pass answer generations, or
9,216 forward sequences. Evaluator times include the exact enumeration
and cannot measure deployment latency.

## How will we judge the result?

Primary comparison per seed and panel is seven versus one on **sum**
under independent errors, with common errors as the matched comparison.
Count the expected number of table triples for which all three answers
and their stops are correct. Report paired gains and losses against one
and the prior length. Secondary readings cover all 0–7 lengths, correct
instruction, ties, individual answers, both rule and answer, the repeat
control and the vote comparator. Compare only complete paired data.
Report each seed before pooling. Repeated masks, shared tables and
24 reciprocal pairs in the other-table panel do not add independent
replications.

- Seven helped if it recovered more complete triples than it lost.
  A clean or shared gain of the same size would weaken an explanation
  based on independent evidence.
- A repeat cannot change the decision. Repeating one signed difference
  scales the total without changing its sign. Any change is an error.
- A perfect unit voter under independent noise can solve a whole triple
  only with a strict majority of clean examples. A tie picks A for all
  histories and necessarily misses at least one. That reference can lose
  ground on even lengths. It describes the scoring rule, not a measured
  model or a general bound.
- More demonstrations cost work. A live uncached procedure evaluates
  200 × (n + 1) positions per target. Compare solved triples per million
  processed positions separately from maximum success.

## Reproduction

Run the tests from the SSS root. The first test needs only the standard
library. The second runs a tiny CPU fixture and authenticates the three
published clean inputs without accessing any checkpoint.

```sh
python -S -m unittest sss_tests.test_reader_context_noise
OMP_NUM_THREADS=1 python -B -m unittest sss_integration.test_reader_context_noise
```

With the original RTX 3070 environment and a separate allocation, use
the [isolated parent for each seed](CONTEXT-CHOICE.md) once, in order
7612, 7613, 7614. Use a new private output directory, no parallel use
and a 180-second cap per check including preflight. Inspect 7612 before
continuing. Retain private model files and caches outside the repository.
Only summary counts and identity checks leave the evaluation environment.

```sh
export OMP_NUM_THREADS=1 CUBLAS_WORKSPACE_CONFIG=:4096:8
python -Bu -m sss_integration.reader_context_noise "$checkpoint" "$out/7612.json" --seed 7612
```

[Scoring and weights](../../../../../sss/suites/ascii_school/reader_context_noise.py) ·
[Probe](../../../../../sss_integration/reader_context_noise.py) ·
[Arithmetic checks](../../../../../sss_tests/test_reader_context_noise.py) ·
[CPU replay](../../../../../sss_integration/test_reader_context_noise.py)

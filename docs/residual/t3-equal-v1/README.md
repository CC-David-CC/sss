# Can the model tell when one character changes the answer?

**All nine 30.48M checkpoints failed all 12 groups.** One model answered
“no” on all 48 questions. That earned 24 individual passes. Counting
an entire group requires the model to get both the equal and unequal
cases right. A constant answer can never pass a group.

[Level catalog](../../ASCII-LEVELS.md) · [Shared scorer](../../../sss/evidence_controls.py) ·
[Generator and controls](../../../sss/suites/ascii_school/equality_controls.py) ·
[Model adapter](../../../sss_integration/equality_controls.py) ·
[Tests](../../../sss_tests/test_evidence_controls.py) ·
[Adapter tests](../../../sss_integration/test_dnpa_equality_controls.py) ·
[Audit](../../../tools/residual/audit_equality_controls.py) ·
[Summary](summary.json) · [Per-pass aggregates](curves.jsonl)

## Design

This Level 1 development diagnostic extends the equality skill. Level 0
remains frozen. No blind data, training, model selection or tuning entered
this run. We fixed the panel design, endpoints, whole-group score and
expected control directions before running the models. A failed control
invalidates interpretation. No score here qualifies a model.

Generate strings A and B of length six that differ at one position.
Use two families per position, with disjoint strings for practice and
development. Ask about AA, AB, BB and BA separately, with no answers in
the model input. Adjacent comparisons around this cycle change one symbol
and require a different answer. The two diagonals change both copies of
that symbol and preserve the answer. Count a **flip** when the complete
response changes, and **both correct** when both responses match their
own targets. There are 48 answer-changing pairs and 24 answer-preserving
pairs. They share inputs, so the 12 families are the scoring units.

The shared scorer accepts aligned whole answers from any adapter. It
checks the intervention labels against targets, rejects missing evidence
and includes the stop in the answer. Its integration test cross-checks
the [structured sequence and packet scorer](../structured-teaching/README.md)
on the same synthetic outputs, including wrong answers and missed stops.

## Controls

| Responder | Exact /48 | Groups /12 | Required flips /48 | Spurious flips /24 |
|---|---:|---:|---:|---:|
| Direct equality check | 48 | 12 | 48 | 0 |
| Table fitted on practice mismatch positions | 48 | 12 | 48 | 0 |
| Always yes | 24 | 0 | 0 | 0 |
| First string only | 24 | 0 | 24 | 24 |
| Right string from the next family | 24 | 0 | 0 | 0 |
| Opposite of the correct answer | 0 | 0 | 48 | 0 |

Both positive controls have privileged access to the comparison. They
validate the test. The table learns a mapping from mismatch positions
to answers. A neural learner must discover the comparison from tokens.
The inverted responder shows why counting flips alone rewards a system
that is wrong on every question. Rotating the second string always makes
the two strings different in this panel, so that control reduces to
always saying no.

## Round 16 results

The [K1 and K3](../t3-lookup-v1/README.md) and [K2](../t3-k2/README.md)
models use the same three forward passes through a shared stack.
K counts the final passes included in backpropagation during training.
We checked the nine saved model identities and ran each once on this
panel in CPU FP32. Each reply uses greedy generation for up to four
tokens, scored through the first end-of-turn marker. Other includes
incomplete and invalid replies. Constant counts groups in which all four
replies were identical, including identical failures.

| Seed | K | Yes | No | Other | Exact /48 | Groups /12 | Constant /12 | Required flips /48 | Spurious flips /24 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5211 | 1 | 0 | 0 | 48 | 0 | 0 | 12 | 0 | 0 |
| 5211 | 2 | 0 | 0 | 48 | 0 | 0 | 12 | 0 | 0 |
| 5211 | 3 | 1 | 47 | 0 | 25 | 0 | 11 | 2 | 1 |
| 5212 | 1 | 0 | 13 | 35 | 7 | 0 | 6 | 13 | 11 |
| 5212 | 2 | 0 | 22 | 26 | 11 | 0 | 5 | 14 | 10 |
| 5212 | 3 | 0 | 48 | 0 | 24 | 0 | 12 | 0 | 0 |
| 5213 | 1 | 0 | 0 | 48 | 0 | 0 | 8 | 12 | 7 |
| 5213 | 2 | 0 | 20 | 28 | 9 | 0 | 8 | 8 | 6 |
| 5213 | 3 | 40 | 8 | 0 | 24 | 0 | 10 | 4 | 4 |

At each pass we projected the last prompt position through the model's
output head. We kept the unrestricted first-token choice, the signed
y-versus-n margin, and the root mean square distance between unit-normalized
states. We checked that replacing the changed input token reproduces the
paired prompt exactly, and replacing an unchanged token leaves the prompt
intact. These input checks use the same batch and give no extra samples.

For seed 5212 at K3 the root mean square distances on answer-changing
pairs were 0.0292, 0.0246 and 0.0249 across passes. Every first choice
was n. Some input information therefore reached the last position.
Whether it encoded the equality rule remains unresolved. Other checkpoints
failed even to produce a valid reply. An endpoint alone cannot show that
a previously learned skill was lost, or distinguish a failure to learn
from a failure to use what was learned. The two edit types also differ
in number of changed symbols, so distances alone cannot rank sensitivity.

## Related controls

The optional comparison rechecks two **separate** prior studies. In
[v12](../dnpa-v12/README.md) the specialist with sharing disabled was
correct on both sides of 2,304/2,304 irrelevant pairs and 0/2,304
necessary pairs. Always sharing and the early-open exact and STE runs
were correct on both sides of all pairs of both kinds. This shows the
task can distinguish access to necessary evidence. It leaves the value
of selective access open.

On free lookup at pass three, key changes flipped 39, 10 and 11 of 54
answers for K1, K2 and K3. Reordering flipped 50, 33 and 37. No key pair
had two correct answers. These results span three seeds on the same
18 tables. Keep their counts separate from equality and from the newer
30.45M packet and sequence teaching experiment.

## Local reproduction

The public audit checks the panel, scoring controls, endpoint identities
and saved aggregates. The level audit also verifies the published file
digests. The neural integration tests use CPU PyTorch.

```sh
python -BS -m tools.residual.audit_equality_controls --compare-controls
python -BS -m tools.residual.audit_levels
python -BS -m unittest sss_tests.test_evidence_controls
python -B -m unittest sss_integration.test_dnpa_equality_controls
```

For model replay use a verified read-only round 16 copy with its matching
.sha256 file, one seed and K at a time. The public files contain aggregates
and digests. Weights stay private.

```sh
python -B -m sss_integration.equality_controls "$COPY/slot0.pt" --seed "$seed" --k "$k"
```

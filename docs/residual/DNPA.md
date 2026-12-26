# DNPA lookup pilot

This is a separate development pilot. It does not replace the verified
[30.48M round-3072 study](dense3072/README.md), alter its promotion rules, or
use its blind evaluation. The controller verified publication through `76d2ee5`.

## Packet-credit correctness fixtures

The [boundary helper](../../sss_integration/dnpa_credit.py) binds each packet
to an immutable, ordered manifest of consumer IDs. It rejects missing,
duplicate and unexpected IDs, disconnected gradients and invalid values. For
a shared downstream loss, independent detached packet copies expose each
consumer's contribution; the helper sums them once in manifest order. A zero
sum can be a valid cancellation, not evidence that a consumer was absent.

On the authorized research host, the [fixture tests](../../sss_integration/test_dnpa_credit.py)
matched the summed credit to full backward propagation and finite differences,
checked reversed input order and opposite cancellation, and rejected missing,
duplicate and unexpected consumer IDs. These are correctness fixtures only.
They do **not** complete DPI-01 or DPI-05: those require held-out predicted
credit comparisons with zero and a training-mean baseline; DPI-05 also requires
the shared-consumer case.

## Deterministic lookup data

The separate [exercise generator](../../sss/suites/ascii_school/dnpa_lookup.py)
creates directed facts, one-, two- and three-hop queries, configurable outgoing
fan-out and distractor facts. An independent parser traverses the fact table
and verifies each answer. Practice, validation and held-out use different RNG
namespaces; a fixture checks both prompt and fact-table digest separation. This
is a synthetic structured lookup task, not a result on the original 21-skill
suite. The existing blind material remains outside this pilot.

```sh
python -B -m unittest sss_integration.test_dnpa_credit sss_tests.test_dnpa_lookup
```

## Synchronous packet pilot

[Evidence index and reproduction commands](DNPA-EVIDENCE.md)
[Route learning and depth transfer](dnpa-v3/README.md)

The packet student predicts five ASCII School tokens, including the end of
turn, from structured inputs. It has 3,065,152 parameters plus 82,560 in
online credit predictors. The first selector explicitly follows the oracle
path. Its scores measure how well the decoder copies a retrieved value.
The learned selector uses a hard forward choice and a straight-through
softmax derivative. Its gradient is a surrogate.

Both queries read the same value table. A query reads its final row with
weight one and earlier rows with weight 0.1 each. Each consumer has its own
detached copy. The mean over two consumer losses gives each derivative weight
one half. The producer receives one vector-Jacobian product. Every arm
collects the exact downstream derivatives first and fits the same shadow
predictors on practice only. This is a synchronous learning ablation.
The command-line name `conditioned` denotes a value MLP multiplied by read
weights. This is route gating. It does not test a query, consumer or state
encoder, or an update that finishes before downstream backpropagation.

[Jaderberg et al., appendix C.1](https://arxiv.org/pdf/1608.05343#page=13)
attribute some poor synthetic-gradient results to underfitting and discuss
conditioning on labels. [Czarnecki et al., §7](https://proceedings.mlr.press/v70/czarnecki17a/czarnecki17a.pdf#page=8)
show why changes in learning dynamics need separate investigation from
ordinary regularization. Our first comparison measures fit and retention.
A smaller generalization gap alone cannot establish improved learning.

# DNPA lookup pilot

This is a separate development pilot. It does not replace the verified
[30.48M round-3072 study](dense3072/README.md), alter its promotion rules, or
use its blind evaluation. Results are local pending the controller's review.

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

The next required evidence is a fixed-route training curve with matched exact
and synthetic boundary credit, plus held-out prediction quality against zero
and a training-only mean. The predictor, routing and evaluation contracts must
remain explicit; no candidate qualifies for promotion from these fixtures.

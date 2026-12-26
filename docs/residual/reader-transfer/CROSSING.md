# Can one reader use a different request's memory?

[Whole-reader substitution](paired/RELAY.md) succeeded through a
known symbol code. [One internal read](paired/BINDING.md) rarely
transferred a changed answer. Test reuse of the stored values across
**all eight blocks** while keeping the recipient's addressing computation.
A hybrid must return an answer different from the correct answer of
either input. This is a frozen diagnostic of 30M readers.

## Four inputs and a missing combination

Use the same six models, all 48 validation families and checkpoint
verification from [binding](BINDING.md). For each family use its
original request A and separately the key or relation edit B.
Make two tables 0 and 1 with identical rows except for a permutation
of every payload symbol. Draw the first derangement from repeated
Python Random samples of range(12) seeded by
`crossing-1/{index}`, index starting at zero, once per family.
Use both original order and its existing order edit. Preserve the
endpoint frequencies, length, degree and number of occurrences of
every symbol. Use no training, selection by hybrid outcome, protected
evaluation or additional teacher signals.

Run the quartet A0, B0, A1, B1 in both directions. For A0 take
values from B1. Score against the scan answer for A1. Do the
symmetric intervention for all four. A0 and B1 need not differ from
each other. A1 necessarily differs from both. An individual hybrid
may access only its own prefix and the indicated donor's record
values. The other examples in the batch are independent. Require
equivalence to evaluation with just the diagonal pair. Never supply
the target, support, decoder decision or a donor prompt state.

## Interventions

Recompute every answer and stop read on each forward. Preserve
queries, keys and the full recipient history of earlier patched reads.
Compute prefix states on the original inputs. Apply substitutions
only to values in the prompt and generated token's attention over
records. Keep header and answer-token values local on the sequence
model. Use each reader's native attention denominator. For the packet
model each address token precedes the payload and cannot access
another record. A donor with the same request and changed payload
should therefore exactly reproduce the corresponding free answer.

| Condition | Values for A0 | Target |
|---|---|---|
| Free and reconstructed sham | A0 | A0 |
| Same request | A1 | A1 |
| Crossed request | B1 | A1 |
| Request only | B0 | A0 |
| Offset | B1 moved one record cyclically | A1 |
| Block four only | B1 at four, A0 elsewhere | A1 |

Offset rotates full records for a sequence model. Use bitwise free
generation checks on sham, packet same-request and independent
execution tests on both architectures. Score the recombined answer,
stop, margins, agreement with either source and both-correct and
flip counts on key, relation, payload and order pairs. Include
a scan solver, both source-copy rules, blind, constant and shifted
controls. Shift the solver one family, keep all other axes fixed.
A coincidental target hit is still an answer hit when a failed source
gave the same prediction. Report the intersection with
correct free sources separately.

## Decisions

Require all 16 answers through stop per family. Report every model.
Eligibility requires at least 44/48 free and same-request families,
solver 48, source-copy, constant, blind and shifted at most two.
Require at least 44/48 crossed, at least 44/48 request-only and
a five-point advantage with positive lower limit over offset to
call the values reusable under this intervention. Independently
compare crossed to block four and same request to crossed with
the same paired criterion. Use 2,000 family draws as in binding.
A request-only loss means the donor request can interfere even
without a changed code. An offset success weakens a record-specific
interpretation. No architecture, independent seed or latency claim.

Run deterministic CPU FP32, batch eight, two threads, 45 minutes
and 4 MB aggregate per reader. Use the same deployment of PyTorch
as binding. Report elapsed separately from any cached scoring.

## Reproduction

Use revision `1ae8464`, PyTorch 2.7.1+cu118. Run once for each of
the six [binding checkpoints](paired/BINDING.md). The cross time
includes an extra independent replay of both diagonal pairs of the
original-order key quartet in every family. The replay checks
generated symbols and stops exactly, and first logits within 2e-4
absolute and 2e-5 relative error. Each row scores 768 calls,
192 pairs per request edit, 384 payload pairs and 384 order pairs.
The request-only and sham controls are judged on unchanged targets.
Source agreement compares actual outputs. Source correctness requires
both free diagonal answers to match their respective scan results.

[Generator](../../../sss/suites/ascii_school/reader_crossing.py) ·
[Intervention](../../../sss_integration/reader_crossing.py) ·
[Independent attention test](../../../sss_integration/test_reader_crossing.py) ·
[Audit](../../../tools/residual/reader_crossing.py) ·
[Count checks](../../../sss_tests/test_reader_crossing.py)

```sh
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
python -B -m unittest sss_integration.test_reader_crossing sss_integration.test_reader_binding sss_integration.test_reader_windows
python -BS -m unittest sss_tests.test_reader_crossing sss_tests.test_reader_binding sss_tests.test_reader_windows
python -Bu -m sss_integration.reader_crossing "$ROOT" "$OUT/$seed-$cell-$mode.json" "$seed" "$cell" "$mode" "$SHA256"
python -BS -m tools.residual.reader_crossing "$OUT/summary.json" --source "$OUT"
```

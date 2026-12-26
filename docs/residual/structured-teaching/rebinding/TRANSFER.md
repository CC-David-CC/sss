# Can record shuffling after practice fit transfer to new operations?

An interim reading of the 7310 answer-only order fork at 325,632
gave 48/48 complete development families. The corresponding original
replay got zero. At registration the taught order run and both binding
and joint runs had yet to start. Preserve the [original factorial](PROTOCOL.md)
and its decisions. Compare **all eight** 344,064 endpoints, even if
the interim rise reverses. These are two histories from one shared
initialization. Neither seeds nor architectures have been replicated
in this intervention.

## Frozen single reads

Register a separate 96-family evaluation split for this comparison.
Use validation indices 252000–252095 from
[structured teaching](../../../../sss/suites/ascii_school/structured_teaching.py).
Reserve four full placement blocks. Exclude the topologies of every
practice and validation example from the two histories, including
their edited versions, and the recovery and two-address panels.
Practice transformations preserve graph topology. Take the first
valid attempt in 0–99 with all edited topologies disjoint from the
exclusions and preceding families. Require balanced original values,
support positions and relations. Freeze the digest before model use.
No access to the protected bank. No training or selection using these
outcomes.

Verify the full eight-arm aggregate and archive receipts. Pin
the source design, model, optimizer counters, checksum and 344,064
cursor. Score each on all 96 families in the original fork order,
using the unassisted final generation with stop. Score key, relation,
needed fact, order, renamed IDs, irrelevant evidence and alternate
path with the original grader. Require all eight views. Include
stage-wise logits, location and answer behavior, correct and wrong
location patches and input controls. Give margins, paired both-correct,
flips and invariance, correct on originals but failed edits, fit on
the prior practice reading and elapsed seconds. Never count direct
payload extraction as an answer.

Primary contrast is order minus replay separately for each history.
Require 87/96 strict and at least five more than replay with positive
lower bound in both histories. Require the exact solver to pass all
groups and blind, constant, permutation and dynamic wrong to score
at most four each. Use the prior successful 7311 repeat and new-stream
failure as external learned task checks only. Report lost and gained
families, and 2,000 paired whole-family draws with seed 7682. Apply
the same contrasts to binding and joint versus replay as exploratory
tests. This comparison tests transfer of the changed practice stream.
It cannot attribute late learning to elapsed training alone.

## Reuse a generated result

Take the first and second 48-family blocks separately for the
[external composition test](../../reader-transfer/CHAIN.md).
Use every key, both relations and both row orders per table.
Compare both program directions at depths 1, 2, 3, 4 and 8 and retain
the earlier protocol's entire panel of causal and nuisance edits.
Use all 576 groups per block and depth. Check software execution,
input-blind, dynamic wrong, constant, forced correct, shifted,
deranged, constant intermediate, helper and native bridges. Measure
strict correctness through **every** call, first errors, final-only
successes and matched order changes. Require at least 519 strict
paths per block at depth eight and a five-point advantage over
wrong-key controls in each block for reusable execution. Only
interpret reuse after passing the one-hop controls. This is a fixed
software program. The learner need not know which program to run.

Run the original PyTorch environment with deterministic FP32 on
one GPU, inference only and one endpoint at a time. Time loading,
assessment and composition separately. Bound each assessment by
15 minutes and 5 MB of aggregate output. Use memory streams and
preserve archive seals. Verify model identity before and after.
Report failed or unavailable cells. Keep the unchanged post-fit
histories independent.

[Generator](../../../../sss/suites/ascii_school/structured_rebinding_transfer.py) ·
[Overlap, balance and oracle tests](../../../../sss_tests/test_structured_rebinding_transfer.py)

Panel SHA-256 `5297f7842d396c23c6673fa6c370a525bf5c0c25f8a031a54ef98785d3512315`.
Check with `python -BS -m unittest sss_tests.test_structured_rebinding_transfer`.
In order, the two sets of 2,304 calls have digests
`1171141ff2236a1eadebeb53be45a27af59b03ecd261f31b727f07a577e5fd2e`
and `805b66a84fa6ce4b0b6cd34be799077ddd155b1ec3f6d5dc8ada0e810a381eb6`.
For the one-hop diagnostic the existing observer computes answer-loss
gradients with respect to intermediate states after the free forward.
This measures credit response only. No update, stored parameter
gradient or feedback into predictions is permitted.

## Frozen execution

[Runner](../../../../sss_integration/structured_rebinding_transfer.py) ·
[Sealed restore and end-to-end tests](../../../../sss_integration/test_structured_rebinding_transfer.py) ·
[Shared readout](../../../../sss_integration/reader_chain.py)

Use the [fork environment](PROTOCOL.md#execution), the verified
eight-run aggregate and its digest. Supply a read-only checkpoint
stream per invocation. Each private output contains transient
whole-family outcomes for paired scoring. Export only the reduced
aggregate. The one-hop measurement uses batches of eight. The
composition pass uses the same batch size with the fixed answer
token to key conversion from the original composition protocol.

```sh
python -B -m unittest sss_integration.test_structured_rebinding_transfer sss_integration.test_reader_chain
python -Bu -m sss_integration.structured_rebinding_transfer "$FORKS" "$DIGEST" "$branch" "$arm" "$OUT/$branch-$arm.json" --source-fd 8
```

## Aggregate audit

[Reducer](../../../../tools/residual/structured_rebinding_transfer.py) ·
[Execution accounting](../../../../tools/residual/reader_chain.py) ·
[Paired tests](../../../../sss_tests/test_structured_rebinding_transfer.py)

The reducer verifies all eight identities against the complete
fork report, removes the individual outcome arrays and checks
turnover. Verify the aggregate independently with the last command.
The `reuse` field is per endpoint and requires working single-call
controls and both depth-eight blocks. The `order` field concerns
only one-hop transfer across both histories.

```sh
python -BS -m unittest sss_tests.test_structured_rebinding_transfer sss_tests.test_reader_chain
python -BS -m tools.residual.structured_rebinding_transfer "$FORKS" "$RESULT" --source "$OUT"
python -BS -m tools.residual.structured_rebinding_transfer "$FORKS" "$RESULT"
```

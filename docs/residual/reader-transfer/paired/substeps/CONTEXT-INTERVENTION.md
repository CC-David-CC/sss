# Does the reader answer the earlier question?

Post-training diagnostic proposed after seeing the first completed
[longer reader](CONTEXT-DEPTH.md). With no prior examples, the first
isolated model got 96 of 96 right on the subset. A single worked example
brought that to 2 of 96 while all stops stayed correct. This observation
motivated the test. The first seed is exploratory.

## Change one thing at a time

Keep the target fixed. Take the first two demonstrations, A and B, from
the existing seven-example sequence. Their tables and relation are
identical. They have different keys, and their answers differ from each
other and from the target. Use one preceding example at a time.

|Code|Earlier question|Displayed answer|Valid example|
|---|---|---|---|
|aa|A|A|Yes|
|ab|A|B|No|
|ba|B|A|No|
|bb|B|B|Yes|

The two crossed examples are **inference interventions only**. If changing
the displayed answer alone changes the prediction from A's answer to B's,
that supports copying the displayed symbol. If changing just the earlier
key does that, the response follows the earlier question. Record all
changes as well as changes that specifically follow the intervention.
Repeat with the unrelated table matched on displayed answers.

Keep both examples physically packed. Block all cross-example attention,
remove the link to the displayed answer, or expose only that position.
The answer position is a contextual hidden state, so that last intervention
does not isolate the raw answer token. Check whether blocking every link
recovers the standalone predictions. Count both correct symbols and stops.
As a separate position check, reverse seven solved examples together,
leaving the final question alone. Measure whether the prediction tracks
the first or last demonstration under both orders.

These tests use existing development probes. Identity checks include the
completed trajectory, checkpoint seal, optimizer step, graph bank,
runtime, weights after evaluation, and the original standalone, one- and
seven-example counts. No training, blind tasks or checkpoint modifications.
Keep private endpoints separate from published aggregates.

```sh
OMP_NUM_THREADS=1 python -m unittest sss_integration.test_reader_context_intervention
CUBLAS_WORKSPACE_CONFIG=:4096:8 OMP_NUM_THREADS=1 python -Bu \
    -m sss_integration.reader_context_intervention "$private_endpoint" "$new_file" \
    --sha256 "$verified_endpoint_digest"
```

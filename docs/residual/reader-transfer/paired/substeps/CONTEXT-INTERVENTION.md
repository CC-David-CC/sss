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

## First paired check

[All conditions and the underlying counts](interventions-rtx-12288/README.md)

With one same-table demonstration, the isolated seed 7612 reader answered
the final question correctly 2 of 96 times and gave the example's own
answer 89 times. Holding the display fixed while changing the example's
key changed its guess 94 times. In 85 cases the guess followed the change
from A's correct answer to B's. Changing the displayed answer while
holding the original key fixed changed **one** guess. That change did
not follow the displayed symbol. Reversing seven solved examples moved
the prediction with the first example in 84 pairs and with the last in
zero.

Removing access to just the answer still gave 2 correct. Keeping the
preceding example in the same packed layout but masking all links to it
recovered 96 of 96, including the same stopped outputs as the standalone
reader. With full visibility the model often appeared to answer the
first question again. This does not locate a particular internal circuit.
The open8 reader did not learn the standalone task on this seed and did
not respond to either edit. Its apparent immunity to distracting examples
cannot demonstrate useful context selection.

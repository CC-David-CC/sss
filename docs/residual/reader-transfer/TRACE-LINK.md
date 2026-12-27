# Can the second lookup depend on what the reader just saw?

The [visibility test](TRACE-VISIBILITY.md) changes a first lookup while
keeping its possible second records in exactly the same positions with
exactly the same contents. The original packet trace assigns each of
those records a fixed score. Normalizing across records can change their
probabilities but cannot reverse their order.

## A testable change

Use the state at the answer prompt after block four. Call its normalized
vector *p*. For an unchanged candidate row, let *r* be its normalized
record at block six or eight. Let *w* be the existing location weight.
The [optional scorer](../../../sss_integration/reader_trace_link.py)
adds a second term to the auxiliary location score.

| Mode | Score | What the comparison isolates |
|---|---|---|
| Local | w · r | Original trace |
| Offset | w · r + w · p | Adding the same number to all scores cannot change their ranking |
| Zero | w · r + w · (r × 0) | Same extra operation with no information |
| Linked | w · r + w · (r × p) | Each record weights the same prompt differently |
| Detached | Same as linked, with the prompt gradient cut | The forward comparison stays identical while the backward path changes |
| Shift | Use the preceding example’s prompt, wrapping at the first example | Whether the information and the gradient come from the intended example |

Here × means elementwise multiplication. Rolling the prompt tensor by one
exchanges the two prompts in a two-example batch. The
shift is only a diagnostic. It would mix requests in deployed inference.

This changes one scalar per row at two blocks. First-location scores,
field scores, attention weights and answer logits are untouched within
that forward pass. No parameter is added. No new token, correct key or
answer is supplied. Position 98 can read the records. The teacher answer
at position 99 cannot influence the prompt. The tests change the teacher
token and also remove it entirely.

For candidates *a* and *b*, the linked margin has an extra term
**w · ((rₐ − rᵦ) × p)**. The derivative of this term with respect to
the normalized prompt is **w × (rₐ − rᵦ)**. This opens a way for the
second comparison to give credit to an earlier read. The gradient can
still be small, noisy or point in the wrong direction. This is exact
backpropagation through the executed comparison. It does not estimate a
synthetic gradient.

## What changed in the untrained reader?

**The first record could influence the comparison. Neither candidate
overtook the other by more than the test tolerance.** We ran the untrained 30,451,712-parameter packet reader in
FP32 on CPU with seed 7716 and one thread. Each of the four selected
development groups has one original query and several variants. Put
the queried row first and keep both possible second records fixed.
Each variant changes three records, including the first lookup. The
test compares the score of the original second target with that of
the new second target.

A change means that the difference between those two scores moved by
more than 0.000001. A reversal requires opposite signs with both
magnitudes above that tolerance. The results below were identical
at blocks six and eight. Each block saw the same 26 edits.

| Order | Edits | Local changes | Offset changes | Linked changes | Linked reversals |
|---|---:|---:|---:|---:|---:|
| AA | 4 | 0 | 0 | 4 | 0 |
| AB | 9 | 0 | 0 | 9 | 0 |
| BA | 9 | 0 | 0 | 9 | 0 |
| BB | 4 | 0 | 0 | 4 | 0 |

The local and offset scores stayed fixed in this test of **relative**
scores. A common offset can still move every raw score. The experiment
samples four deliberately chosen groups. It cannot estimate the rate
of such changes after training.

### Where did the gradient go?

Use the first two requests of the B→A group together. Differentiate
the block-six score difference for request 1 with respect to the
first record's state after block two. Each number is the largest
absolute partial derivative across the four token positions and
512 features of that record. Request 2 acts as a source check.

| Mode | Request 1 | Request 2 |
|---|---:|---:|
| Local | 0 | 0 |
| Offset | 0 | 0 |
| Zero | 0 | 0 |
| Linked | 0.034620214 | 0 |
| Detached | 0 | 0 |
| Shift | 0 | 0.03543552 |

The shifted control moved the derivative to the other request.
Detaching the prompt removed that path even though the forward scores
were unchanged. Four smaller network tests also checked the gradient
path across orders, unchanged answer and attention outputs, teacher
token isolation and invalid inputs. This comparison concerns the
gradient of one score difference. It neither measures the total loss
gradient nor shows a gain in answer accuracy.

## What a training comparison would have to show

Start at matching single-read and field checkpoints. Keep the original
orders, examples, optimizer state, hint weight and native supervision in
each comparison. Match linked and detached runs on the same initial
weights and inputs. Include the local and shifted controls. Check zero and offset
against the original reader before interpreting differences. Evaluate
the reader with all external help removed.

Follow the same questions at successive readings. Record the first and
second locations, the correct answer and stop, and how many answers were
gained, lost and retained. Separate familiar orders from the withheld
B→A order. Show original questions, same-instruction edits and the full
six-view test separately. A change in the diagnostic score alone would
leave the research question open. Only an improvement in unaided answers
that survives further training, interventions and replication would
support a claim that the reader has learned to use the connection.

## Reproduce locally

Use the [structural tests](../../../sss_integration/test_reader_trace_link.py)
from the repository root. The second command constructs a randomly
initialized full-width model in memory and needs no trained checkpoint.

```sh
export CUDA_VISIBLE_DEVICES="" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 -B -m unittest sss_integration.test_reader_trace_link
python3 -B -m sss_integration.test_reader_trace_link
```

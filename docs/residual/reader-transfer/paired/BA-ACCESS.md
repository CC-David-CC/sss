# Can a one-operation reader use the supplied key?

**Reusing the original one-step outputs, two packet readers must
get at least 568 and 569 of 576 BA requests right when given the
correct intermediate key.** With the wrong key, at most eight
and seven answers respectively could still match the original target.
For the third packet reader and all three sequence readers, even the
upper bound with the correct key is below 90%. Every shifted
teaching control also falls short.

These are bounds on reindexing the [existing one-step
responses](ADDRESS-RESULTS.md) at 2,304 updates, including stop.
No model ran again. The one-step readers have different weights
from the two-operation learners. Supplying the intermediate key
externally removes the need for the first operation and for
communication between layers. Neither success nor failure here
resolves internal use of the key. The [offline test](../BA-BRIDGE.md)
still requires same-checkpoint replay, direct calls with both keys
and the layer-four interventions. All trained intervention results
remain unknown.

## What the existing totals imply

Each seed uses the same 48 validation tables. Each one-step census
has 576 requests for A and 576 for B. On each table B maps the
twelve starting keys to all twelve intermediate keys exactly once.
Supplying those keys to A gives exactly the 576 original A prompts.
Adding one modulo twelve to each intermediate key gives those
same prompts in a different order. The [coverage check](../../../../tools/residual/reader_ba_access.py)
compares the actual encoded inputs, including row order, and
verifies the oracle for both key choices.

Let C be the number correct across 1,152 one-step originals.
At most 576 of those successes can belong to B. So the number
correct on the BA subset lies between max(0, C − 576) and
min(576, C). Since A is a permutation, each shifted request has a
different correct target. To answer the original question correctly
with the wrong key, the reader must have missed that shifted
request's own target. This bounds wrong-key success by the number
of errors on the A subset. Exact per-operation and wrong-key
counts are unavailable from the totals.

|Seed|One-step reader|C / 1,152|BA correct key / 576|BA wrong key maximum / 576|
|---:|---|---:|---:|---:|
|7612|Packet|190|0–190|576|
|7613|Packet|1,144|568–576|8|
|7614|Packet|1,145|569–576|7|
|7612|Sequence|96|0–96|576|
|7613|Sequence|99|0–99|576|
|7614|Sequence|93|0–93|576|
|7612|Packet shifted|93|0–93|576|
|7613|Packet shifted|95|0–95|576|
|7614|Packet shifted|91|0–91|576|
|7612|Sequence shifted|96|0–96|576|
|7613|Sequence shifted|96|0–96|576|
|7614|Sequence shifted|96|0–96|576|

A maximum of 576 is uninformative. Shifted teaching changes
supervision during training. Wrong key changes the input to a
frozen reader. The two controls address different questions.

Across all four programs, every one-step request occurs twice.
Consequently both correct-key agreement and wrong-key agreement
with the wrong key's **own** oracle total exactly 2C of 2,304 on
the saved responses. This duplication contributes no independent
evidence. A new batched execution must still check numerical
reproduction before applying these counts.

## Reproduce

Use the [one-step settings and ten rotations](ADDRESS.md), the
[table generator](../../../../sss/suites/ascii_school/reader_address.py)
and the [request oracle](../../../../sss/suites/ascii_school/reader_compose.py).
The audit checks all 30 pinned aggregates and their negative controls
before reporting the 12 native row and shifted row arms. The
[tests](../../../../sss_tests/test_reader_ba_access.py) also exhaust
4,096 small response maps with an invalid-output option.

```sh
python -BS -m tools.residual.reader_ba_access
python -BS -m unittest sss_tests.test_reader_ba_access sss_tests.test_reader_ba_bridge
```

# Does changing one attention output change the answer?

Validation intervention after seeing the 576-update [credit](CREDIT.md)
readings. Packet native-row supervision reached perfect block-four
location on all 1,152 validation originals at 288 while still generating
a constant. At 576 it solved 29 whole groups. The baseline and
route-supervised sequence model solved none at 576. Separately, exchanging
the [whole prompt](RESIDUAL.md) carried some answers after block six.
Which role does the new contribution from a single read play?

## Independent diagnostic

Use the [original 48 development tables](../../../sss/suites/ascii_school/structured_teaching.py),
one original and seven edits each. This is a subset of table identities
from the single-operation screen with different contrasts. Use the
six frozen baseline, native route and shifted route models at 2,304
across both architectures. Also run the original 7311 taught packet
repeat and new-stream endpoints at 12,288 as separate learned positive
and failure references. Do not pool training runs. No selection or
promotion on this diagnostic. Check checkpoint, design, training
cursor, AdamW counters and unchanged model identity.

For every edit pair, generate each member's answer and stop. In both
directions exchange only the answer prompt's attention contribution
immediately after the attention output projection, before residual
addition. Keep the recipient's earlier prompt state, all record states
and every learned parameter. Repeat the same exchange for stop generation
after appending the recipient's generated symbol. The prompt precedes
the symbol and cannot depend on it. Use one block at a time, blocks
two, four and six. At each block run matched identity exchange and
removal (zero that contribution). A mismatch on identity exchange
invalidates the reading. Neither a target nor a row selector enters
the forward. These interventions change the value read and may also
convey query information. They cannot isolate a key, head or weight.

## Outcomes

Report all 48 pairs per edit, changes to free answers including stop,
both directions following the donor versus both retaining their own
correct answers, conditional counts given two correct originals,
and mean donor first-token margin. For key, relation and needed-fact
changes require both answers to exchange correctly. For order, IDs,
irrelevant fact and alternative path require both to remain correct.
Score strict original-plus-edits retention, losses and gains under
removal. Track correctness after deletion even if the original failed.
Keep free, identity, zero and donor effects separate.

Primary contrast is both-direction donor success at block four minus
block two on each relevant edit. Use 2,000 paired resamples of 48
families with seed 7611. A candidate requires at least 90% unassisted
pairs correct and 90% inheritance for every edit, a gain of at least
five percentage points on each causal contrast, and a loss of at least
five points in strict groups under block-four removal versus identity.
Show block six, all failed prerequisites and the shifted training controls
regardless. This only motivates replication. A null effect might reflect
redundancy or a failed source. A loss under removal could reflect
distribution shift. No significance or independent confirmation claim.
Budget 30 minutes and 3 MB of measurements per endpoint on two CPU cores,
deterministic FP32. Keep all intermediate tensors in process memory.

## Run the frozen diagnostic

[Reader and measurement](../../../sss_integration/reader_exchange.py) · [Tests](../../../sss_integration/test_reader_exchange.py) · [Behavioral controls](../../../sss_integration/structured_probe.py)

Use the original FP32 environment with PyTorch 2.7.1+cu118 and a batch
of eight, four pairs per exchange. Each of the 384 single inputs is
evaluated once per unchanged or removal condition. Reuse its measurement
in each paired comparison. Each swap uses both members together. Check
the hook runs on the 99-token input and again at 100 tokens, with
position 98 the only changed token. Give the prior SHA256 explicitly.
For 7311 use cell `packet_on` and mode `repeat` or `new`. For 7611 use
the credit cell name and mode `single`. The 7611 one-operation forward
uses the same roles, positions, weights and computation as the original
24-row reader. The exchange runner rejects two-operation models.

```sh
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
python -B -m unittest sss_integration.test_reader_exchange sss_integration.test_reader_residual
python -Bu -m sss_integration.reader_exchange "$ENDPOINT_DIR" "$OUT/$seed-$cell-$mode.json" "$seed" "$cell" "$mode" "$SHA256"
```

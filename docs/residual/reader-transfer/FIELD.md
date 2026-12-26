# Is the reader using the value at the selected row?

New development diagnostic after the two [native row](CREDIT.md)
endpoints. At 2,304 updates, the sequence model assigned mean block-four
attention 0.993 to the support row on 1,152 validation originals but
solved zero strict groups. The packet model assigned 1.000 (rounded)
and solved 1,144. The sequence loss sums all four fields of a record.
It can reward attention to the address without reading the value.
The packet architecture uses a different rule, addressing by a relation
state and reading the payload state. Test the role of that rule directly.

## Intervention before output projection

Use all six 7611 baseline, native row, and shifted row endpoints,
without tuning. Use the [48-family development panel](EXCHANGE.md) and
all eight views per family. It supplies the same causal, alternate path,
nuisance and balance checks as the read exchange. Verify the endpoint
hash, cursor, optimizer counters, data and model identities before use.
Recheck model and checkpoint after evaluation. Include the software
solver, constant, dynamic wrong and permuted responses. Keep failures.

1. Replay ordinary whole generation. Reconstruct block-four attention
   independently from the projected query, key and value tensors on
   the answer-prompt position, preserving all heads. Match the ordinary
   read before projection within absolute 1e-5 and relative 1e-5.
   Compare the recomputed row totals to the model's mean route. Report
   mass on each field in the true row and across all records on originals.
2. Keep the learned total assigned to each row **per head**. Put this
   mass on that row's payload state. Leave the contribution from outside
   the records unchanged. Repeat separately for source, relation and
   destination fields. Repeat with each payload replaced by the payload
   at the next physical row cyclically, leaving the same weights on
   the original rows. Count coincidental matches of raw symbols. For
   packets the native value is already the payload. Require whole-output
   equality for that identity control. Also run an unmodified sham
   through the same hooks for both models.
3. Apply the intervention only in block four and only to the answer
   prompt on both forwards. Generate stop after the model's own symbol.
   No target, support mask, helper, teacher or generated answer from
   a different condition may enter any intervention. Target row
   information is used only after inference to measure mass.

## Interpretation and cost

Primary contrast on each reader is strict groups under payload access
minus ordinary, paired on 48 families. Also compare payload with moved
payload, source, relation and destination. Count all correct originals,
all edits, both-correct pairs, answer flips, true first-token margins,
strict retained, gained and lost. Report 2,000 paired bootstrap draws
with seed 7611. A five-point increase over ordinary and moved payload,
95% strict and a working identity control would motivate testing a
learned value interface during training. A field bias by itself does
not demonstrate recovery. Values are contextual and a forced field can
be unfamiliar to the decoder. Even a positive result cannot distinguish
routing from correlated state changes or justify promotion. Preserve
all endpoint results and controls. Use two CPU cores, FP32, batch eight,
30 minutes and under 3 MB per reader. No held-out panel is opened.

## Reproduction

Use the [exchange environment and source endpoints](EXCHANGE.md).
The [field intervention](../../../sss_integration/reader_field.py)
uses the same [checkpoint reader](../../../sss_integration/reader_exchange.py)
and [paired controls](../../../sss_integration/structured_probe.py).
Give the credit cell name, directory containing its final model and
its verified endpoint digest. Preserve the original reports.

```sh
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
python -B -m unittest sss_integration.test_reader_field sss_integration.test_reader_exchange
python -Bu -m sss_integration.reader_field "$ROOT/$cell" "$OUT/7611-$cell-single.json" "$cell" "$SHA256"
```

## Numerical replay correction

The first implementation (`f910caf`) passed the two native-route
endpoints but stopped on packet baseline before producing scores.
The check compared a one-query product against the original two-query
product on the 100-token stop forward. On the first eight originals
the maximum absolute difference was 0.00003499, compared with zero
on the 99-token forward. Preserving the full product gave zero on
both forwards across all six batches. The corrected replay uses the
original query dimensions, including the full causal matrix on the
sequence reader, and still changes only position 98. A full-width
regression requires exact equality for the reconstructed read. Keep
the original 1e-5 tolerances and repeat all six endpoints under this
revision. Treat the interrupted cell as a measurement failure.

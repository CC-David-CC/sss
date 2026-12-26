# Does a read separate address from content?

The 7611 packet row reader relied on its fourth attention block.
[Exchanging the entire read](paired/INTERVENTIONS.md) rarely exchanged
answers. [Linear decoding](paired/DECODING.md) nevertheless recovered
1,137/1,152 symbol groups from the state after that block. Test
whether the attention weights and contextualized values at that read
can be varied separately. If a value already depends on the question,
donating it from another request on the same table could change
the answer even when the receiving weights are identical.

## Fixed comparison

Use the same 48 validation families, seven edits, original grader
and frozen checkpoints as [exchange](EXCHANGE.md). Use the packet
and sequence 7611 row and baseline endpoints and both 7311 packet
references (repeat and new stream). Keep each separate. Include
the prior [removal results](paired/INTERVENTIONS.md) as context.
This is a new diagnostic after inspection on repeated development
content. No promotion or causal inference between differently
trained readers. CPU deterministic FP32, two threads, batch eight,
four pairs per batch. Checkpoint, optimizer, exact unchanged parameter
hash, cursor and input panel checks as in exchange. Budget 30 minutes
and 3 MB of aggregates per reader. No training or change to any
existing evidence.

For both directions of each edit, use the same block-four prompt
on the first symbol and on the conditioned stop forward. Intervene
only on the read entering the output projection for that prompt.
Use every head. Preserve the native residual stream and later
computation. All donor tensors come from a separate forward example
at the same layer and version. Keep weights at their original scale.

* Free and sham. Reconstruct native softmax and values. Check
  numerical agreement at 1e-5 absolute and relative tolerance and
  require identical responses under the sham.
* Weights. Take the donor distribution over slots and read local
  contextualized values.
* Values. Apply local weights to the donor values at corresponding
  slots. Include non-record values in the sequence mechanism.
* Both. Reconstruct the complete donor read, keeping recipient
  residuals. Compare to the earlier whole-read exchange.
* Moved values. Same as values with the donor records rotated by
  one slot. Keep sequence fields together and other values fixed.
* Order only. Also align donor records by their exact row permutation
  before applying local weights. Repeat with a one-record offset
  after alignment. These diagnostic interventions explicitly use
  the known permutation. No answer or support is used for alignment.

Record native distribution L1 change and relative norm of changes
to the weighted read per mode. For all edits give raw free pair
success, donor and recipient bidirectional correctness, conditional
counts on pairs originally correct, flips and mean donor margins.
Keep both correct on nuisance changes distinct from agreeing on
wrong answers. Use the same software, constant, dynamic wrong and permuted
controls as exchange. Also mask every input token in a separate
blind control. Do not treat a constant output as invariance.

## Predicted dissociations

On key and relation edits with an unchanged table, exchanging only
weights should transfer both answers while exchanging only values
should preserve both. On a degree-preserving needed-fact edit,
exchange of values should transfer both answers while weight
exchange should preserve both. For each relevant edit, the primary
contrast is donor success for the predicted carrier minus donor
success for the other intervention. For row order, contrast the
aligned transfer with positional and moved-aligned values using
both-correct counts. Give differences and 2,000 paired 48-family
draws with seed 7611, keeping both directions together.

Require the solver to pass all groups, negative controls at most
5%, free strict groups at least 90%, predicted transfer and predicted
preservation each at least 90% on every required edit, and each
primary difference at least five percentage points with positive
lower interval. Separately require 90% aligned preservation and
five points over each order control with positive lower interval
for a position-independent value interpretation. Failure may reflect
a query-dependent write, dependence on other layers, or the size
of the intervention. It cannot rule out internal address and value
separation elsewhere. Record failure irrespective of the gate.

## Execution

[Adapter](../../../sss_integration/reader_binding.py) ·
[Known carrier, alignment and hook checks](../../../sss_integration/test_reader_binding.py) ·
[Checkpoint checks](../../../sss_integration/reader_exchange.py)

Use the roots, identities and environment from the exchange run for
the six listed cells. Displacements are measured at the first forward,
before the output projection. L1 averages over heads. Relative read
displacement divides the concatenated change norm by the original
norm floored at 1e-12. Report both directions. Native reconstruction
and the edited read use the original query dimensions on each forward.

```sh
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
python -B -m unittest sss_integration.test_reader_binding sss_integration.test_reader_field sss_integration.test_reader_exchange
python -Bu -m sss_integration.reader_binding "$ENDPOINT_DIR" "$OUT/$seed-$cell-$mode.json" "$seed" "$cell" "$mode" "$SHA256"
```

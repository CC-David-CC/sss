# Is the payload recoverable from a failed reader?

Development diagnostic prompted by 7612 packet row at 2,304 updates.
It put its largest block-four mass on the support row on 1,148/1,152
originals. Its free output solved one complete group and retained none.
The corresponding 7611 result on earlier content retained 1,143.
Changing both seed and content does not isolate the cause. Use the
same inputs and checkpoints for all diagnostic interventions within
a reader. Keep every failure in the training study.

## Frozen measurement and probes

Use both architectures on the 7611 baseline and row models, and the
same four cells per seed on the 7612–7614 [address rotation](ADDRESS.md).
Include the sequence payload and shifted payload cells in that
rotation. Fix weights, order, state and checkpoint identities. Use the
same training and validation tables, five views, 12 keys and both
relations. Evaluate free responses including stop and first symbols
separately. Compare CPU and GPU validation aggregate results before
interpreting changed cases. CPU deterministic FP32, two threads, batch
16. Budget 30 minutes and 5 MB aggregate output per reader. Raw
activations and labels stay in memory. No model updates.

Take the ordinary normalized answer-prompt state after blocks two,
four, six and eight. Also capture the projected attention contribution
immediately before the block-four residual addition. Never give the
probe a location, query target or the true symbol during evaluation.
Fit independent linear least squares on the 1,536 original **practice**
examples for each feature. Regress 12-way one-hot codes on the
column-centered states in float64. Use ridge penalty 0.001 times the
mean diagonal of the centered feature Gram matrix, floored at 1e-8.
Add the training target mean back to the prediction. Do not select a
block or penalty on validation. Fit matched controls using labels
rotated one example forward across the practice list and an independent
random permutation seeded 7620. The one-example shift can capture
table correlations. Record accidental matches. Measure a positive
control with the exact one-hot code from the software solver and
negative controls with only the requested key and relation or a
constant feature. Do not use a control feature in a learned probe.

Score every probe on practice originals and the 1,152 validation
groups with required answer changes and invariances. Report original
accuracy, all five first symbols correct, flips, both-correct,
true-label margin and diversity. Compare with the corresponding
existing model decoder's first symbols. **No probe is a neural whole
answer or a rescue**. Report free answer with stop separately. Track
the difference in strict symbol groups against the matched decoder and
both label controls using paired 2,000 draws of 48 whole tables with
seed 7620, retaining the 24 requests and their edits together.

The primary diagnostic is block-eight linear decoding versus its tied
decoder and both label controls. Require at least 90% strict symbol
accuracy and five points over all three at a failed endpoint, perfect
software one-hot decoding and at most 5% strict on constant and query
features. A lead motivates a separate learned readout intervention.
If only earlier states pass, test downstream loss of the distinction.
If none pass, a nonlinear representation or poor probe fit is still
possible. Report rank, regularization scale and cost. This diagnosis
cannot prove causal use or distinguish pure retrieval from later
computation. It uses development data after observing those failures.

## Reproduction

[Probe](../../../sss_integration/reader_decoding.py) · [Feature and control checks](../../../sss_integration/test_reader_decoding.py) · [Earlier training](CREDIT.md) · [Address replication](ADDRESS.md)

Use the corresponding training directory and SHA-256 from the audited
training row. Keep the original seven readings, manifest and sealed
checkpoint. A separate `--source` can supply the identical endpoint
as a file or stream. The program replays the practice order and
checks the manifest, model and optimizer before fitting. Use a new
output file for each invocation. For example, for the screen positive

```sh
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=""
python -B -m unittest sss_integration.test_reader_decoding
python -Bu -m sss_integration.reader_decoding "$ROOT/packet_route" 7611 packet_route "$PIN" "$OUT/7611-packet_route.json"
```

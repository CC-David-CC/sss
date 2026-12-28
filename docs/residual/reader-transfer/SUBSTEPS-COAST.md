# Can AdamW history alone move a stopped key?

**Registered before the five new controls.** The answer-only arm in
[SIGNAL](SUBSTEPS-SIGNAL.md) already lost complete external paths by
the eighth update. A new loss can move the weights, but so can
decaying moments from earlier field practice. Test these effects
on the same three 30,451,712-parameter packet readers. This is a
diagnostic on previously observed development tables.

## One prefix, six forks

Use [the original field boundary](paired/substeps/SWITCH-49152-52224.md)
at step 49,152 for each of 7612, 7613 and 7614. Restore and check all
parameters, optimizer state, random states and practice cursor before
each fork. Run in table order. Reuse SIGNAL's deterministic float32
stack, its first 128 batches of eight AA, AB or BB practice requests
(1,024 distinct examples, 102,400 input positions) and its exact
[answer and stop update](../../../sss_integration/reader_ordered.py).
Use no auxiliary supervision or rehearsal, no BA training or native BA
probe, and no access to blind data. Finish the prefix regardless of fit.

|Fork|Initial AdamW state|Current gradient after clipping|Step|
|---|---|---|---|
|answer|Inherited|Answer and stop|Yes|
|coast|Inherited|Explicit zero|Yes|
|decay|Clear both moments once, keep clock|Explicit zero|Yes|
|no_first|Clear first moment once, keep second moment and clock|Answer and stop|Yes|
|reset|Clear both moments and step counter once|Answer and stop|Yes|
|frozen|Inherited|Discard|No|

Keep learning rate 0.0003, betas 0.9 and 0.95, weight decay 0.01
applied once per actual step, and global norm limit 1. Reset changes
bias correction as well as the two moments. In no_first the new
first moment still uses the inherited bias-correction clock.

Compute the same objective, backward pass and clipping on every
batch, including frozen. Record the losses, preclip norm and nominal
clip factor as in SIGNAL. A computed gradient need not be the one
applied. In coast and decay overwrite each **present** gradient
with zeros immediately before AdamW. A missing gradient would skip
moment aging, step increment and decay. Require exactly the anchor's
active parameter names and count on every batch, including tensors
with zero-valued gradients. Check the full reader participates.
Frozen advances only the exposure cursor. Require its complete
model, AdamW and random states unchanged. Distinguish nominal
exposure step from optimizer step at each measurement.

## Checks and acquisitions

Check the answer-only split at +1 through +2 including optimizer
and RNG equality, then restore again. Verify its measured +2 model.
Match all 128 recorded update vectors and all available models,
scores, native measurements and RNG hashes at +0, +1, +8, +32 and
+128 to the [7612](paired/substeps/signal-7612.json),
[7613](paired/substeps/signal-7613.json) and
[7614](paired/substeps/signal-7614.json) answer arms from bdf02a5.
Do not infer unrecorded optimizer identities from those files.
Require identical starts, first pre-step measurements and the same
batch coincidences, clocks as specified, and no probe side effects.
At every reading record Euclidean parameter displacement from the
parent and its ratio to the parent norm, accumulating in float64
and counting each parameter once. Check decay against repeated
float32 multiplication. Check frozen for zero displacement.

Use [the same external probes](SUBSTEPS-SWITCH-EARLY.md), including
all swapped, true-key and restricted controls, and SIGNAL's familiar
native probes without inference help. Separate validation and fresh,
96 originals on eight table pairs each. Keep key and instruction edits,
row reordering, alternative paths, exact stops, ranks and all original
success rules. Record every pair of forks on matched starts, keeping
only aggregate retained, gained and lost counts for stopped B, stopped
A given the true key, free BA, six-view strict BA and native exact
AA, AB and BB. Show all seven metrics for every contrast so the cost
in familiar acquisition is visible alongside path retention.

The primary contrast at **+8** is **coast minus decay** on correct
stopped B and complete free BA separately. Negative counts implicate
carry from old moments without a new gradient. Report decay minus
frozen and coast minus frozen to measure shrinkage alone and the
combined drift. Answer minus coast measures the additional effect
of using the current gradients. Compare no_first minus answer and
reset minus answer to assess changes with actual answer learning.
Also report reset minus no_first, which changes both second moment
and clock. Show true-key A separately. Require a strict common sign
for each directional finding across all three seeds and both panels.
A tie fails. Report reversals at other offsets and all failed checks.
Starts sharing tables and multiple panels per seed are dependent.
Differences along diverging trajectories do not identify additive
gradient contributions, a unique cause or a long-run remedy.

## Budget and failure handling

One context per seed, one read-only parent, no saved weights.
Count 768 backward passes and 640 AdamW steps per seed plus the
split check, and 5,760 forward batches for probes. Record setup,
loading, restart, restores, training, probes including displacement,
verification, peak allocation and total time. Bound each attempt
to 900 seconds. Record dispatch, unsuccessful attempts, readbacks
and concurrent wall time separately. A failed anchor or guard leaves
the affected comparison unverified. Preserve original results and
timings. Publish only aggregates after review.

# Is the unseen-symbol failure in selecting or expressing a value?

Exploratory follow-up to the side reader, specified after the validation
smoke, the two seed 7412 copy results and the 576-update 7412 taught
packet validation result. Both copies produced zero correct unseen-symbol
answers. This blocks an interpretation of the two-record failure as
failure of the learned operation. Keep the main gate and its zeroes.

Use all twelve final frozen two-record models and six final copy models.
Check the endpoint file, step, order, model identity and controls. No
updates, extra examples or fitting. Use the two validation panels only
for this mechanism check. Reusing these families makes this diagnostic,
with no independent transfer claim. Use all seven variants and free
generation through STOP. Show stage-wise row prediction and behavior.
Check raw outputs against the saved counts at the same batch shape.

* Raw. Keep both the selector and readout intact.
* Recode. Map the three unseen validation values cyclically to 8,12,16
  before input. Decode generated payloads with the inverse map. Keep
  the stop and the conditioning on the emitted internal first token.
  Reject outputs outside the codebook including an accidental unseen
  token. Apply three rotations and average within each seed. Each pair
  is at validation distance four on the familiar ring.
* Broken codebook. Run the same forward computation, then use the next
  rotation to decode, a derangement of the three possible answers.
* Output restriction. Compare the free token with decoding restricted to
  either visible payload, conditioned stop intact. As a negative control
  take the lower-scoring one. Both have access to both payloads. Neither
  gets the target or its index. This diagnostic is unavailable on the
  one-record copy. Report ties and do not count restricted decoding as
  free use.
* Location. Extract the value at the auxiliary argmax and at the native
  top row and compare with the other row. Check matched oracle extraction.
  Separate software recovery from generated answers. Test all positions,
  both orders, swapped and changed values.

Require at least 95% strict on raw familiar pairs for a reference and
zero strict wrong extraction. For a recoding rescue require at least
90% strict averaged across rotations and a gap of at least 50 percentage
points over raw and broken decoding in every seed, separately by learner
and teaching setting. A copy rescue alone only shows an alphabet issue.
Dual-record rescue plus accurate raw auxiliary location can coexist with
a failed free output. Restricted success diagnoses conditional ranking
only. Report all failure cells. This codebook supplies external knowledge
of the alphabet and cannot satisfy the native gate.

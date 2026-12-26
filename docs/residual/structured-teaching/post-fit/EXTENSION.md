# Continuing beyond 512 epochs

Keep the [first post-fit comparison](../full-tuning/POST-FIT.md) intact.
Specified during its first branch after observing no strict groups
through update 43,008. Use the same development data throughout.
Do not promote findings or select an earlier checkpoint.

After finishing both arms, extend both matched 7310 trajectories to
98,304 updates (1,024 epochs) at the same batch size, learning rate,
optimizer policy and supervision. No change to the pre-switch data or
to the 768-step fork. Add measurements at 55,296, 61,440, 67,584,
73,728, 79,872, 86,016, 92,160 and 98,304. Compare groups correct
at both of the last two readings. Keep the original 50% sustained
criterion, high-fit low-validation test, all positive and negative
controls, perturbations and every regression. Report encounters with
the threshold separately from endpoint retention. Count training,
generation, checkpoint, verification and replay cost separately.

Reconstruct from the same seed and require all 20 earlier checkpoint
identities and scores to match per arm. In an interruption resume only
from a verified state with identical practice order, model, optimizer,
RNG and next example cursor. Check the last resumed interval against
deterministic replay where available. Save final state identities and
verify archive receipts. Run matched fixed blocks in order. Preserve
incomplete evidence at a resource interruption or the study deadline.
Never end a fixed block early because of an outcome. Keep independent
fresh-family confirmation and comparisons across seeds separate from
this single repeated set.

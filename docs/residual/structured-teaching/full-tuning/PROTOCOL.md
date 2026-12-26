# Delayed learning on the 24-record task

Fixed before continuing training. Seed 7310, original [calibration](../calibration/README.md),
30,451,712 parameters. Use 768 fixed practice graphs, batch size eight,
one permutation per epoch. Keep all 48 development families together with
their edits. No access to held-out data. The final budget is 12,288
updates (128 epochs), with records at 0, 96, 384, 768, 1152, 1536, 2304,
3072, 4608, 6144, 9216 and 12288. Never stop for a loss, a score, or
a plateau. Check capacity, finite updates and exact replay. An interruption
gives incomplete evidence until deterministic replay succeeds.

Reconstruct the taught packet run through update 768. Verify parameter
digests, losses, data and scores at all four prior checkpoints. Fork at
768, keeping the same batches thereafter. Standard full fine-tuning here
means all parameter tensors remain trainable, with a fresh AdamW optimizer
and only answer and stop supervision. The auxiliary head receives no task
gradient in this branch. This starts from the same trained model as the
continued teaching branch. Keep the learning rate at 0.0003, betas 0.9
and 0.95, weight decay 0.01, clip norm 1 and FP32 throughout.

| Branch | Auxiliary teaching after 768 | AdamW history |
|---|---|---|
| continue | Yes | Keep |
| full_ft | No | Reset |
| loss_only | No | Keep |
| restart_taught | Yes | Reset |

Run the first two branches first. The last two isolate optimizer reset
from teaching. Include packet_off and sequence_off from their own
answer-only calibration prefixes as separate references when available.
Report outstanding cells. A single pilot cannot rank architectures.

Measure free answers through stop on all practice rows and the 48
validation originals. Record the first and first sustained (two adjacent
scheduled readings) checkpoints at or above 95% practice accuracy and
50% strict validation groups. Report first nonzero strict scores and
any later losses. Call a result a candidate for delayed generalization
only with high practice fit while validation originals remain near chance
(at most 8/48), followed at a later reading by sustained transfer to at
least 24 strict groups. Later success without earlier fit is delayed
learning. Exact transition times between readings are unknown.

Report locator success separately. Check original plus all seven edits
for each strict group. Track meaningful pairs, nuisance flips and common
answers. Require the original learned copy controls, a perfect solver,
zero strict constant, blind and changing-wrong controls, plus at least
five percentage points above permuted evidence for transfer. Record
interventions selecting correct versus wrong rows separately. No
checkpoint selection or change to Level 0. Keep every endpoint and report
regressions. New seeds and untouched families are required to confirm
any indication from this development run.

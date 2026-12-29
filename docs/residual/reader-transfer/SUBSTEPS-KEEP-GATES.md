# Does stopping reminders cause the loss?

The [long rehearsal](SUBSTEPS-REHEARSE.md) continues composition
practice after reminders end. A reader that fails later might also
have failed had we kept the reminders. KEEP asks that question from
the same saved state.

## Paired continuation

Restore the boundary at 73,728 updates for every seed and history.
For 3,072 more updates keep all composition lessons unchanged. Compute
the same field gradients on each side of the fork. Discard them on one
side. On the other side, keep applying the original treatment. The two
branches differ only in whether the reader can use those gradients
before the common clip and optimizer step. Subsequent gradients can
then differ as the reader changes.

* Target readers practiced B's output key and A's value. Keep
  continues this lesson.
* Swap readers practiced B's value and A's output key. Keep continues
  that lesson. This control starts with different weights from Target.
* Sham readers discarded the Target gradients throughout. Both forks
  still discard them. Their results must agree exactly.

Require the discarded branch to replay the prior withdrawal in
[REHEARSE](SUBSTEPS-REHEARSE-GATES.md), including the model identities
and the correctness of each start. A missing or mismatched comparison
blocks a common conclusion. Retain failed attempts. Never change the
schedule based on an interim score.

Measure at 0, 1, 8, 16, 32, 128, 512, 1,536 and 3,072 updates after
the fork. These are the same nine checks through 76,800 in the prior
study. All 96 starts per program and development panel stay in order.
Keep validation and fresh separate. Report three seeds. The two
panels per seed and the many edits of each table are linked readings.

## Acquisition, loss and return

For each measure divide the 96 starts into those correct at the fork
and those wrong. Within each set, record how many are correct on both
branches, on Keep alone, on Discard alone or on neither. Repeat for
every reading. A positive difference on starts already correct means
more of those answers are correct now. Some may have been lost and
relearned.

For a retention claim require a pass at the boundary **and every
reading since**. Count starts protected on each branch and on both.
Also report returns after an observed failure, and successes on
starts missed at the boundary. A zero at the fork leaves no successes
to protect. It cannot show forgetting or continued retention. A
full score at the fork leaves no room for acquisition on other starts.

Score BA on **one prompt** separately from **two calls**. The two-call
path requires both a valid generated B key with its stop and a correct
answer with its stop from A on that key. Track B separately and A on
the correct key, even when B fails. For each interface, report both
the original answer and the strict group requiring the original plus
all five edits. A correct externally linked answer alone says nothing
about the reader choosing the next step.

## Decisions fixed for this comparison

* **Retention.** For each interface and active lesson test Keep
  against its own Discard. A common benefit requires more continuously
  correct starts on both original and strict scores at +3,072 on each
  of the six seed and panel comparisons. A common cost reverses both
  signs in all six. Report when either measure starts at zero. A tie
  cannot establish either direction.
* **Performance now.** Separately test the same direction on total
  original and strict scores at +128, +1,536 and +3,072. Require all
  three checks for a persistent advantage or disadvantage. Report
  all earlier changes and both sides of each difference, including
  losses when the net difference is positive.
* **Trade-offs.** Compare AA, AB and BB originals separately and
  together on each panel. Report losses, gains and their balance.
  Flag any familiar program with a lower endpoint total under Keep.
  A strict familiar group can itself contain BA edits. Keep these
  separate from familiar originals.
* **Scope.** A Target benefit with no common Swap benefit does not
  establish that the two effects differ. The histories already
  diverged before the fork. The supported comparison is within each
  saved reader. These decisions concern the effect of the last
  3,072 updates. The [original transfer criteria](SUBSTEPS-REHEARSE-GATES.md)
  and their earlier measurement times remain unchanged.

The panel and cutoff choices reflect earlier research on these tasks.
This is a development study. The checks describe consistency across
observed seeds, with no claim of population significance or a bound
on what longer training could achieve.

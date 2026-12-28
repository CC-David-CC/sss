# Can early single-read practice protect a two-call path?

**Registered before measuring these interventions.** The
[answer-only comparison](paired/substeps/SIGNAL.md) already showed
a loss after eight composition updates. The [AdamW comparison](SUBSTEPS-COAST.md)
separated current learning from inherited motion. Here we keep
the optimizer and test **when** to rehearse the two single reads
needed by an external caller. This experiment concerns the first
128 updates from field practice. It does not test repair after a
full composition block or learning a controller.

## Locked exposure

Use all three 30,451,712-parameter packet readers at 49,152 updates,
7612 through 7614. Independently restore each sealed parent with
its AdamW buffers, steps, random states and practice cursor for every
condition. Keep [SIGNAL's original composition draws](SUBSTEPS-SIGNAL-REPLAY.md),
stack, clipping and optimizer. Train on AA, AB and BB with the
answer and stop objective only, 128 updates of eight requests each.
The caller combines standalone answers. No native BA prompt, BA
practice, auxiliary routing loss, teacher at inference, blind data
or development examples in practice. No checkpoint writes or
selection by outcome.

Make one extra batch of eight single reads per update through +32.
Repeat the same 16 batches in exactly the same order in each half.
Compute the field loss and its gradients even when inactive. On
an active step add the gradient with coefficient one to the
composition gradient **before** one global norm clip at 1 and one
ordinary AdamW step. Each loss is mean cross entropy over the
answer symbol and stop with the gold previous symbol in practice.
Discard inactive field gradients. At +33 through +128 every
condition uses only composition. Never reset AdamW at a switch.

|Condition|Field requests|Apply at +1 to +16|Apply at +17 to +32|
|---|---|---|---|
|sham|Target|No|No|
|early|Target|Yes|No|
|late|Target|No|Yes|
|swap_early|Swapped prompts|Yes|No|
|swap_late|Swapped prompts|No|Yes|

Target asks B for a key (prompt 30) and A for a value (prompt 26).
Swapping asks B for a value and A for a key on those **same**
requests. This is an active comparison with other useful skills.
Sham measures the trajectory with no rehearsal contribution.

## Match the rehearsed content

Use only the 64 original practice tables in the
[generator](../../../sss/suites/ascii_school/reader_substeps.py).
For each seed initialize Python Random with the string
`prevention-1/{seed}`, inserting the decimal seed. Sample a
permutation of 64 table indices and then a permutation of the
12 payload indices. Use the first 32 tables for B singles only
and the other 32 for A singles only. This partition applies only
to extra practice. Composition draws remain unchanged.

For pair i from 0 to 63 use tables at positions i mod 32 and
32 plus i mod 32. On each, invert the requested operation's
payload permutation at payload index i mod 12 of the shuffled
list. Use those two starting keys. Emit B then A, four pairs
per batch. Each table contributes two different starts. The
[oracle](../../../sss/suites/ascii_school/reader_compose.py)
must confirm both payloads before applying the prompt. A key
is the payload token minus 14. A stop is token 27.

There is no table shared by the B and A single-read banks, so
one extra request cannot be the second read of another on the
same table. Matching across tables gives the two prompt conditions
the same multiset of symbol and stop labels in **each batch**.
Check the input and target digests, table separation, locations,
frequency and both active windows. Retain all accidental overlaps
with ordinary composition practice.

## Outcomes and time

Read at +0, +1, +8, +16, +32, +48, +64 and +128. Keep the
[previous eight table pairs per panel](SUBSTEPS-SWITCH-EARLY.md),
96 starts each, fresh and validation separate. Repeat all external
controls, including shifted, true and wrong keys, both stop checks,
row rankings, key and operation changes, alternative paths and
reordering. Also score familiar native AA, AB and BB with generated
symbols as stop inputs. Report familiar acquisition costs beside
retention. Direct key accuracy, final answering given a correct
key, complete free paths and strict six-view correctness are
different outcomes.

* Primary comparisons are early minus late at **+32** for the
  correct stopped B key and the complete unrestricted BA path
  separately. Both schedules have applied 128 extra examples.
  Late has just finished rehearsal. Early has gone 16 updates
  without it. Report +64 and +128 for persistence. A sustained
  early advantage requires a strict positive difference at all
  three readings, on both panels for all three seeds per metric.
  Any tie fails. Reverse the sign to test a late advantage.
* Compare each timing against sham and its corresponding swapped
  condition. A benefit specific to target practice requires beating
  both controls at the same reading across all six seed panels.
  Require the same checks through +128 for sustained specificity.
  Show true-key A, strict paths and all three native counts for
  every comparison, including costs, ties and reversals.
* At +8 and +16 the active dose differs. Compare early +16 to
  late +32, +32 to +48 and +48 to +64 to match withdrawal at
  0, 16 and 32 updates. Repeat with swapped prompts. Equal lag
  leaves late with 16 additional composition updates. Neither
  timing comparison alone isolates recency.
* On the same starts count kept, gained and lost for every pair
  of conditions. Keep aggregate success histories across the
  eight readings. Distinguish uninterrupted observed success,
  a return following an observed failure, and success absent at
  +0. No claim about behavior between observations. The panels
  share training histories and the twelve starts share each table.

## Replay and cost checks

Require a two-step split check of the unassisted answer update.
For sham match all 128 composition update records and the five
available [anchor](SUBSTEPS-SIGNAL.md) observations including
transitions over their original intervals. Check the +2 model.
Match both delayed arms to sham on every pre-activation model
and composition update through +16, and on all available scores
and random states through that point. Check common initial
losses before learning. Verify unchanged parameters, optimizer
and random states around every probe. Keep the applied flag,
field loss, ordinary losses, norm before clipping and clip factor.
Report actual optimizer steps and field exposures separately.

Per condition compute on 1,024 composition and 256 single-read
examples, 128,000 input positions total. Each active condition
uses 128 single examples in the gradient, sham uses zero. Charge
all computed batches. Each reader requires 640 composition steps,
160 extra field gradient calculations and 40 readings of 192
forward batches, plus restart verification. Based on the preceding
runs, allow about 735 seconds per seed including checks inside
an 840-second payload and 900-second attempt. Record preflight,
startup, loading, restart, restores, training, probes, verification,
remaining overhead, outside checks, downtime and concurrent wall
time separately. Preserve incomplete attempts and report failed
controls. A failed identity or resource check leaves the comparison
unverified. No new score is implied by this design.

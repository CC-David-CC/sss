# Can the reader follow the second instruction if we constrain the operation?

A two-step question asks the reader to apply one operation to a
starting key, then apply another operation to the result. Training
included AA, AB and BB. It withheld BA. At the second read, 24
records represent two possible operations on twelve keys.

In the [earlier exchange](SUBSTEPS-ROUTE-EXCHANGE.md) one condition
borrowed the first read from XX on an XY question and supplied the
correct intermediate key. This left two records. At 245,760 updates
all three readers trained with changing row order ranked the correct
second record first on all 1,728 familiar starts in each development
panel. The counts on the withheld order were **1, 574 and 0** out of
576 for seeds 7612, 7613 and 7614 respectively, on each panel.
These are record ranks. The reader still had to answer and stop.

Those observations motivated this follow-up. Fix the design before
scoring the new operation restrictions. Both panels have been
inspected repeatedly. This is a diagnostic of the recorded histories.

## Nine frozen readers

Use every original, fixed and varying row history from the exchange
at 245,760 updates in that order for seeds 7612, 7613 and 7614 in
ascending order. Use the same 30,451,712-parameter packet readers,
panel digest, table pairs, request order and deterministic decoding.
Hold weights, starting keys and instructions fixed across conditions.
No training or blind assessment. Explicitly record failed or missing
comparisons. Never replace a reader according to its results.

Score validation and fresh separately. Each panel contains 48 tables
in two orders, four instructions and twelve starts for 4,608 requests.
Use all 27 combinations in each panel. Replay the native model and
the nine overlapping conditions at each state. Check the checkpoint,
training parent, model, assessment and complete score records against
the archived exchange. A discrepancy blocks interpretation at that
state. Check model identity before and after evaluation.

## Three decisions at the answer prompt

| Change | Unmodified | Intervention | Negative control |
| --- | --- | --- | --- |
| First read at block four | Self | Repeat from XX on the same key | Shift from XX on the next key modulo twelve |
| Key at block six | Free | Correct intermediate key | Same key with the low bit toggled |
| Operation at block six | Any | Asked, the second instruction in XY | Other, the opposite instruction |

Repeat and Shift copy only the first attention weights onto the
recipient's own values, following the earlier exchange. Apply the
second mask to the original scores before normalization. Combine key
and operation restrictions by intersection. Leave the residual stream,
records and the stop position's own read unchanged. Apply the prompt
intervention on both passes. Feed back the generated symbol and
regenerate the stop in each condition. Confirm equality to native
scores for the unrestricted sham, zero weight outside the selected
rows, and unchanged first ranks across second masks. AA and BB give
identity donors. Recompute the requested operation and key for each
edited request.

* Free with Any retains all 24 records. Free with Asked or Other
  keeps twelve. These operation filters use only the given instruction
  and record labels. They cannot read the first result, target location
  or answer.
* Correct or Swapped with Any retains the two records at a supplied
  key. Cross either with Asked or Other to force one record. These are
  oracle diagnostics. Even forcing the correct record leaves the
  output symbol and stop to the model.
* When only one record remains, check its identity. Both a wrong
  key with the right operation and a wrong operation with the right
  key change the correct value. Changing both can cancel. Count
  the two wrong destinations separately without treating them as
  disjoint or assuming the double change is always wrong.

## Comparisons fixed before scoring

1. **Primary.** For BA with Self and Free, compare Asked separately
   to Any and Other. Require more correct stopped originals and
   more correct original plus reordered pairs than each comparator
   on **both** panels. Report the four signed differences per
   panel. A tie fails the strict comparison. Require the same result
   on all three seeds to claim a gain for a layout. Also compare
   complete groups against both controls separately. Record any AB
   losses against the unchanged operation on all three measures.
   Distinguish gains with and without those losses.
2. **First read.** Repeat the test within Repeat and Shift. Compare
   Repeat against Self and Shift under each second mask. Is a change
   to the first read also needed on the same starts? In particular,
   count starts passing Repeat with Free and Asked and failing all
   five of Self/Any, Self/Asked, Repeat/Any, Shift/Asked and
   Repeat/Other with the key still free.
3. **Key.** Within each first read test Correct against Free and
   Swapped with the operation held fixed. Compare Asked against Any
   and Other with the key held fixed. Is there a gain only when the
   second record is forced? Under each first read count successes
   with Correct and Asked that fail Free/Any, Correct/Any,
   Free/Asked, Swapped/Asked and Correct/Other. Also report failures
   with the correct row forced. Do not credit the model with selecting
   a supplied row.
4. **Link to earlier measurements.** On the same starts count BA
   successes unique to Repeat plus Correct with operation Any after
   excluding Self/Free, Self/Correct, Repeat/Free, Shift/Correct
   and Repeat/Swapped. Check against bounds computed from paired
   totals. Report whether information shared between the steps still
   has to be interpreted after a record becomes accessible.

Use these same criteria and controls for the secondary comparisons.
Keep AA, AB, BB and BA separate. Preserve ties, declines, complete
six-view groups, losses, gains and retained counts. The views are
original, changed key, first instruction, second instruction,
reordered rows and alternate path. Preserve answer flips, first and
second row ranks, answers with both ranks correct, symbol margins,
stopping, and matches to the wrong operation and swapped key with
stops. Report extra computation separately. Use the full grid without
identifiers or per-example outputs in the public record.

Changing an attention mask can change later representations. A
successful filter demonstrates what a constrained execution can do.
It does not establish that the unassisted reader learned the filter,
that a particular hidden algorithm explains failure, or that a new
training schedule will teach it.

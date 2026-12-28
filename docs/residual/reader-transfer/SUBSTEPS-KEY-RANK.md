# Which key would the reader choose if it had to return a key?

At the [first reading after the late switch](paired/substeps/KEY-EMISSION.md),
each reader ranked the correct row first and stopped on all 1,152 fresh
requests for a key. No response was even in the key alphabet. The
saved counts cannot tell whether the correct key still outranked the
other eleven keys. Lock this separate diagnostic before scoring any
of those rankings.

## Six frozen states

Use the three 30,451,712-parameter packet readers at [49,152 field
updates](paired/substeps/P4-49152.md), then their own [52,224
children](paired/substeps/SWITCH-49152-52224.md) after 3,072 updates
on AA, AB and BB. Use seeds 7612, 7613 and 7614 in each wave. Check
the exact archive digest, parent, step, configuration, model and panel
identities. Preserve the original deterministic FP32 stack, batch
size 32 and record order. Require the same model digest before and
after scoring. No training, checkpoint writes, new prompting family
or protected evaluation. Leave the original clocks untouched.

Finish the [frozen exchange](SUBSTEPS-ROUTE-EXCHANGE.md) first. Use
one bounded read-only evaluation per state on its original device
when available. Keep verification, restore, unmodified replay,
intervention and handback times separate. Record unavailable or
failed cells. A mismatch blocks interpretation of that cell.

Use the [original generator and oracle](../../../sss/suites/ascii_school/reader_substeps.py)
and score validation and fresh separately. Each panel has 48 tables,
12 starts per table, 576 A and 576 B originals and the same tables
reordered. They are repeatedly inspected development panels.
Check the free single-call fields, the native two-operation scores,
the original caller and the solver, blind, constant and shifted
controls against the saved assessment, including group memberships.
The field parents serve as learned positive controls. No BA examples
entered the training of these histories.

## Separate output type, key identity and stopping

On the direct key prompt (30) take the final 32 raw symbol logits.
Preserve the full-vocabulary argmax and its own stop. In parallel
take the highest-scoring key among IDs 0 through 11, **feed that
symbol back**, then generate the stop over all 32 symbols. Never
copy a stop from a different first symbol. Use the lowest token ID
on an exact tie. Count ties at the maximum within keys and ties
between the best key and best outside symbol. Report separately
the mean true-key logit minus the best other key, and the mean
best-key logit minus the best outside symbol. Keep negative margins.

For each operation show the original counts for an in-range symbol,
the correct symbol, a stop and a correct stopped key under both
decoders. Include the fixed guess 0 with stop and count how often
the restricted argmax instead matches the true key with its low bit
toggled. This is a wrong-label check on the same predictions. Verify
that every key occurs equally often per operation, with the same
frequency after toggling. Use the unchanged value prompt (26) and
its free value translated by subtracting 14 as another reference.
Prompt 29 asks for a different field and cannot provide this key.

Compare three first reads on the key prompt.

* **Self** retains the reader's own prompt attention.
* **Row** gives every head the correct row at block four.
* **Wrong** gives every head the row for the same operation and the
  next starting key modulo twelve. Verify different rows and different
  answers, including after reordering.

Only replace the prompt's weights. Keep its values and residual.
Use the same position rule for both passes, leaving the stop
position's own read intact. Verify a sham reinjection of Self
against untouched symbols, logits, stops and rankings. Use no
oracle input for the ordinary Self results. Row and Wrong test
location access, without any update or position teaching.

## Can the next operation use it?

Pass an accepted first key to a separate unmodified value call on
the same table. A missing stop or illegal symbol invalidates the
path. Use the exhaustive census of independent calls, checking the
requested operation and records. For BA, compare the actual key
with its low bit toggled, and separately supply the true intermediate
key or its toggled counterpart to A. A correct B visit permutes
all 12 inputs to A. Verify the oracle final answer changes under
the swap. Count how often A follows the wrong key. Supply neither
the correct row nor a value to the A reader.

Keep native BA, the translated-value path, direct unrestricted
and restricted paths, and supplied-key diagnostics separate.
Include AB as the familiar switch and AA and BB as repeated
operations. Count correct final answers with stops even after
an incorrect first call separately from complete paths. On the
same starts tabulate the joint outcomes for correct first-row
ranking, correct restricted symbol, regenerated stop and successful
second response at the restricted symbol. Evaluate that response
also when the first stop fails, for diagnosis only. Never credit
the path in that case. Report the independent second response at
the true key as well. For the shifted prediction control, toggle
the accepted restricted key in the caller after the reader stops.
Judge the passed key and the resulting value. This caller change
does not rewrite the first symbol or generate a different stop.

Require both correct stopped calls on the original and each of
the five edits for a strict path. Report correctness on both
members of the key, instruction, order and alternative-path pairs,
and final response flips separately. Compare the same starts
before and after the switch, and between decoders at each state.
Keep gained, lost and retained counts for complete originals and
strict groups. Preserve failures and ties on both panels.

## Interpretation fixed before replay

The primary question is whether **Self** at 52,224 ranks the true
B key above the alternatives often enough to beat both the fixed
guess and the shifted-label count on each panel for each seed.
Require strict count advantages. Report the same comparison after
requiring the regenerated stop, including for a shifted-label hit.
The fixed guess always stops. Report A independently. Call a
location improvement only when Row beats both Self and Wrong on
correct stopped keys. A gain from the symbol restriction is useful
for BA only if both complete original and strict path counts beat
the unrestricted caller, the translated-value caller and the
shifted prediction control. Require the same signs across all three
seeds and both panels for a common result. Show absolute rates
and keep the existing mastery and retention criteria separate.

These comparisons can reveal a correct ordering hidden by competing
symbol types. They cannot establish erasure, explain the internal
two-operation computation, localize a change within the 3,072-update
interval or show that the reader learned from a decoding constraint.
